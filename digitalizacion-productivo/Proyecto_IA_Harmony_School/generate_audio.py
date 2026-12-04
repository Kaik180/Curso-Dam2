import asyncio
import json
import math
import os
import wave
import numpy as np
import edge_tts

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

VOICE = "es-ES-ElviraNeural"
RATE = "+6%"

SCENES_SCRIPT = [
    {
        "id": 1,
        "tag": "HARMONY SCHOOL",
        "headline": "¿SUEÑAS CON LLEVAR\nTU MÚSICA AL\nSIGUIENTE NIVEL?",
        "subtext": "Escuela de música urbana y moderna",
        "caption": "¿Sueñas con llevar tu música al siguiente nivel? Bienvenido a Harmony School.",
        "narration": "¿Sueñas con llevar tu música al siguiente nivel? Bienvenido a Harmony School.",
        "accent": [139, 92, 246],  # Morado eléctrico #8B5CF6
        "pad_after": 0.6,
    },
    {
        "id": 2,
        "tag": "CANTO MODERNO",
        "headline": "DOMINA TU VOZ\nDESDE EL PRIMER DÍA",
        "subtext": "Técnica vocal · Urbano · Pop · R&B",
        "caption": "Domina tu voz en nuestras clases de canto moderno, urbano y pop con técnica profesional.",
        "narration": "Domina tu voz en nuestras clases de canto moderno, urbano y pop, con técnica profesional desde el primer día.",
        "accent": [236, 72, 153],  # Magenta neón #EC4899
        "pad_after": 0.5,
    },
    {
        "id": 3,
        "tag": "PRODUCCIÓN MUSICAL",
        "headline": "CREA TUS PROPIOS\nBEATS EN ESTUDIO",
        "subtext": "DAW · Sintetizadores · Mezcla y Mastering",
        "caption": "Aprende producción musical real: crea tus beats, domina los sintetizadores y mezcla tus temas.",
        "narration": "Aprende producción musical real: crea tus propios beats, domina los sintetizadores y mezcla tus temas como un profesional.",
        "accent": [6, 182, 212],   # Cian estudio #06B6D4
        "pad_after": 0.5,
    },
    {
        "id": 4,
        "tag": "COMPOSICIÓN",
        "headline": "CONVIERTE TUS IDEAS\nEN CANCIONES",
        "subtext": "Letras · Melodías · Identidad artística",
        "caption": "Da forma a tus ideas en el taller de composición y crea canciones con identidad propia.",
        "narration": "Da forma a tus ideas en el taller de composición y convierte tus emociones en canciones que conecten.",
        "accent": [244, 63, 94],   # Rosa coral #F43F5E
        "pad_after": 0.5,
    },
    {
        "id": 5,
        "tag": "PROFESORADO EN ACTIVO",
        "headline": "APRENDE CON ARTISTAS\nDE LA INDUSTRIA",
        "subtext": "Ambiente cercano · Grupos reducidos · 100% práctico",
        "caption": "Aprende junto a profesorado especializado en activo en un ambiente creativo y cercano.",
        "narration": "Aprende junto a profesorado en activo de la industria musical, en un ambiente cercano, creativo y cien por cien práctico.",
        "accent": [168, 85, 247],  # Violeta vibrante #A855F7
        "pad_after": 0.5,
    },
    {
        "id": 6,
        "tag": "1ª CLASE GRATIS",
        "headline": "TU SONIDO\nEMPIEZA AQUÍ",
        "subtext": "Reserva tu clase de prueba gratuita · @harmonyschool",
        "caption": "Tu sonido empieza aquí. Reserva ya tu primera clase de prueba gratuita en Harmony School.",
        "narration": "Tu sonido empieza aquí. Reserva ya tu primera clase de prueba gratuita en Harmony School.",
        "accent": [6, 182, 212],   # Cian estudio #06B6D4
        "pad_after": 1.2,
    },
]


async def generate_voices():
    from moviepy import AudioFileClip

    metadata = []
    for scene in SCENES_SCRIPT:
        out_mp3 = os.path.join(AUDIO_DIR, f"voice_scene_{scene['id']}.mp3")
        communicate = edge_tts.Communicate(scene["narration"], VOICE, rate=RATE)
        await communicate.save(out_mp3)

        clip = AudioFileClip(out_mp3)
        dur = float(clip.duration)
        clip.close()

        item = dict(scene)
        item["voice_path"] = out_mp3
        item["voice_duration"] = round(dur, 3)
        item["scene_duration"] = round(dur + scene["pad_after"] + 0.35, 3)
        metadata.append(item)
        print(f"Scene {scene['id']} voice: {dur:.2f}s -> scene {item['scene_duration']:.2f}s")

    meta_path = os.path.join(AUDIO_DIR, "scenes_audio_meta.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    return metadata


def synthesize_urban_beat(total_duration: float, out_wav: str, sr: int = 44100):
    """Synthesizes a modern urban lo-fi / R&B-trap instrumental bed at 96 BPM in A minor."""
    bpm = 96.0
    beat_dur = 60.0 / bpm
    bar_dur = beat_dur * 4.0
    n_samples = int(math.ceil((total_duration + 2.0) * sr))
    t = np.arange(n_samples, dtype=np.float64) / sr

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # Chord progression (4 bars repeating): Am9 -> Fmaj7 -> Dm9 -> Em7
    chords_hz = [
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [146.83, 220.00, 261.63, 329.63, 349.23],  # Dm9
        [164.81, 196.00, 246.94, 293.66, 392.00],  # Em7
    ]
    bass_roots = [55.00, 43.65, 73.42, 41.20]  # A1, F1, D2, E1

    n_bars = int(math.ceil((total_duration + 2.0) / bar_dur))

    # 1. Warm Rhodes / Neo-Soul Electric Piano Pad
    for b in range(n_bars):
        chord = chords_hz[b % len(chords_hz)]
        start_s = int(b * bar_dur * sr)
        end_s = min(n_samples, int((b + 1) * bar_dur * sr))
        seg_len = end_s - start_s
        if seg_len <= 0:
            continue
        ts = np.arange(seg_len, dtype=np.float64) / sr
        env = np.minimum(ts / 0.04, 1.0) * np.exp(-ts * 0.85) * (1.0 - 0.15 * np.sin(2 * np.pi * 2.5 * ts))

        pad_l = np.zeros(seg_len, dtype=np.float64)
        pad_r = np.zeros(seg_len, dtype=np.float64)
        for idx, freq in enumerate(chord):
            # Rhodes-like harmonic richness + slight stereo detune
            sig_l = (
                0.70 * np.sin(2 * np.pi * (freq * 0.9985) * ts)
                + 0.22 * np.sin(2 * np.pi * (freq * 2.0) * ts) * np.exp(-ts * 2.2)
                + 0.08 * np.sin(2 * np.pi * (freq * 3.0) * ts) * np.exp(-ts * 4.0)
            )
            sig_r = (
                0.70 * np.sin(2 * np.pi * (freq * 1.0015) * ts)
                + 0.22 * np.sin(2 * np.pi * (freq * 2.0) * ts) * np.exp(-ts * 2.2)
                + 0.08 * np.sin(2 * np.pi * (freq * 3.0) * ts) * np.exp(-ts * 4.0)
            )
            pan = 0.35 + 0.30 * (idx / max(1, len(chord) - 1))
            pad_l += sig_l * (1.0 - pan * 0.4)
            pad_r += sig_r * (0.6 + pan * 0.4)

        left[start_s:end_s] += 0.11 * pad_l * env
        right[start_s:end_s] += 0.11 * pad_r * env

        # Subtle melodic pluck arpeggio in upper octave
        arp_steps = [0, 2, 3, 4, 3, 2, 1, 2]
        step_dur = beat_dur / 2.0
        for s_idx, note_i in enumerate(arp_steps):
            a_start = int((b * bar_dur + s_idx * step_dur) * sr)
            a_len = min(int(step_dur * 1.1 * sr), n_samples - a_start)
            if a_len <= 0:
                continue
            ta = np.arange(a_len, dtype=np.float64) / sr
            f_arp = chord[note_i % len(chord)] * 2.0
            a_env = np.minimum(ta / 0.008, 1.0) * np.exp(-ta * 6.5)
            pluck = (np.sin(2 * np.pi * f_arp * ta) + 0.25 * np.sin(4 * np.pi * f_arp * ta)) * a_env
            pan_l = 0.65 if s_idx % 2 == 0 else 0.35
            left[a_start:a_start + a_len] += 0.045 * pluck * pan_l
            right[a_start:a_start + a_len] += 0.045 * pluck * (1.0 - pan_l)

    # 2. Deep 808 Sub-Bass & Punchy Kick + Crisp Snare + Modern Trap Hi-Hats
    rng = np.random.default_rng(42)
    step16_dur = beat_dur / 4.0

    # 16-step pattern per bar
    kick_steps = {0, 6, 10}
    snare_steps = {4, 12}
    hat_steps = {0, 2, 4, 6, 7, 8, 10, 12, 14, 15}
    bass_steps = {0, 6, 10}

    for b in range(n_bars):
        root = bass_roots[b % len(bass_roots)]
        for step in range(16):
            st_time = b * bar_dur + step * step16_dur
            st_idx = int(st_time * sr)
            if st_idx >= n_samples:
                break

            # Punchy Kick
            if step in kick_steps:
                k_len = min(int(0.24 * sr), n_samples - st_idx)
                tk = np.arange(k_len, dtype=np.float64) / sr
                f_inst = 46.0 + 115.0 * np.exp(-tk * 32.0)
                phase = 2 * np.pi * np.cumsum(f_inst) / sr
                k_env = np.exp(-tk * 11.5)
                kick = np.tanh(1.5 * np.sin(phase) * k_env) * 0.32
                left[st_idx:st_idx + k_len] += kick
                right[st_idx:st_idx + k_len] += kick

            # 808 Sub-Bass
            if step in bass_steps:
                b_len = min(int(beat_dur * 1.45 * sr), n_samples - st_idx)
                tb = np.arange(b_len, dtype=np.float64) / sr
                b_env = np.minimum(tb / 0.015, 1.0) * np.exp(-tb * 2.4)
                sub = (np.sin(2 * np.pi * root * tb) + 0.18 * np.sin(4 * np.pi * root * tb)) * b_env
                sub = np.tanh(1.3 * sub) * 0.22
                left[st_idx:st_idx + b_len] += sub
                right[st_idx:st_idx + b_len] += sub

            # Crisp Clap / Snare
            if step in snare_steps:
                s_len = min(int(0.18 * sr), n_samples - st_idx)
                tsn = np.arange(s_len, dtype=np.float64) / sr
                noise = rng.normal(0.0, 1.0, s_len)
                # Simple high-pass via 1st difference
                hp_noise = np.diff(noise, prepend=0.0)
                sn_env = np.exp(-tsn * 19.0)
                body = np.sin(2 * np.pi * 190.0 * tsn) * np.exp(-tsn * 28.0)
                snare = (0.16 * hp_noise * sn_env + 0.12 * body)
                left[st_idx:st_idx + s_len] += snare * 0.95
                right[st_idx:st_idx + s_len] += snare * 1.05

            # Trap Hi-Hats (with subtle velocity groove)
            if step in hat_steps:
                h_len = min(int(0.055 * sr), n_samples - st_idx)
                th = np.arange(h_len, dtype=np.float64) / sr
                noise = rng.normal(0.0, 1.0, h_len)
                hp1 = np.diff(noise, prepend=0.0)
                hp2 = np.diff(hp1, prepend=0.0)
                vel = 0.055 if step % 2 == 0 else 0.032
                hat = hp2 * np.exp(-th * 55.0) * vel
                left[st_idx:st_idx + h_len] += hat * 0.85
                right[st_idx:st_idx + h_len] += hat * 1.15

    # Soft limiting and fade-in / fade-out
    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo))
    if peak > 0:
        stereo = stereo / max(peak, 1.0) * 0.88

    fade_in_n = int(0.8 * sr)
    fade_out_n = int(2.0 * sr)
    stereo[:fade_in_n] *= np.linspace(0.0, 1.0, fade_in_n)[:, None]
    stereo[-fade_out_n:] *= np.linspace(1.0, 0.0, fade_out_n)[:, None]

    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"Urban beat synthesized: {out_wav} ({total_duration + 2.0:.1f}s)")


async def main():
    meta = await generate_voices()
    total_dur = sum(m["scene_duration"] for m in meta)
    beat_wav = os.path.join(AUDIO_DIR, "harmony_beat.wav")
    synthesize_urban_beat(total_dur, beat_wav)
    print(f"Total estimated video duration: {total_dur:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
