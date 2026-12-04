import json
import os
import shutil
import subprocess
import wave
import numpy as np
import imageio_ffmpeg
from moviepy import AudioFileClip

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
TIMELINE_PATH = os.path.join(BASE_DIR, "storyboard_final.json")
VIDEO_PATH = os.path.join(BASE_DIR, "Video_Promocional_Harmony_School_Kevin.mp4")

SR = 44100


def to_stereo_44k(clip_path: str) -> np.ndarray:
    clip = AudioFileClip(clip_path)
    arr = clip.to_soundarray(fps=SR).astype(np.float64)
    clip.close()
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    elif arr.shape[1] == 1:
        arr = np.repeat(arr, 2, axis=1)
    return arr


def soft_compress(x: np.ndarray, threshold: float = 0.45, ratio: float = 3.0) -> np.ndarray:
    """Gentle studio dynamic range compression for clear, present voiceover."""
    mag = np.abs(x)
    over = np.maximum(mag - threshold, 0.0)
    compressed_mag = np.where(mag > threshold, threshold + over / ratio, mag)
    scale = np.where(mag > 1e-8, compressed_mag / (mag + 1e-12), 1.0)
    return x * scale


def main():
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        tl = json.load(f)

    total_dur = float(tl["total_duration_s"])
    n_total = int(round(total_dur * SR))

    # 1. Load & normalize urban beat to strong studio level (-14 dB RMS before ducking)
    beat = to_stereo_44k(os.path.join(AUDIO_DIR, "harmony_beat.wav"))
    if beat.shape[0] < n_total:
        pad = np.zeros((n_total - beat.shape[0], 2), dtype=np.float64)
        beat = np.vstack([beat, pad])
    else:
        beat = beat[:n_total]

    beat_rms = np.sqrt(np.mean(beat ** 2)) + 1e-9
    beat = beat * (0.22 / beat_rms)  # ~ -13.1 dB base level
    beat = np.tanh(beat * 1.15) * 0.90

    # 2. Place all 6 voiceover clips & build smooth sidechain ducking mask
    voice_bus = np.zeros((n_total, 2), dtype=np.float64)
    duck_env = np.full(n_total, 0.72, dtype=np.float64)  # Beat at 72% between phrases

    for sc in tl["scenes"]:
        sid = sc["id"]
        v_path = os.path.join(AUDIO_DIR, f"voice_scene_{sid}.mp3")
        v_arr = to_stereo_44k(v_path)

        # Normalize & gently compress voice for crisp broadcast presence
        v_rms = np.sqrt(np.mean(v_arr ** 2)) + 1e-9
        v_arr = v_arr * (0.28 / v_rms)
        v_arr = soft_compress(v_arr, threshold=0.50, ratio=3.5)
        v_peak = np.max(np.abs(v_arr)) + 1e-9
        if v_peak > 0.88:
            v_arr = v_arr * (0.88 / v_peak)

        start_s = float(sc["start_s"]) + 0.25
        start_i = int(round(start_s * SR))
        end_i = min(n_total, start_i + v_arr.shape[0])
        seg_len = end_i - start_i
        if seg_len > 0:
            voice_bus[start_i:end_i] += v_arr[:seg_len]
            # Duck beat to 36% during voice (clearly audible & groovy, zero masking)
            d_s = max(0, start_i - int(0.10 * SR))
            d_e = min(n_total, end_i + int(0.12 * SR))
            duck_env[d_s:d_e] = 0.36

    # Smooth ducking envelope (~140ms moving average)
    win = int(0.14 * SR)
    kernel = np.ones(win, dtype=np.float64) / win
    duck_env = np.convolve(duck_env, kernel, mode="same")

    # Smooth intro fade-in (0.3s) & outro fade-out (1.3s) on music bed
    t_arr = np.arange(n_total, dtype=np.float64) / SR
    fade_in = np.clip(t_arr / 0.30, 0.0, 1.0)
    fade_out = np.clip((total_dur - t_arr) / 1.30, 0.0, 1.0)
    duck_env *= fade_in * fade_out

    beat_ducked = beat * duck_env[:, None]

    # 3. Master mix (voice prominent + rich audible urban beat)
    master = voice_bus * 1.10 + beat_ducked * 0.90

    # Broadcast soft limiter -> target peak -1.0 dB (~0.891) & loud commercial RMS (~ -14 dB)
    master_rms = np.sqrt(np.mean(master ** 2)) + 1e-9
    target_rms = 0.20  # ~ -14.0 dB RMS (Instagram Reels / TikTok standard)
    master = master * (target_rms / master_rms)
    master = np.tanh(master * 1.05) * 0.91

    master_wav = os.path.join(AUDIO_DIR, "master_mix.wav")
    pcm = np.clip(master * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(master_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # 4. Lossless video remux + fresh AAC 192k stereo audio stream with FFmpeg
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    tmp_mp4 = os.path.join(BASE_DIR, "Video_Promocional_Harmony_School_Kevin_TMP.mp4")
    cmd = [
        ffmpeg, "-y",
        "-i", VIDEO_PATH,
        "-i", master_wav,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "44100",
        "-ac", "2",
        "-shortest",
        "-movflags", "+faststart",
        tmp_mp4,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("FFmpeg error:", res.stderr)
        raise RuntimeError("FFmpeg remux failed")

    os.replace(tmp_mp4, VIDEO_PATH)
    parent_mp4 = os.path.join(os.path.dirname(BASE_DIR), os.path.basename(VIDEO_PATH))
    shutil.copy2(VIDEO_PATH, parent_mp4)
    print(f"Remastered MP4 saved & synced to: {VIDEO_PATH}")

    # Verify loudness with ffmpeg volumedetect
    chk = subprocess.run([ffmpeg, "-i", VIDEO_PATH, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    for line in chk.stderr.splitlines():
        if any(k in line for k in ["mean_volume", "max_volume", "Stream #", "Duration"]):
            print(" ", line.strip())


if __name__ == "__main__":
    main()
