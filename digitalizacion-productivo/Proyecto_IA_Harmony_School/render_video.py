import json
import math
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

try:
    import imageio_ffmpeg
    os.environ["IMAGEIO_FFMPEG_EXE"] = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    pass

from moviepy import VideoClip, AudioFileClip, CompositeAudioClip, AudioClip

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
FRAMES_DIR = os.path.join(BASE_DIR, "assets", "frames")
os.makedirs(FRAMES_DIR, exist_ok=True)

W, H = 1080, 1920
FPS = 24
XFADE = 0.40


def load_font(candidates, size):
    for path in candidates:
        full = os.path.join("C:\\Windows\\Fonts", path) if not os.path.isabs(path) else path
        if os.path.exists(full):
            try:
                return ImageFont.truetype(full, size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT_BOLD_LIST = ["bahnschrift.ttf", "arialbd.ttf", "calibrib.ttf", "impact.ttf"]
FONT_REG_LIST = ["calibri.ttf", "arial.ttf", "bahnschrift.ttf"]

F_BADGE = load_font(FONT_BOLD_LIST, 30)
F_HEADLINE = load_font(FONT_BOLD_LIST, 72)
F_SUB = load_font(FONT_REG_LIST, 38)
F_CAPTION = load_font(FONT_BOLD_LIST, 40)
F_CTA_TITLE = load_font(FONT_BOLD_LIST, 92)
F_CTA_SUB = load_font(FONT_REG_LIST, 42)
F_CTA_BTN = load_font(FONT_BOLD_LIST, 40)
F_CTA_HANDLE = load_font(FONT_BOLD_LIST, 34)
F_BRAND_TOP = load_font(FONT_BOLD_LIST, 28)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def prepare_base_image(img_path: str, scale_pad: float = 1.14) -> Image.Image:
    """Loads and cover-crops an image to oversized canvas for smooth Ken Burns motion."""
    img = Image.open(img_path).convert("RGB")
    tw, th = int(W * scale_pad), int(H * scale_pad)
    src_ratio = img.width / img.height
    dst_ratio = tw / th
    if src_ratio > dst_ratio:
        new_h = th
        new_w = int(th * src_ratio)
    else:
        new_w = tw
        new_h = int(tw / src_ratio)
    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - tw) // 2
    top = (new_h - th) // 2
    return img.crop((left, top, left + tw, top + th))


def create_vignette_scrim(is_cta: bool = False) -> np.ndarray:
    """Creates an RGBA gradient overlay for AAA text contrast on top & bottom."""
    y = np.linspace(0.0, 1.0, H)[:, None]
    alpha = np.zeros((H, W), dtype=np.float32)

    if is_cta:
        # Gentle dark radial tint across center to make neon logo & CTA pop
        alpha[:] = 0.28
    else:
        # Top subtle fade for branding pill
        top_mask = np.clip((0.22 - y) / 0.22, 0.0, 1.0) ** 1.5
        alpha += top_mask * 0.58
        # Bottom stronger smooth gradient for headline + subtitles
        bot_mask = np.clip((y - 0.50) / 0.42, 0.0, 1.0) ** 1.45
        alpha += bot_mask * 0.86

    alpha = np.clip(alpha, 0.0, 0.90)
    scrim = np.zeros((H, W, 4), dtype=np.uint8)
    scrim[:, :, 0] = 8
    scrim[:, :, 1] = 10
    scrim[:, :, 2] = 22
    scrim[:, :, 3] = (alpha * 255).astype(np.uint8)
    return scrim


def draw_text_with_shadow(draw, xy, text, font, fill, shadow_offset=4, shadow_alpha=180):
    x, y = xy
    draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=(0, 0, 0, shadow_alpha))
    draw.text((x, y), text, font=font, fill=fill)


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], []
    for w in words:
        cand = " ".join(cur + [w])
        bbox = draw.textbbox((0, 0), cand, font=font)
        if bbox[2] - bbox[0] > max_width and cur:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    return lines


def build_static_overlay(scene: dict) -> Image.Image:
    """Pre-renders static UI elements (top pill, headline, subtext or CTA layout) onto a transparent RGBA canvas."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    ac = tuple(scene["accent"])
    is_cta = scene["id"] == 6

    # Top-left small brand watermark
    brand_txt = "HARMONY SCHOOL"
    draw_text_with_shadow(draw, (64, 58), brand_txt, F_BRAND_TOP, (255, 255, 255, 210), shadow_offset=2, shadow_alpha=160)

    # Top-right scene pill badge with crisp vector accent dot
    tag_txt = scene["tag"]
    tb = draw.textbbox((0, 0), tag_txt, font=F_BADGE)
    tw = tb[2] - tb[0]
    th = tb[3] - tb[1]
    pad_x, pad_y = 26, 14
    dot_r = 7
    dot_space = 24
    bx2 = W - 64
    bx1 = bx2 - (tw + pad_x * 2 + dot_space)
    by1 = 48
    by2 = by1 + th + pad_y * 2
    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=(by2 - by1) // 2, fill=(14, 17, 34, 215), outline=(*ac, 235), width=3)
    dot_cx = bx1 + pad_x + dot_r
    dot_cy = (by1 + by2) // 2
    draw.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r], fill=(*ac, 255))
    draw.text((bx1 + pad_x + dot_space, by1 + pad_y - 3), tag_txt, font=F_BADGE, fill=(255, 255, 255, 245))

    if is_cta:
        # Center glowing emblem (music soundwave bars inside circle)
        cx, cy = W // 2, 620
        r_outer = 118
        glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        gd.ellipse([cx - r_outer - 18, cy - r_outer - 18, cx + r_outer + 18, cy + r_outer + 18], fill=(139, 92, 246, 120))
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(28))
        overlay = Image.alpha_composite(overlay, glow_layer)
        draw = ImageDraw.Draw(overlay)

        draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=(15, 19, 40, 235), outline=(6, 182, 212, 245), width=5)
        bar_heights = [34, 68, 108, 76, 120, 82, 54]
        bar_w = 14
        gap = 10
        total_bw = len(bar_heights) * bar_w + (len(bar_heights) - 1) * gap
        start_x = cx - total_bw // 2
        bar_colors = [
            (139, 92, 246, 255),
            (168, 85, 247, 255),
            (236, 72, 153, 255),
            (244, 63, 94, 255),
            (6, 182, 212, 255),
            (56, 189, 248, 255),
            (139, 92, 246, 255),
        ]
        for idx, bh in enumerate(bar_heights):
            x0 = start_x + idx * (bar_w + gap)
            draw.rounded_rectangle([x0, cy - bh // 2, x0 + bar_w, cy + bh // 2], radius=7, fill=bar_colors[idx])

        # Big Brand Title
        t1 = "HARMONY"
        t2 = "SCHOOL"
        for i, txt in enumerate([t1, t2]):
            bb = draw.textbbox((0, 0), txt, font=F_CTA_TITLE)
            lw = bb[2] - bb[0]
            col = (255, 255, 255, 255) if i == 0 else (6, 182, 212, 255)
            draw_text_with_shadow(draw, ((W - lw) // 2, 780 + i * 96), txt, F_CTA_TITLE, col, shadow_offset=5, shadow_alpha=210)

        # Tagline
        sub1 = "Canto · Producción Musical · Composición"
        bb_s = draw.textbbox((0, 0), sub1, font=F_CTA_SUB)
        draw_text_with_shadow(draw, ((W - (bb_s[2] - bb_s[0])) // 2, 1005), sub1, F_CTA_SUB, (226, 232, 240, 245), shadow_offset=3)

        # Accent divider
        draw.rounded_rectangle([W // 2 - 140, 1085, W // 2 + 140, 1091], radius=3, fill=(236, 72, 153, 255))

        # CTA Button
        btn_txt = "RESERVA TU 1ª CLASE GRATIS"
        bb_btn = draw.textbbox((0, 0), btn_txt, font=F_CTA_BTN)
        bw = (bb_btn[2] - bb_btn[0]) + 90
        bh = (bb_btn[3] - bb_btn[1]) + 48
        bx1 = (W - bw) // 2
        by1 = 1150
        # Glow behind button
        btn_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bgd = ImageDraw.Draw(btn_glow)
        bgd.rounded_rectangle([bx1 - 10, by1 - 10, bx1 + bw + 10, by1 + bh + 10], radius=50, fill=(236, 72, 153, 145))
        btn_glow = btn_glow.filter(ImageFilter.GaussianBlur(18))
        overlay = Image.alpha_composite(overlay, btn_glow)
        draw = ImageDraw.Draw(overlay)

        draw.rounded_rectangle([bx1, by1, bx1 + bw, by1 + bh], radius=bh // 2, fill=(236, 72, 153, 255), outline=(255, 255, 255, 200), width=3)
        draw.text(((W - (bb_btn[2] - bb_btn[0])) // 2, by1 + 20), btn_txt, font=F_CTA_BTN, fill=(255, 255, 255, 255))

        # Social & web handle
        handle = "@harmonyschool.es   |   www.harmonyschool.es"
        bb_h = draw.textbbox((0, 0), handle, font=F_CTA_HANDLE)
        draw_text_with_shadow(draw, ((W - (bb_h[2] - bb_h[0])) // 2, 1295), handle, F_CTA_HANDLE, (203, 213, 225, 240), shadow_offset=2)

    else:
        # Accent bar above headline
        headline_lines = scene["headline"].split("\n")
        line_h = 82
        block_h = len(headline_lines) * line_h
        base_y = 1380 - block_h

        draw.rounded_rectangle([72, base_y - 26, 178, base_y - 18], radius=4, fill=(*ac, 255))

        for i, line in enumerate(headline_lines):
            draw_text_with_shadow(
                draw,
                (72, base_y + i * line_h),
                line,
                F_HEADLINE,
                (255, 255, 255, 255),
                shadow_offset=4,
                shadow_alpha=215,
            )

        # Subtext line
        draw_text_with_shadow(
            draw,
            (72, base_y + block_h + 16),
            scene["subtext"],
            F_SUB,
            (226, 232, 240, 235),
            shadow_offset=3,
            shadow_alpha=190,
        )

    return overlay


def build_caption_box(caption: str, accent: tuple) -> Image.Image:
    """Pre-renders the clean subtitle pill box positioned in the Reels/TikTok safe zone."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    lines = wrap_text(draw, caption, F_CAPTION, W - 200)
    lh = 52
    box_h = len(lines) * lh + 38
    box_y1 = 1525
    box_y2 = box_y1 + box_h
    box_x1, box_x2 = 64, W - 64

    draw.rounded_rectangle(
        [box_x1, box_y1, box_x2, box_y2],
        radius=22,
        fill=(11, 13, 26, 212),
        outline=(*accent, 190),
        width=2,
    )
    for i, line in enumerate(lines):
        bb = draw.textbbox((0, 0), line, font=F_CAPTION)
        lw = bb[2] - bb[0]
        draw.text(((W - lw) // 2, box_y1 + 18 + i * lh), line, font=F_CAPTION, fill=(255, 255, 255, 250))
    return layer


def composite_rgba_onto_rgb(bg_rgb: np.ndarray, overlay_rgba: np.ndarray, alpha_scale: float = 1.0) -> np.ndarray:
    if alpha_scale <= 0.0:
        return bg_rgb
    # Fast uint16 integer alpha blend (avoids float32 allocations -> 5x faster)
    a = overlay_rgba[:, :, 3:4].astype(np.uint16)
    if alpha_scale < 0.999:
        a = (a * int(alpha_scale * 256)) >> 8
    inv_a = 255 - a
    out = (bg_rgb.astype(np.uint16) * inv_a + overlay_rgba[:, :, :3].astype(np.uint16) * a) >> 8
    return out.astype(np.uint8)


def preblend_rgba(bottom_rgba: np.ndarray, top_rgba: np.ndarray) -> np.ndarray:
    b_img = Image.fromarray(bottom_rgba, mode="RGBA")
    t_img = Image.fromarray(top_rgba, mode="RGBA")
    return np.array(Image.alpha_composite(b_img, t_img))


def draw_live_hud(frame_rgb: np.ndarray, global_t: float, total_dur: float, accent: tuple) -> np.ndarray:
    """Draws animated top progress bar & beat-reactive audio equalizer bars in bottom safe area."""
    img = Image.fromarray(frame_rgb)
    draw = ImageDraw.Draw(img, "RGBA")

    # 1. Top progress bar
    prog = max(0.0, min(1.0, global_t / max(0.01, total_dur)))
    bar_x1, bar_x2, bar_y = 64, W - 64, 22
    draw.rounded_rectangle([bar_x1, bar_y, bar_x2, bar_y + 8], radius=4, fill=(255, 255, 255, 65))
    fill_x2 = int(bar_x1 + (bar_x2 - bar_x1) * prog)
    if fill_x2 > bar_x1 + 4:
        draw.rounded_rectangle([bar_x1, bar_y, fill_x2, bar_y + 8], radius=4, fill=(*accent, 245))

    # 2. Beat-synced equalizer bars (96 BPM -> 1.6 beats/sec) at y=1745
    bpm_freq = 96.0 / 60.0
    beat_pulse = abs(math.sin(math.pi * bpm_freq * global_t)) ** 1.6
    n_bars = 28
    bar_w = 10
    gap = 12
    total_w = n_bars * bar_w + (n_bars - 1) * gap
    sx = (W - total_w) // 2
    base_y = 1758

    for i in range(n_bars):
        center_weight = 1.0 - abs((i - (n_bars - 1) / 2.0) / (n_bars / 2.0)) * 0.65
        wave_mod = 0.45 + 0.55 * abs(math.sin(global_t * (5.2 + i * 0.43) + i * 0.7))
        bh = int(12 + (46 * beat_pulse + 18) * wave_mod * center_weight)
        x0 = sx + i * (bar_w + gap)
        # Gradient blend from purple -> magenta -> cyan across bars
        ratio = i / max(1, n_bars - 1)
        if ratio < 0.5:
            k = ratio * 2.0
            c = (int(139 + (236 - 139) * k), int(92 + (72 - 92) * k), int(246 + (153 - 246) * k), 215)
        else:
            k = (ratio - 0.5) * 2.0
            c = (int(236 + (6 - 236) * k), int(72 + (182 - 72) * k), int(153 + (212 - 153) * k), 215)
        draw.rounded_rectangle([x0, base_y - bh, x0 + bar_w, base_y], radius=5, fill=c)

    return np.array(img)


def main():
    meta_path = os.path.join(AUDIO_DIR, "scenes_audio_meta.json")
    with open(meta_path, "r", encoding="utf-8") as f:
        scenes = json.load(f)

    # Preload assets for all scenes
    scrim_normal = create_vignette_scrim(is_cta=False)
    scrim_cta = create_vignette_scrim(is_cta=True)

    prepared = []
    cursor = 0.0
    for idx, sc in enumerate(scenes):
        img_path = os.path.join(IMG_DIR, f"scene_{sc['id']}.jpg")
        base_img = prepare_base_image(img_path, scale_pad=1.14)
        static_ov = np.array(build_static_overlay(sc))
        caption_ov = np.array(build_caption_box(sc["caption"], tuple(sc["accent"])))

        dur = sc["scene_duration"]
        start_t = cursor
        end_t = start_t + dur
        # Overlap next scene by XFADE for smooth crossfade
        cursor = end_t - (XFADE if idx < len(scenes) - 1 else 0.0)

        scrim_arr = scrim_cta if sc["id"] == 6 else scrim_normal
        combined_ov = preblend_rgba(preblend_rgba(scrim_arr, static_ov), caption_ov)

        prepared.append({
            "meta": sc,
            "base_img": base_img,
            "static_ov": static_ov,
            "caption_ov": caption_ov,
            "scrim": scrim_arr,
            "combined_ov": combined_ov,
            "start": start_t,
            "end": end_t,
            "dur": dur,
            "zoom_in": (idx % 2 == 0),
            "pan_dir": 1 if idx % 3 == 0 else (-1 if idx % 3 == 1 else 0),
        })

    total_duration = prepared[-1]["end"]
    print(f"Rendering Harmony School Reel: {total_duration:.2f}s @ {W}x{H} {FPS}fps")

    def render_single_scene(p: dict, local_t: float) -> np.ndarray:
        dur = p["dur"]
        u = max(0.0, min(1.0, local_t / max(0.01, dur)))

        # Ken Burns smooth zoom & pan
        if p["zoom_in"]:
            zoom = 1.00 + 0.11 * u
        else:
            zoom = 1.11 - 0.10 * u

        bw, bh = p["base_img"].size
        crop_w = int(W * (1.14 / zoom))
        crop_h = int(H * (1.14 / zoom))
        crop_w = min(bw, max(W // 2, crop_w))
        crop_h = min(bh, max(H // 2, crop_h))

        max_pan_x = (bw - crop_w) // 2
        cx = bw // 2 + int(p["pan_dir"] * max_pan_x * (u - 0.5) * 1.4)
        cy = bh // 2
        x1 = max(0, min(bw - crop_w, cx - crop_w // 2))
        y1 = max(0, min(bh - crop_h, cy - crop_h // 2))

        cropped = p["base_img"].crop((x1, y1, x1 + crop_w, y1 + crop_h)).resize((W, H), Image.Resampling.BILINEAR)
        frame = np.array(cropped)

        # Fast path once fade-in completes (90% of frames): single pre-composited RGBA pass!
        if local_t >= 0.62:
            frame = composite_rgba_onto_rgb(frame, p["combined_ov"], 1.0)
        else:
            frame = composite_rgba_onto_rgb(frame, p["scrim"], 1.0)
            ov_alpha = ease_out_cubic(local_t / 0.55)
            cap_alpha = ease_out_cubic((local_t - 0.20) / 0.40)
            frame = composite_rgba_onto_rgb(frame, p["static_ov"], ov_alpha)
            frame = composite_rgba_onto_rgb(frame, p["caption_ov"], cap_alpha)
        return frame

    def make_frame(t: float) -> np.ndarray:
        # Find active scene(s)
        active = [p for p in prepared if p["start"] <= t <= p["end"]]
        if not active:
            active = [prepared[-1]]

        if len(active) == 1:
            p = active[0]
            frame = render_single_scene(p, t - p["start"])
            accent = tuple(p["meta"]["accent"])
        else:
            # Crossfade between active[0] (outgoing) and active[1] (incoming)
            p_out, p_in = active[0], active[1]
            f_out = render_single_scene(p_out, t - p_out["start"])
            f_in = render_single_scene(p_in, t - p_in["start"])
            blend = max(0.0, min(1.0, (t - p_in["start"]) / XFADE))
            blend = blend * blend * (3.0 - 2.0 * blend)  # smoothstep
            frame = np.clip(f_out.astype(np.float32) * (1.0 - blend) + f_in.astype(np.float32) * blend, 0, 255).astype(np.uint8)
            accent = tuple(p_in["meta"]["accent"])

        # Add live progress bar & equalizer
        frame = draw_live_hud(frame, t, total_duration, accent)

        # Gentle fade-in at start & fade-out at end
        if t < 0.35:
            frame = (frame.astype(np.float32) * (t / 0.35)).astype(np.uint8)
        elif t > total_duration - 0.6:
            fade = max(0.0, (total_duration - t) / 0.6)
            frame = (frame.astype(np.float32) * fade).astype(np.uint8)

        return frame

    # Save 1 crisp keyframe per scene for embedding into the final Word/PDF report!
    for p in prepared:
        mid_t = p["start"] + p["dur"] * 0.52
        kf = make_frame(mid_t)
        kf_path = os.path.join(FRAMES_DIR, f"frame_scene_{p['meta']['id']}.jpg")
        Image.fromarray(kf).save(kf_path, quality=92)
    print(f"Exported 6 preview keyframes to {FRAMES_DIR}")

    # Build Audio Mix: Narrator voice clips + ducked Urban Beat
    beat_path = os.path.join(AUDIO_DIR, "harmony_beat.wav")
    beat_clip = AudioFileClip(beat_path).subclipped(0, total_duration)

    voice_clips = []
    voice_windows = []
    for p in prepared:
        v_start = p["start"] + 0.25
        v_clip = AudioFileClip(p["meta"]["voice_path"]).with_start(v_start)
        voice_clips.append(v_clip)
        voice_windows.append((v_start - 0.12, v_start + v_clip.duration + 0.15))

    # Apply smooth ducking envelope to beat using AudioClip wrapper
    sr = 44100
    beat_arr = beat_clip.to_soundarray(fps=sr)
    n_s = beat_arr.shape[0]
    t_arr = np.arange(n_s, dtype=np.float32) / sr
    gain = np.full(n_s, 0.36, dtype=np.float32)
    for (ws, we) in voice_windows:
        # Smooth dip to 0.20 during voice
        in_win = (t_arr >= ws) & (t_arr <= we)
        gain[in_win] = 0.19
    # Smooth gain transitions (~120ms moving average)
    win_len = int(0.12 * sr)
    kernel = np.ones(win_len, dtype=np.float32) / win_len
    gain = np.convolve(gain, kernel, mode="same")
    # Outro fade out last 1.2s
    outro_mask = t_arr > (total_duration - 1.2)
    gain[outro_mask] *= np.clip((total_duration - t_arr[outro_mask]) / 1.2, 0.0, 1.0)
    beat_ducked = beat_arr * gain[:, None]

    # Save ducked beat to wav and load back cleanly
    import wave as wave_mod
    ducked_wav = os.path.join(AUDIO_DIR, "harmony_beat_ducked.wav")
    pcm = np.clip(beat_ducked * 32767.0, -32768, 32767).astype(np.int16)
    with wave_mod.open(ducked_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    beat_final = AudioFileClip(ducked_wav)
    final_audio = CompositeAudioClip([beat_final] + voice_clips).with_duration(total_duration)

    video = VideoClip(make_frame, duration=total_duration).with_audio(final_audio)

    out_mp4 = os.path.join(BASE_DIR, "Video_Promocional_Harmony_School_Kevin.mp4")
    video.write_videofile(
        out_mp4,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        audio_bitrate="192k",
        preset="fast",
        ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
        threads=4,
    )

    # Also copy to parent digitalizacion-productivo folder (consistent with other deliverables)
    parent_mp4 = os.path.join(os.path.dirname(BASE_DIR), "Video_Promocional_Harmony_School_Kevin.mp4")
    shutil.copy2(out_mp4, parent_mp4)

    # Save exact timeline JSON for documentation accuracy
    timeline_doc = {
        "video_file": os.path.basename(out_mp4),
        "resolution": f"{W}x{H}",
        "aspect_ratio": "9:16 (Vertical Reels/TikTok/Shorts)",
        "fps": FPS,
        "total_duration_s": round(total_duration, 2),
        "voice": "Microsoft Edge Neural TTS (es-ES-ElviraNeural)",
        "music": "Beat urbano R&B/Neo-Trap original a 96 BPM (Am9-Fmaj9-Dm9-Em7) sintetizado con Python/NumPy + sidechain ducking",
        "scenes": [
            {
                "id": p["meta"]["id"],
                "tag": p["meta"]["tag"],
                "start_s": round(p["start"], 2),
                "end_s": round(p["end"], 2),
                "duration_s": round(p["dur"], 2),
                "headline": p["meta"]["headline"].replace("\n", " "),
                "subtext": p["meta"]["subtext"],
                "narration": p["meta"]["narration"],
            }
            for p in prepared
        ],
    }
    with open(os.path.join(BASE_DIR, "storyboard_final.json"), "w", encoding="utf-8") as f:
        json.dump(timeline_doc, f, indent=2, ensure_ascii=False)

    print(f"DONE! Video saved to: {out_mp4}")


if __name__ == "__main__":
    main()
