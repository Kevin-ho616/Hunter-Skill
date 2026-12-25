#!/usr/bin/env python3
"""
Hunter Emo — End-to-End Automated Sticker IP & WeChat Launch Kit CLI.

Subcommands:
  init              Scaffold a standard Hunter Emo project + project.json
  board             Build a clean side-by-side IP concept comparison board
  slice-and-matte   Slice 2x2 / 1x1 raw sheets + neural transparent matting + particle rescue
  build-sheet       Composite zero-typo unified sticker captions -> white/transparent master PNGs & singles
  animate           Build WeChat-compliant 240px transparent GIFs (<=500KB) + 480px GIFs/APNGs
                    using true frame-by-frame engines: sprite (3x3/4x4 sheet) or video (I2V clip);
                    auto never falls back silently to fast warp (fast requires --allow-warp-draft)
  build-launch-kit  Matte & crop 5 WeChat Store assets + assemble submit/, 上架文案.md, 预览.html, ZIP
  check             Strict WeChat Sticker Open Platform compliance gate (0 FAIL required)
"""
import argparse
import glob
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

SKILL_DIR = Path(__file__).resolve().parent.parent
SWIFT_SRC = SKILL_DIR / "scripts" / "vision_matting.swift"
VISION_BIN_CACHE = Path.home() / ".cache" / "hunter-emo" / "vision_matting"

BANNED_WORDS = ["微信", "wechat", "腾讯", "官方", "认证", "正版"]
WECHAT_GIF_SIZE = 240
WECHAT_MAX_GIF_BYTES = 500 * 1024


# =============================================================================
# 1. Font Discovery & CoreText / Fallback Helpers
# =============================================================================

def parse_hex_rgb(hex_str, default=(218, 42, 38)):
    s = (hex_str or "").strip().lstrip("#")
    if len(s) == 6:
        try:
            return tuple(int(s[i : i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            pass
    return default


def find_cjk_font(prefer_sticker=True):
    """Auto-discover a crisp bold CJK font installed on macOS/Linux."""
    search_patterns = (
        [
            ("/System/Library/AssetsV2/**/Yuanti.ttc", "bold", "sc"),
            ("/System/Library/AssetsV2/**/WawaSC-Regular.otf", "", ""),
            ("/System/Library/AssetsV2/**/Hannotate.ttc", "bold", "sc"),
            ("/System/Library/Fonts/Hiragino Sans GB.ttc", "w6", ""),
            ("/System/Library/Fonts/STHeiti Medium.ttc", "sc", ""),
            ("/System/Library/AssetsV2/**/PingFang.ttc", "semibold", "sc"),
            ("/usr/share/fonts/**/NotoSansCJK*.ttc", "bold", ""),
        ]
        if prefer_sticker
        else [
            ("/System/Library/Fonts/Hiragino Sans GB.ttc", "w6", ""),
            ("/System/Library/AssetsV2/**/PingFang.ttc", "semibold", "sc"),
            ("/System/Library/Fonts/STHeiti Medium.ttc", "sc", ""),
            ("/usr/share/fonts/**/NotoSansCJK*.ttc", "bold", ""),
        ]
    )
    for pat, want_weight, want_region in search_patterns:
        matches = sorted(glob.glob(pat, recursive=True))
        if not matches:
            continue
        fp = matches[-1]
        best_idx = 0
        for idx in range(16):
            try:
                f = ImageFont.truetype(fp, 40, index=idx)
                nm = " ".join(f.getname()).lower()
                if want_weight and want_weight not in nm:
                    continue
                if want_region and want_region not in nm:
                    continue
                best_idx = idx
                return fp, best_idx
            except Exception:
                break
        return fp, best_idx
    raise RuntimeError("未找到可用的中文字体，请安装中文字体或在 project.json 中指定 typography.font_path。")


def resolve_project_font(proj):
    typo = proj.get("typography") or {}
    custom_path = typo.get("font_path")
    if custom_path and os.path.exists(custom_path):
        return custom_path, int(typo.get("font_index", 0))
    return find_cjk_font(prefer_sticker=True)


# =============================================================================
# 2. Apple Vision Neural Matting (macOS) + Graceful Fallback
# =============================================================================

def ensure_vision_matting_binary():
    if platform.system() != "Darwin":
        return None
    if not SWIFT_SRC.exists():
        return None
    if VISION_BIN_CACHE.exists() and VISION_BIN_CACHE.stat().st_mtime >= SWIFT_SRC.stat().st_mtime:
        return str(VISION_BIN_CACHE)
    if not shutil.which("swiftc"):
        return None
    VISION_BIN_CACHE.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [
            "swiftc", "-O", str(SWIFT_SRC), "-o", str(VISION_BIN_CACHE),
            "-framework", "Vision", "-framework", "CoreImage", "-framework", "AppKit",
        ],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0 and VISION_BIN_CACHE.exists():
        return str(VISION_BIN_CACHE)
    return None


def matte_image_white_bg(src_path, dst_rgba_path, rescue_particles=True, border_trim=4):
    """
    Extract crisp RGBA foreground from a clean pure-white (#FFFFFF) image.
    Uses macOS Apple Vision neural subject lifting + chromatic floating-particle rescue
    so white fluffy fur keeps hair-strand precision AND detached sparkles/confetti stay intact.
    """
    orig = np.array(Image.open(src_path).convert("RGB"), dtype=np.float32)
    vis_bin = ensure_vision_matting_binary()
    vis_a = None

    if vis_bin:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
            tmp_m = tf.name
        try:
            r = subprocess.run([vis_bin, str(src_path), tmp_m], capture_output=True, text=True)
            if r.returncode == 0 and os.path.exists(tmp_m):
                vis_a = np.array(Image.open(tmp_m).convert("RGBA"), dtype=np.float32)[:, :, 3]
        finally:
            if os.path.exists(tmp_m):
                os.unlink(tmp_m)

    chroma = orig.max(axis=2) - orig.min(axis=2)
    white_dist = np.sqrt(((255.0 - orig) ** 2).sum(axis=2))
    rescue_chroma = np.clip((chroma - 20.0) / 26.0, 0.0, 1.0) * 255.0
    rescue_dark = np.clip((white_dist - 42.0) / 36.0, 0.0, 1.0) * 255.0
    rescue_a = np.maximum(rescue_chroma, rescue_dark)

    if border_trim > 0:
        b = border_trim
        rescue_a[:b, :] = 0
        rescue_a[-b:, :] = 0
        rescue_a[:, :b] = 0
        rescue_a[:, -b:] = 0

    if vis_a is not None:
        final_a = np.maximum(vis_a, rescue_a) if rescue_particles else vis_a
    else:
        # Pure-Python fallback when Apple Vision is unavailable
        final_a = np.clip((white_dist - 14.0) / 24.0, 0.0, 1.0) * 255.0
        final_a = np.maximum(final_a, rescue_a)

    final_a = np.where(final_a < 10.0, 0.0, final_a)
    out_rgba = np.dstack([orig, final_a]).astype(np.uint8)
    Image.fromarray(out_rgba).save(dst_rgba_path)


# =============================================================================
# 3. Unified Sticker Typography Renderer
# =============================================================================

def render_caption_rgba(text, fill_rgb, tilt_deg, font_path, font_idx, target_w=520, base_font_3=76, base_font_4=68):
    """Render supersampled 2x chunky rounded sticker text with thick pure-white border + soft shadow."""
    if not text:
        return None
    scale = 2
    font_size = base_font_3 if len(text) <= 3 else base_font_4
    font = ImageFont.truetype(font_path, font_size * scale, index=font_idx)
    cw, ch_h = int(target_w * 1.45) * scale, int(font_size * 2.8) * scale
    tmp = Image.new("RGBA", (cw, ch_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tmp)
    sw = max(8, int(round(font_size * 0.18)))
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=sw * scale)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (cw - tw) // 2 - bbox[0]
    ty = (ch_h - th) // 2 - bbox[1]

    shadow = Image.new("RGBA", (cw, ch_h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text(
        (tx, ty + 4 * scale), text, font=font,
        fill=(95, 62, 50, 115), stroke_width=(sw + 2) * scale, stroke_fill=(95, 62, 50, 115),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=3.5 * scale))

    fg = Image.new("RGBA", (cw, ch_h), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(fg)
    fdraw.text((tx, ty), text, font=font, fill=(255, 255, 255, 255), stroke_width=sw * scale, stroke_fill=(255, 255, 255, 255))
    fdraw.text((tx, ty), text, font=font, fill=(*fill_rgb, 255), stroke_width=2 * scale, stroke_fill=(*fill_rgb, 255))

    comb = Image.alpha_composite(shadow, fg)
    if abs(tilt_deg) > 0.05:
        comb = comb.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)
    ab = comb.getbbox()
    if ab:
        comb = comb.crop(ab)
    out_w, out_h = max(1, comb.width // scale), max(1, comb.height // scale)
    comb = comb.resize((out_w, out_h), Image.Resampling.LANCZOS)
    if comb.width > target_w:
        r = target_w / comb.width
        comb = comb.resize((int(comb.width * r), int(comb.height * r)), Image.Resampling.LANCZOS)
    return comb


# =============================================================================
# 4. 2.5D Elastic Warp & Semantic Vector VFX (Fast / Hybrid Engine)
# =============================================================================

def warp_rgba_premultiplied(img_rgba, map_x, map_y):
    arr = np.asarray(img_rgba, dtype=np.float32)
    h, w, _ = arr.shape
    a = arr[:, :, 3:4] / 255.0
    pm = np.concatenate([arr[:, :, :3] * a, arr[:, :, 3:4]], axis=2)

    x0 = np.floor(map_x).astype(np.int32)
    y0 = np.floor(map_y).astype(np.int32)
    fx = (map_x - x0)[:, :, None]
    fy = (map_y - y0)[:, :, None]

    v00 = (x0 >= 0) & (x0 < w) & (y0 >= 0) & (y0 < h)
    v10 = (x0 + 1 >= 0) & (x0 + 1 < w) & (y0 >= 0) & (y0 < h)
    v01 = (x0 >= 0) & (x0 < w) & (y0 + 1 >= 0) & (y0 + 1 < h)
    v11 = (x0 + 1 >= 0) & (x0 + 1 < w) & (y0 + 1 >= 0) & (y0 + 1 < h)

    x0c, x1c = np.clip(x0, 0, w - 1), np.clip(x0 + 1, 0, w - 1)
    y0c, y1c = np.clip(y0, 0, h - 1), np.clip(y0 + 1, 0, h - 1)

    out_pm = (
        pm[y0c, x0c] * v00[:, :, None] * (1.0 - fx) * (1.0 - fy)
        + pm[y0c, x1c] * v10[:, :, None] * fx * (1.0 - fy)
        + pm[y1c, x0c] * v01[:, :, None] * (1.0 - fx) * fy
        + pm[y1c, x1c] * v11[:, :, None] * fx * fy
    )
    out_a = out_pm[:, :, 3:4]
    safe_a = np.where(out_a > 1.0, out_a / 255.0, 1.0)
    out_rgb = np.where(out_a > 1.0, np.clip(out_pm[:, :, :3] / safe_a, 0.0, 255.0), 0.0)
    return Image.fromarray(np.concatenate([out_rgb, np.clip(out_a, 0.0, 255.0)], axis=2).astype(np.uint8))


def apply_elastic_deform(base_im, meta, params, x_grid, y_grid):
    ax = params.get("ax", meta["cx"])
    ay = params.get("ay", meta["bottom"] - 10.0)
    x = x_grid - params.get("tx", 0.0)
    y = y_grid - params.get("ty", 0.0)

    rot_deg = params.get("rot", 0.0)
    if abs(rot_deg) > 1e-4:
        rx, ry = params.get("rx", ax), params.get("ry", ay)
        rad = math.radians(-rot_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        dx, dy = x - rx, y - ry
        x = dx * ca - dy * sa + rx
        y = dx * sa + dy * ca + ry

    sx, sy = params.get("sx", 1.0), params.get("sy", 1.0)
    if abs(sx - 1.0) > 1e-4 or abs(sy - 1.0) > 1e-4:
        x = (x - ax) / sx + ax
        y = (y - ay) / sy + ay

    sway, top_lag = params.get("sway", 0.0), params.get("top_lag", 0.0)
    if abs(sway) > 1e-4 or abs(top_lag) > 1e-4:
        frac = np.clip((ay - y) / max(80.0, meta["h"]), 0.0, 1.3)
        x = x - sway * (frac ** 1.45) - top_lag * (frac ** 2.6)

    hshake = params.get("hshake", 0.0)
    if abs(hshake) > 1e-4:
        frac = np.clip((ay - y) / max(80.0, meta["h"]), 0.0, 1.2)
        x = x - hshake * np.sin(frac * math.pi * 0.9)

    bulge_k = params.get("bulge_k", 0.0)
    if abs(bulge_k) > 1e-4:
        bcx = params.get("bulge_cx", meta["cx"])
        bcy = params.get("bulge_cy", meta["cy"] + 15.0)
        br = params.get("bulge_r", 110.0)
        dx, dy = x - bcx, y - bcy
        factor = 1.0 - bulge_k * np.exp(-(dx * dx + dy * dy) / (br * br))
        x = bcx + dx * factor
        y = bcy + dy * factor

    return warp_rgba_premultiplied(base_im, x, y)


def _draw_star4(draw, cx, cy, r, fill, outline=(255, 255, 255, 230), ow=3):
    pts = [(cx + math.cos(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.34),
            cy + math.sin(i * math.pi / 4) * (r if i % 2 == 0 else r * 0.34)) for i in range(8)]
    if ow > 0:
        draw.polygon(pts, fill=outline)
        pts_in = [(cx + math.cos(i * math.pi / 4) * max(1, (r - ow) if i % 2 == 0 else (r * 0.34 - ow * 0.5)),
                   cy + math.sin(i * math.pi / 4) * max(1, (r - ow) if i % 2 == 0 else (r * 0.34 - ow * 0.5))) for i in range(8)]
        draw.polygon(pts_in, fill=fill)
    else:
        draw.polygon(pts, fill=fill)


def _draw_star5(draw, cx, cy, r, rot, fill):
    pts = [(cx + math.cos(rot + i * math.pi / 5 - math.pi / 2) * (r if i % 2 == 0 else r * 0.45),
            cy + math.sin(rot + i * math.pi / 5 - math.pi / 2) * (r if i % 2 == 0 else r * 0.45)) for i in range(10)]
    draw.polygon(pts, fill=fill)


def _draw_heart(draw, cx, cy, size, rot_deg, fill, alpha=255):
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for i in range(28):
        th = 2.0 * math.pi * i / 28.0
        px = (math.sin(th) ** 3) * size
        py = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th)) / 16.0 * size
        pts.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    draw.polygon(pts, fill=(*fill[:3], int(alpha)))


def _draw_coin(draw, cx, cy, r, spin_scale, alpha=255):
    rx, ry, a = max(3, r * abs(spin_scale)), r, int(alpha)
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 206, 52, a), outline=(218, 138, 18, a), width=4)
    hsx, hsy = max(2, rx * 0.28), ry * 0.28
    draw.rectangle([cx - hsx, cy - hsy, cx + hsx, cy + hsy], fill=(195, 118, 16, a))


def _draw_teardrop(draw, cx, cy, r, angle_deg, alpha=235):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for i in range(24):
        th = 2.0 * math.pi * i / 24.0
        px = r * 0.68 * math.sin(th) * (1.0 - 0.35 * math.cos(th))
        py = -r * 1.15 * math.cos(th)
        pts.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    draw.polygon(pts, fill=(92, 196, 255, int(alpha)), outline=(255, 255, 255, int(alpha * 0.85)))


def _draw_bubble(draw, cx, cy, r, alpha=190):
    a = int(alpha)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 244, 255, int(a * 0.38)), outline=(255, 255, 255, a), width=4)
    hr = r * 0.28
    draw.ellipse([cx - r * 0.34 - hr, cy - r * 0.34 - hr * 0.75, cx - r * 0.34 + hr, cy - r * 0.34 + hr * 0.75], fill=(255, 255, 255, int(a * 0.9)))


def _draw_anger_vein(draw, cx, cy, r, alpha=255):
    a = int(alpha)
    for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        pts = [(cx + dx * r * 0.25, cy + dy * r * 0.92), (cx + dx * r * 0.26, cy + dy * r * 0.26), (cx + dx * r * 0.92, cy + dy * r * 0.25)]
        draw.line(pts, fill=(255, 255, 255, a), width=14, joint="curve")
        draw.line(pts, fill=(232, 42, 42, a), width=7, joint="curve")


def draw_vfx_layer(kind, t, meta, cell, font_path, font_idx):
    S = 2
    layer = Image.new("RGBA", (cell * S, cell * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    w = 2.0 * math.pi * t
    cx, cy = meta["cx"] * S, meta["cy"] * S

    if kind in ("jump_lantern", "gentle_bounce"):
        for bx, by, ph, col in [(84, 108, 0.0, (255, 208, 52)), (402, 118, 0.33, (255, 92, 72)), (68, 250, 0.66, (255, 214, 70)), (418, 224, 0.18, (255, 180, 48))]:
            p = (t + ph) % 1.0
            sc = math.sin(p * math.pi)
            if sc > 0.05:
                _draw_star4(draw, bx * S, (by - 22 * p) * S, (15 + 14 * sc) * S * 0.65, (*col, int(255 * sc)))
    elif kind == "bow_greet":
        for i, (bx, by, ph) in enumerate([(92, 170, 0.0), (390, 165, 0.5), (118, 104, 0.28), (366, 106, 0.78)]):
            p = (t + ph) % 1.0
            al = math.sin(p * math.pi) * 245
            if i < 2:
                _draw_heart(draw, (bx + math.sin(p * 6) * 8) * S, (by - 42 * p) * S, 15 * S, math.sin(p * 6) * 12, (242, 74, 86), al)
            else:
                _draw_star4(draw, bx * S, (by - 32 * p) * S, 16 * S * math.sin(p * math.pi), (255, 206, 52, int(al)))
    elif kind == "cool_groove":
        for dx, ph, col in [(-14, 0.0, (255, 255, 255)), (34, math.pi, (255, 245, 170))]:
            g = max(0.0, math.sin(w * 2.0 + ph))
            if g > 0.1:
                _draw_star4(draw, (meta["cx"] + dx) * S, (meta["cy"] - 35) * S, 21 * g * S, (*col, int(250 * g)), ow=0)
    elif kind == "popper_confetti":
        colors = [(238, 52, 48), (255, 202, 42), (255, 112, 156), (255, 146, 38), (92, 204, 132)]
        for vx, vy, ph, ci in [(-52, -98, 0.0, 0), (-18, -118, 0.15, 1), (26, -112, 0.3, 2), (-68, -62, 0.45, 3), (8, -94, 0.6, 0), (48, -82, 0.75, 1), (-34, -124, 0.22, 4)]:
            p = (t + ph) % 1.0
            px, py = 115 + vx * p, 165 + vy * p + 44 * p * p
            al = int(255 * min(1.0, p * 4.5) * max(0.0, 1.0 - max(0.0, p - 0.65) / 0.35))
            if al < 15:
                continue
            ang = p * 8.0 + ci
            pts = [(px * S + dx * math.cos(ang) - dy * math.sin(ang), py * S + dx * math.sin(ang) + dy * math.cos(ang)) for dx, dy in [(-16, -8), (16, -8), (16, 8), (-16, 8)]]
            draw.polygon(pts, fill=(*colors[ci], al))
    elif kind in ("cozy_apple", "hug_hearts"):
        for bx, by, ph, sz in [(90, 180, 0.0, 17), (390, 172, 0.3, 16), (120, 106, 0.55, 13), (364, 102, 0.8, 14)]:
            p = (t + ph) % 1.0
            _draw_heart(draw, (bx + math.sin(p * 6.28) * 11) * S, (by - 42 * p) * S, sz * S, math.sin(p * 6.28) * 16, (246, 82, 118), math.sin(p * math.pi) * 245)
    elif kind in ("caishen_coins", "roll_ingots"):
        for bx, by, ph, r in [(96, 145, 0.0, 16), (388, 152, 0.33, 16), (146, 88, 0.66, 13), (344, 90, 0.18, 13)]:
            p = (t + ph) % 1.0
            dy = (-36 * p) if kind == "caishen_coins" else (36 * p)
            _draw_coin(draw, bx * S, (by + dy) * S, r * S, math.cos(p * math.pi * 2.5), math.sin(p * math.pi) * 245)
    elif kind in ("thumbs_nod", "foodie_bounce"):
        for bx, by, ph in [(76, 150, 0.0), (404, 150, 0.45), (240, 56, 0.25), (108, 96, 0.7)]:
            p = (t * 2.0 + ph) % 1.0
            sc = math.sin(p * math.pi)
            _draw_star4(draw, bx * S, (by - 10 * p) * S, 17 * sc * S, (255, 198, 42, int(250 * sc)))
    elif kind == "float_stars":
        for bx, by, ph, r in [(82, 220, 0.0, 15), (400, 210, 0.2, 16), (110, 105, 0.45, 13), (374, 100, 0.68, 14)]:
            p = (t + ph) % 1.0
            al = int(math.sin(p * math.pi) * 250)
            if al > 15:
                _draw_star5(draw, (bx + math.sin(p * 6.28) * 10) * S, (by - 40 * p) * S, r * S, p * 3.0, (255, 206, 48, al))
    elif kind == "glam_swagger":
        for bx, by, ph in [(256, 68, 0.0), (88, 198, 0.45), (392, 180, 0.7)]:
            p = (t + ph) % 1.0
            sc = math.sin(p * math.pi)
            _draw_star4(draw, bx * S, by * S, 18 * sc * S, (255, 232, 118, int(255 * sc)))
    elif kind == "demand_puff":
        _draw_anger_vein(draw, 376 * S, 96 * S, 24 * (0.85 + 0.25 * math.sin(w * 2.0)) * S, 250)
    elif kind == "ecstatic_wiggle":
        for bx, by, ph, is_h in [(92, 165, 0.0, True), (388, 155, 0.25, True), (128, 92, 0.5, False), (358, 96, 0.75, False)]:
            p = (t + ph) % 1.0
            al = math.sin(p * math.pi) * 250
            if is_h:
                _draw_heart(draw, bx * S, (by - 38 * p) * S, 15 * S, 0, (246, 78, 112), al)
            else:
                _draw_star4(draw, bx * S, (by - 28 * p) * S, 17 * S * math.sin(p * math.pi), (255, 206, 48, int(al)))
    elif kind == "boss_flick":
        for bx, by, ph in [(362, 165, 0.0), (402, 195, 0.33), (382, 128, 0.66)]:
            p = (t + ph) % 1.0
            sc = math.sin(p * math.pi)
            _draw_star4(draw, (bx + 14 * p) * S, (by - 20 * p) * S, 18 * sc * S, (255, 212, 48, int(255 * sc)))
    elif kind == "sprint_speed":
        for bx, by, ln, ph in [(340, 115, 78, 0.0), (355, 165, 92, 0.35), (345, 225, 84, 0.7), (330, 285, 76, 0.2)]:
            p = (t * 2.0 + ph) % 1.0
            x0 = (bx + 65 * p) * S
            x1 = x0 + ln * S * (0.6 + 0.4 * math.sin(p * math.pi))
            al = int(235 * math.sin(p * math.pi))
            draw.line([x0, by * S, x1, by * S], fill=(255, 110, 74, al), width=7)
    elif kind in ("sob_tears", "laugh_roll"):
        arcs = (
            [(158, 178, -28, 86, 0.0), (288, 174, 24, 88, 0.35), (144, 192, -38, 92, 0.65), (304, 188, 36, 94, 0.85)]
            if kind == "sob_tears"
            else [(158, 172, -74, -46, 0.0), (148, 182, -82, -26, 0.33), (324, 198, 72, -38, 0.16), (332, 208, 80, -18, 0.5)]
        )
        for ox, oy, vx, vy, ph in arcs:
            p = (t * 2.0 + ph) % 1.0
            grav = 68 if kind == "laugh_roll" else 0
            px, py = ox + vx * p, oy + vy * p + grav * p * p
            al = int(245 * min(1.0, p * 4.5) * (1.0 - max(0.0, p - 0.68) / 0.32))
            if al > 15:
                _draw_teardrop(draw, px * S, py * S, 11 * S, -28 if vx < 0 else 28, al)
    elif kind == "tangyuan_steam":
        for ox, ph in [(106, 0.0), (132, 0.35), (156, 0.7)]:
            p = (t + ph) % 1.0
            al = int(195 * math.sin(p * math.pi))
            if al > 15:
                pts = [((ox + math.sin(k * 0.6 + p * 6.28) * 7.5) * S, (212 - p * 48 - k * 5.8) * S) for k in range(10)]
                draw.line(pts, fill=(255, 255, 255, al), width=8, joint="curve")
    elif kind == "belly_burp":
        if t < 0.72:
            p = t / 0.72
            _draw_bubble(draw, (204 - 24 * p) * S, (206 - 72 * (p ** 1.25)) * S, (6 + 22 * math.sin(p * math.pi * 0.65)) * S, 225)
    elif kind == "sleepy_zzz":
        zf = ImageFont.truetype(font_path, 42, index=font_idx)
        for ox, oy, ph in [(345, 135, 0.0), (376, 108, 0.33), (324, 152, 0.66)]:
            p = (t + ph) % 1.0
            al = int(245 * math.sin(p * math.pi))
            if al > 15:
                draw.text(((ox + p * 28) * S, (oy - p * 64) * S), "Z", font=zf, fill=(104, 152, 232, al), stroke_width=6, stroke_fill=(255, 255, 255, al))
    elif kind in ("scale_shock", "headshake_panic"):
        f_exc = ImageFont.truetype(font_path, 58, index=font_idx)
        p1 = 0.5 + 0.5 * math.sin(w * 3.0)
        draw.text((76 * S, (82 - 10 * p1) * S), "!", font=f_exc, fill=(235, 52, 46, 245), stroke_width=8, stroke_fill=(255, 255, 255, 245))
        draw.text((378 * S, (86 - 10 * (1 - p1)) * S), "!", font=f_exc, fill=(235, 52, 46, 245), stroke_width=8, stroke_fill=(255, 255, 255, 245))
        for ox, oy, vx, ph in [(100, 150, -24, 0.0), (380, 150, 24, 0.5)]:
            p = (t * 2.0 + ph) % 1.0
            _draw_teardrop(draw, (ox + vx * p) * S, (oy + 32 * p) * S, 10 * S, -22 if vx < 0 else 22, int(240 * math.sin(p * math.pi)))
    elif kind == "smug_hmph":
        for ph, oy in [(0.0, 175), (0.5, 195)]:
            p = (t + ph) % 1.0
            al = int(220 * math.sin(p * math.pi))
            if al > 15:
                bx, by, r = (102 - 42 * p) * S, (oy - 18 * p) * S, (11 + 12 * p) * S
                draw.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 255, 255, al), outline=(215, 205, 200, int(al * 0.85)), width=3)
    elif kind == "pouch_fireworks":
        for bx, by, ph, col in [(86, 108, 0.0, (255, 198, 42)), (394, 102, 0.5, (246, 68, 62)), (240, 56, 0.25, (255, 214, 72))]:
            p = (t + ph) % 1.0
            al = int(250 * min(1.0, p * 4.0) * max(0.0, 1.0 - max(0.0, p - 0.55) / 0.45))
            if al > 15:
                for i in range(8):
                    ang = i * math.pi / 4.0 + ph * 3.0
                    r0, r1 = (6 + 24 * p) * S, (14 + 38 * p) * S
                    draw.line([bx * S + math.cos(ang) * r0, by * S + math.sin(ang) * r0, bx * S + math.cos(ang) * r1, by * S + math.sin(ang) * r1], fill=(*col, al), width=5)

    return layer.resize((cell, cell), Image.Resampling.LANCZOS)


def motion_params(kind, t, meta):
    w = 2.0 * math.pi * t
    s1, c1, s2, c2, s3, s4 = math.sin(w), math.cos(w), math.sin(2 * w), math.cos(2 * w), math.sin(3 * w), math.sin(4 * w)
    p, cap_sc, cap_dy, cap_rot = {}, 1.0, 0.0, 0.0

    if kind == "jump_lantern":
        hop = abs(s1)
        sq = 1.0 + 0.075 * c2
        p = {"ty": -26.0 * (hop ** 0.78), "sy": 1.0 / sq, "sx": sq, "rot": 4.2 * s1, "sway": 6.0 * s1}
        cap_sc, cap_dy = 1.0 + 0.035 * hop, -3.0 * hop
    elif kind == "bow_greet":
        bow = 0.5 - 0.5 * c2
        p = {"ty": 8.0 * bow, "sy": 1.0 - 0.085 * bow, "sx": 1.0 + 0.065 * bow, "sway": 5.0 * s1, "top_lag": 9.0 * s1}
        cap_sc = 1.0 + 0.03 * bow
    elif kind == "cool_groove":
        p = {"sway": 16.0 * s1, "top_lag": 10.0 * math.sin(w - 0.6), "ty": -5.0 * abs(s2)}
        cap_rot, cap_sc = 2.4 * s1, 1.0 + 0.025 * abs(s1)
    elif kind == "popper_confetti":
        burst = max(0.0, s2)
        p = {"ty": -14.0 * burst, "sy": 1.0 + 0.06 * burst, "sx": 1.0 - 0.04 * burst, "rot": 5.0 * s1}
        cap_sc, cap_rot = 1.0 + 0.045 * burst, 2.0 * s2
    elif kind in ("cozy_apple", "tangyuan_steam"):
        p = {"sway": 10.5 * s1, "top_lag": 6.0 * math.sin(w - 0.5), "sy": 1.0 + 0.03 * s2, "sx": 1.0 - 0.02 * s2}
        cap_rot = 1.5 * s1
    elif kind in ("caishen_coins", "thumbs_nod", "pouch_fireworks"):
        bop = abs(s2)
        p = {"ty": -13.0 * bop, "sy": 1.0 + 0.06 * (bop - 0.4), "sx": 1.0 - 0.045 * (bop - 0.4), "sway": 7.0 * s1}
        cap_sc = 1.0 + 0.04 * bop
    elif kind == "roll_ingots":
        p = {"rot": 11.5 * s1, "rx": meta["cx"], "ry": meta["cy"] + 45.0, "tx": 10.0 * s1}
        cap_rot = 2.8 * s1
    elif kind == "float_stars":
        p = {"ty": -14.0 * (0.5 - 0.5 * c1), "sway": 7.0 * s1, "top_lag": 8.0 * math.sin(w - 0.7)}
        cap_dy = -3.5 * (0.5 - 0.5 * c1)
    elif kind == "glam_swagger":
        p = {"rot": 6.5 * s1, "sway": 12.0 * s1, "ty": -6.0 * abs(s2)}
        cap_rot, cap_sc = 2.2 * s1, 1.0 + 0.03 * abs(s2)
    elif kind == "demand_puff":
        puff = 0.5 - 0.5 * c2
        p = {"bulge_k": 0.13 * puff, "bulge_cx": meta["cx"], "bulge_cy": meta["cy"] - 10.0, "bulge_r": 125.0, "sx": 1.0 + 0.055 * puff, "sy": 1.0 + 0.035 * puff, "tx": 6.0 * s2}
        cap_sc = 1.0 + 0.05 * puff
    elif kind == "ecstatic_wiggle":
        p = {"sway": 13.0 * s2, "ty": -9.0 * abs(s2), "sy": 1.0 + 0.04 * abs(s2)}
        cap_sc, cap_rot = 1.0 + 0.04 * abs(s2), 2.0 * s2
    elif kind == "boss_flick":
        flick = max(0.0, s1) ** 1.6
        p = {"sway": 9.0 * s1, "tx": 8.0 * flick, "sx": 1.0 + 0.04 * flick, "sy": 1.0 + 0.04 * flick}
        cap_sc = 1.0 + 0.04 * flick
    elif kind == "sprint_speed":
        p = {"ty": -11.0 * abs(s3), "tx": -7.0 * s2, "rot": -4.0 + 3.5 * s3}
        cap_rot, cap_sc = -1.5 + 1.8 * s3, 1.0 + 0.035 * abs(s3)
    elif kind == "sob_tears":
        p = {"tx": 3.5 * s4, "rot": 5.5 * s2, "rx": meta["cx"], "ry": meta["cy"] + 30.0}
        cap_dy = 2.0 * s4
    elif kind == "foodie_bounce":
        b = abs(s3)
        p = {"ty": -13.0 * b, "sy": 1.0 + 0.06 * (b - 0.4), "sx": 1.0 - 0.045 * (b - 0.4), "sway": 7.0 * s2}
        cap_sc = 1.0 + 0.045 * b
    elif kind == "belly_burp":
        br = 0.5 - 0.5 * c1
        p = {"bulge_k": 0.16 * br, "bulge_cx": meta["cx"], "bulge_cy": meta["cy"] + 46.0, "bulge_r": 120.0, "sx": 1.0 + 0.04 * br, "sy": 1.0 - 0.03 * br}
        cap_sc = 1.0 + 0.025 * br
    elif kind == "sleepy_zzz":
        if t < 0.72:
            d = math.sin((t / 0.72) * math.pi * 0.5)
            p = {"ty": 10.0 * d, "sway": 10.0 * d, "sy": 1.0 - 0.055 * d, "sx": 1.0 + 0.045 * d}
        else:
            sn = math.sin(((t - 0.72) / 0.28) * math.pi)
            p = {"ty": -9.0 * sn, "sy": 1.0 + 0.06 * sn, "sx": 1.0 - 0.04 * sn}
        cap_dy = 2.0 * s1
    elif kind == "scale_shock":
        puff = 0.5 + 0.5 * s2
        p = {"tx": 5.0 * s4, "hshake": 6.5 * math.sin(5 * w), "bulge_k": 0.14 * puff, "bulge_cx": meta["cx"], "bulge_cy": meta["cy"] - 8.0, "bulge_r": 145.0}
        cap_sc, cap_rot = 1.0 + 0.05 * puff, 2.0 * s4
    elif kind == "headshake_panic":
        p = {"hshake": 18.0 * s3, "sway": 10.0 * s3, "tx": 4.0 * s4, "ty": -5.0 * abs(s3)}
        cap_rot, cap_sc = 3.0 * s3, 1.0 + 0.04 * abs(s3)
    elif kind == "smug_hmph":
        puff = 0.5 - 0.5 * c1
        p = {"bulge_k": 0.14 * puff, "bulge_cx": meta["cx"], "bulge_cy": meta["cy"] - 12.0, "bulge_r": 122.0, "sway": -10.0 * puff, "rot": -4.0 * puff}
        cap_sc = 1.0 + 0.03 * puff
    elif kind == "hug_hearts":
        lean = 0.5 - 0.5 * c2
        p = {"sx": 1.0 + 0.075 * lean, "sy": 1.0 + 0.075 * lean, "ay": meta["cy"], "sway": 9.0 * s1, "ty": -6.0 * lean}
        cap_sc = 1.0 + 0.045 * lean
    elif kind == "laugh_roll":
        p = {"rot": 10.0 * s2, "rx": meta["cx"], "ry": meta["cy"] + 36.0, "ty": -6.0 * abs(s4), "bulge_k": 0.08 * abs(s4), "bulge_cx": meta["cx"], "bulge_cy": meta["cy"] + 25.0, "bulge_r": 115.0}
        cap_rot, cap_sc = 3.2 * s2, 1.0 + 0.045 * abs(s4)
    else:
        hop = abs(s2)
        p = {"ty": -12.0 * hop, "sy": 1.0 + 0.05 * (hop - 0.4), "sx": 1.0 - 0.04 * (hop - 0.4), "sway": 6.0 * s1}
        cap_sc = 1.0 + 0.03 * hop
    return p, cap_sc, cap_dy, cap_rot


# =============================================================================
# 5. GIF / APNG Encoders & Sprite/Video Frame Extractors
# =============================================================================

def encode_transparent_gif_ffmpeg(frames_rgba, out_path, fps=15, max_colors=255, alpha_thresh=118):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("需要安装 ffmpeg 才能编码高质量无白边透明 GIF（macOS 可运行 brew install ffmpeg）。")
    with tempfile.TemporaryDirectory() as tmpd:
        for i, fr in enumerate(frames_rgba):
            fr.save(os.path.join(tmpd, f"f_{i:03d}.png"))
        inp = os.path.join(tmpd, "f_%03d.png")
        pal = os.path.join(tmpd, "palette.png")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", inp,
             "-vf", f"palettegen=max_colors={max_colors}:reserve_transparent=1:stats_mode=diff", pal],
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", inp, "-i", pal,
             "-lavfi", f"paletteuse=dither=sierra2_4a:alpha_threshold={alpha_thresh}:diff_mode=rectangle",
             "-loop", "0", str(out_path)],
            check=True,
        )


def save_wechat_gif_under_limit(frames_240, out_path, fps=15, alpha_thresh=118, max_bytes=WECHAT_MAX_GIF_BYTES):
    """Encode 240x240 transparent GIF guaranteed <= max_bytes (default 500KB)."""
    encode_transparent_gif_ffmpeg(frames_240, out_path, fps=fps, max_colors=255, alpha_thresh=alpha_thresh)
    if os.path.getsize(out_path) <= max_bytes:
        return
    for cols in (192, 144, 96):
        encode_transparent_gif_ffmpeg(frames_240, out_path, fps=fps, max_colors=cols, alpha_thresh=alpha_thresh)
        if os.path.getsize(out_path) <= max_bytes:
            return
    # Last resort: subsample frames smoothly
    sub = frames_240[::2]
    encode_transparent_gif_ffmpeg(sub, out_path, fps=max(8, fps // 2), max_colors=128, alpha_thresh=alpha_thresh)


def save_apng(frames_rgba, out_path, fps=15):
    dur = max(20, int(round(1000.0 / fps)))
    frames_rgba[0].save(
        out_path, format="PNG", save_all=True, append_images=frames_rgba[1:],
        duration=dur, loop=0, disposal=2, blend=0, optimize=False,
    )


def stabilize_and_place_frame(rgba_im, cell=480, max_w=376, max_h=360):
    """
    Center-bottom stabilize a matted character frame so sprite-sheet / I2V frames
    never jitter horizontally or jump vertically between frames.
    """
    a = np.array(rgba_im.getchannel("A"))
    ys, xs = np.where(a > 18)
    if len(xs) == 0:
        return Image.new("RGBA", (cell, cell), (0, 0, 0, 0)), {"bottom": cell - 96}
    x0, x1 = max(0, int(xs.min()) - 4), min(rgba_im.width, int(xs.max()) + 5)
    y0, y1 = max(0, int(ys.min()) - 4), min(rgba_im.height, int(ys.max()) + 5)
    cropped = rgba_im.crop((x0, y0, x1, y1))
    r = min(max_w / cropped.width, max_h / cropped.height)
    nw, nh = max(1, int(round(cropped.width * r))), max(1, int(round(cropped.height * r)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
    sx = (cell - nw) // 2
    sy = 26 + (max_h - nh)
    canvas.alpha_composite(resized, (sx, sy))
    return canvas, {"bottom": sy + nh}


def extract_sprite_frames(sprite_path, grid_n=None, keep_frames=None, cell=480):
    """Slice a 3x3 or 4x4 true frame-by-frame sprite sheet, matte every frame, and stabilize."""
    im = Image.open(sprite_path).convert("RGBA")
    if grid_n is None:
        grid_n = 4 if im.width >= 960 and (im.width % 4 == 0) else 3
    cw, ch = im.width // grid_n, im.height // grid_n
    raw_cells = [im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)) for r in range(grid_n) for c in range(grid_n)]
    if keep_frames and len(keep_frames) == 2:
        raw_cells = raw_cells[keep_frames[0] - 1 : keep_frames[1]]

    frames = []
    bottom = cell - 96
    with tempfile.TemporaryDirectory() as tmpd:
        for i, c_im in enumerate(raw_cells):
            # If already truly transparent, keep alpha; otherwise run Vision matting
            lo_a = c_im.getchannel("A").getextrema()[0]
            if lo_a > 240:
                sp = os.path.join(tmpd, f"s_{i:02d}.png")
                mp = os.path.join(tmpd, f"m_{i:02d}.png")
                c_im.convert("RGB").save(sp)
                matte_image_white_bg(sp, mp, rescue_particles=True, border_trim=3)
                m_im = Image.open(mp).convert("RGBA")
            else:
                m_im = c_im
            placed, meta = stabilize_and_place_frame(m_im, cell=cell)
            bottom = meta["bottom"]
            frames.append(placed)
    return frames, bottom


def extract_video_frames(video_path, target_frames=16, pingpong=False, cell=480):
    """Extract evenly spaced frames from an I2V clip, matte every frame, and stabilize."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("video 模式需要本机安装 ffmpeg。")
    frames = []
    bottom = cell - 96
    with tempfile.TemporaryDirectory() as tmpd:
        # Extract frames at ~12fps up to 24 frames then sample evenly
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video_path),
             "-vf", "fps=12", os.path.join(tmpd, "v_%03d.png")],
            check=True,
        )
        all_f = sorted(glob.glob(os.path.join(tmpd, "v_*.png")))
        if not all_f:
            raise RuntimeError(f"无法从视频抽帧: {video_path}")
        if pingpong:
            half = max(4, target_frames // 2 + 1)
            idxs = np.linspace(0, len(all_f) - 1, min(half, len(all_f))).round().astype(int).tolist()
            chosen = [all_f[i] for i in idxs] + [all_f[i] for i in reversed(idxs[1:-1])]
        else:
            idxs = np.linspace(0, len(all_f) - 1, min(target_frames, len(all_f))).round().astype(int).tolist()
            chosen = [all_f[i] for i in idxs]

        for i, fp in enumerate(chosen):
            mp = os.path.join(tmpd, f"vm_{i:02d}.png")
            matte_image_white_bg(fp, mp, rescue_particles=True, border_trim=3)
            placed, meta = stabilize_and_place_frame(Image.open(mp).convert("RGBA"), cell=cell)
            bottom = meta["bottom"]
            frames.append(placed)
    return frames, bottom


# =============================================================================
# 6. CLI Subcommands
# =============================================================================

def load_project(proj_dir):
    p = Path(proj_dir).resolve()
    cfg_path = p / "project.json"
    if not cfg_path.exists():
        sys.exit(f"找不到 {cfg_path}，请先运行 hunter_emo.py init 创建工程。")
    return p, json.loads(cfg_path.read_text(encoding="utf-8"))


def cmd_init(args):
    p = Path(args.project_dir).resolve()
    for sub in [
        "01_IP_Concepts",
        "02_Master_Character",
        "03_Raw_Batches",
        "04_Cutouts_And_Sheet/mattes",
        "04_Cutouts_And_Sheet/singles_600px",
        "04_Cutouts_And_Sheet/singles_240px",
        "05_Animated_Stickers/sprite_sheets",
        "05_Animated_Stickers/video_clips",
        "05_Animated_Stickers/gifs_240px",
        "05_Animated_Stickers/gifs_480px",
        "06_WeChat_Submit_Pack/assets_raw",
        "06_WeChat_Submit_Pack/submit/表情图",
        "06_WeChat_Submit_Pack/备用表情",
    ]:
        (p / sub).mkdir(parents=True, exist_ok=True)

    cfg = p / "project.json"
    if not cfg.exists() or args.force:
        cols = 5 if args.count == 25 else (6 if args.count == 24 else 4)
        rows = math.ceil(args.count / cols)
        data = {
            "name": args.name,
            "intro": args.intro or f"一只超可爱又戏精的原创小角色，专为日常聊天与斗图打造的{args.name}表情包！",
            "copyright": args.copyright,
            "reward_line": args.reward_line,
            "master_character": "02_Master_Character/master.jpg",
            "grid": {"cols": cols, "rows": rows, "cell_px": 600},
            "typography": {"color_hex": args.color, "outline_hex": "#FFFFFF"},
            "animation": {"frames": 18, "fps": 15, "wechat_max_kb": 500, "alpha_threshold": 118},
            "raw_batches": [],
            "submit_ids": list(range(1, min(args.count, 24) + 1)),
            "stickers": [
                {"id": i, "word": f"表情{i:02d}", "caption": f"表情{i:02d}", "tilt": -2.0 if i % 2 else 2.0, "motion": "gentle_bounce"}
                for i in range(1, args.count + 1)
            ],
        }
        cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Hunter Emo 工程已初始化：{p}")


def cmd_board(args):
    imgs = [x.strip() for x in args.images.split(",") if x.strip()]
    labels = [x.strip() for x in args.labels.split(",")] if args.labels else [f"方案 {chr(65 + i)}" for i in range(len(imgs))]
    font_path, font_idx = find_cjk_font(prefer_sticker=False)
    title_font = ImageFont.truetype(font_path, 38, index=font_idx)
    label_font = ImageFont.truetype(font_path, 28, index=font_idx)

    n = len(imgs)
    card, pad, hh, fh = 760, 44, 96, 84
    w = pad * (n + 1) + card * n
    h = hh + card + fh + pad
    canvas = Image.new("RGB", (w, h), (251, 248, 243))
    draw = ImageDraw.Draw(canvas)

    tb = draw.textbbox((0, 0), args.title, font=title_font)
    draw.text(((w - (tb[2] - tb[0])) // 2, 28), args.title, fill=(68, 50, 42), font=title_font)

    for idx, (ip, lbl) in enumerate(zip(imgs, labels)):
        im = ImageOps.fit(Image.open(ip).convert("RGB"), (card, card), Image.Resampling.LANCZOS)
        x, y = pad + idx * (card + pad), hh
        draw.rounded_rectangle([x - 4, y - 4, x + card + 4, y + card + 4], radius=24, outline=(228, 217, 206), width=3)
        mask = Image.new("L", (card, card), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, card, card], radius=22, fill=255)
        canvas.paste(im, (x, y), mask)
        lb = draw.textbbox((0, 0), lbl, font=label_font)
        draw.text((x + (card - (lb[2] - lb[0])) // 2, y + card + 26), lbl, fill=(85, 62, 52), font=label_font)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=94)
    print(f"对比板已输出：{out} ({canvas.size[0]}x{canvas.size[1]})")


def cmd_slice_and_matte(args):
    p, proj = load_project(args.project_dir)
    matte_dir = p / "04_Cutouts_And_Sheet" / "mattes"
    matte_dir.mkdir(parents=True, exist_ok=True)

    batches = proj.get("raw_batches") or []
    if not batches:
        sys.exit("project.json 中 raw_batches 为空，请填入 2x2 或 1x1 原图批次清单。")

    count = 0
    with tempfile.TemporaryDirectory() as tmpd:
        for b in batches:
            bp = p / b["file"]
            if not bp.exists():
                sys.exit(f"找不到批次原图：{bp}")
            im = Image.open(bp).convert("RGB")
            layout = b.get("layout", "2x2").lower()
            ids = b["ids"]
            if layout == "2x2":
                hw, hh = im.width // 2, im.height // 2
                boxes = [(0, 0, hw, hh), (hw, 0, im.width, hh), (0, hh, hw, im.height), (hw, hh, im.width, im.height)]
            elif layout == "3x3":
                cw, ch = im.width // 3, im.height // 3
                boxes = [(c * cw, r * ch, (c + 1) * cw, (r + 1) * ch) for r in range(3) for c in range(3)]
            else:
                boxes = [(0, 0, im.width, im.height)]

            for sid, box in zip(ids, boxes):
                crop_p = os.path.join(tmpd, f"crop_{sid:02d}.png")
                im.crop(box).save(crop_p)
                dst_m = matte_dir / f"clean_{sid:02d}.png"
                matte_image_white_bg(crop_p, dst_m, rescue_particles=True, border_trim=4)
                count += 1
                print(f"[matte {count}] id={sid:02d} -> {dst_m.name}")
    print(f"全部 {count} 格切图与神经网络透明抠图完成。")


def cmd_build_sheet(args):
    p, proj = load_project(args.project_dir)
    out_dir = p / "04_Cutouts_And_Sheet"
    matte_dir = out_dir / "mattes"
    s600_dir = out_dir / "singles_600px"
    s240_dir = out_dir / "singles_240px"
    s600_dir.mkdir(parents=True, exist_ok=True)
    s240_dir.mkdir(parents=True, exist_ok=True)

    font_path, font_idx = resolve_project_font(proj)
    typo = proj.get("typography") or {}
    default_rgb = parse_hex_rgb(typo.get("color_hex", "#DA2A26"))

    grid = proj.get("grid") or {}
    cols = int(grid.get("cols", 5))
    rows = int(grid.get("rows", math.ceil(len(proj["stickers"]) / cols)))
    cell = int(grid.get("cell_px", 600))

    master_trans = Image.new("RGBA", (cols * cell, rows * cell), (0, 0, 0, 0))

    for idx_pos, s in enumerate(proj["stickers"]):
        sid = int(s["id"])
        mp = matte_dir / f"clean_{sid:02d}.png"
        if not mp.exists():
            sys.exit(f"缺少抠图文件：{mp}，请先运行 slice-and-matte。")

        sheep = Image.open(mp).convert("RGBA")
        a_arr = np.array(sheep.getchannel("A"))
        ys, xs = np.where(a_arr > 18)
        if len(xs) > 0:
            sheep = sheep.crop((max(0, int(xs.min()) - 4), max(0, int(ys.min()) - 4), min(sheep.width, int(xs.max()) + 5), min(sheep.height, int(ys.max()) + 5)))

        max_w, max_h = int(cell * 0.82), int(cell * 0.787)
        ratio = min(max_w / sheep.width, max_h / sheep.height)
        nw, nh = int(round(sheep.width * ratio)), int(round(sheep.height * ratio))
        sheep_r = sheep.resize((nw, nh), Image.Resampling.LANCZOS)

        cell_im = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        sx = (cell - nw) // 2
        sy = int(cell * 0.04) + (max_h - nh) // 2
        cell_im.alpha_composite(sheep_r, (sx, sy))

        cap_text = (s.get("caption") or "").strip()
        if cap_text:
            rgb = parse_hex_rgb(s.get("color_hex"), default=default_rgb)
            tilt = float(s.get("tilt", 0.0))
            cap = render_caption_rgba(cap_text, rgb, tilt, font_path, font_idx, target_w=int(cell * 0.87))
            cx = (cell - cap.width) // 2
            cy = max(int(cell * 0.78), min(cell - cap.height - 16, sy + nh - 14))
            cell_im.alpha_composite(cap, (cx, cy))

        fname = f"{sid:02d}_{s['word']}.png"
        cell_im.save(s600_dir / fname)
        cell_im.resize((240, 240), Image.Resampling.LANCZOS).save(s240_dir / fname)

        r, c = idx_pos // cols, idx_pos % cols
        if r < rows:
            master_trans.alpha_composite(cell_im, (c * cell, r * cell))

    name = proj.get("name", "表情包")
    out_trans = out_dir / f"{name}_{cols}x{rows}_透明底.png"
    out_white = out_dir / f"{name}_{cols}x{rows}_纯白底.png"
    master_trans.save(out_trans)

    white = Image.new("RGBA", master_trans.size, (255, 255, 255, 255))
    white.alpha_composite(master_trans)
    white.convert("RGB").save(out_white)

    # Dark checkerboard QA image
    qa_w = min(1500, master_trans.width)
    qa_h = int(round(master_trans.height * (qa_w / master_trans.width)))
    qa_bg = Image.new("RGBA", (qa_w, qa_h), (42, 48, 62, 255))
    qdraw = ImageDraw.Draw(qa_bg)
    for y in range(0, qa_h, 24):
        for x in range(0, qa_w, 24):
            if ((x // 24) + (y // 24)) % 2 == 0:
                qdraw.rectangle([x, y, x + 23, y + 23], fill=(58, 66, 84, 255))
    qa_bg.alpha_composite(master_trans.resize((qa_w, qa_h), Image.Resampling.LANCZOS))
    qa_bg.convert("RGB").save(out_dir / "qa_sheet_transparent.jpg", quality=92)
    print(f"整图输出完成：\n  透明底：{out_trans}\n  纯白底：{out_white}\n  单图数：{len(proj['stickers'])}")


def cmd_animate(args):
    p, proj = load_project(args.project_dir)
    anim_root = p / "05_Animated_Stickers"
    matte_dir = p / "04_Cutouts_And_Sheet" / "mattes"
    sprite_dir = anim_root / "sprite_sheets"
    video_dir = anim_root / "video_clips"
    out_g240 = anim_root / "gifs_240px"
    out_g480 = anim_root / "gifs_480px"
    out_apng = anim_root / "apng_480px"
    for d in [out_g240, out_g480]:
        d.mkdir(parents=True, exist_ok=True)
    if args.format in ("apng", "both"):
        out_apng.mkdir(parents=True, exist_ok=True)

    font_path, font_idx = resolve_project_font(proj)
    typo = proj.get("typography") or {}
    default_rgb = parse_hex_rgb(typo.get("color_hex", "#DA2A26"))
    acfg = proj.get("animation") or {}
    n_frames = int(acfg.get("frames", 18))
    fps = int(acfg.get("fps", 15))
    alpha_thresh = int(acfg.get("alpha_threshold", 118))
    max_bytes = int(acfg.get("wechat_max_kb", 500)) * 1024

    cell = 480
    y_grid, x_grid = np.mgrid[0:cell, 0:cell].astype(np.float32)
    qa_gifs = []
    engine_map = {}

    if args.mode == "fast":
        if not getattr(args, "allow_warp_draft", False):
            sys.exit(
                "拒绝静默启用单图拉扯（fast）模式！正式动态表情必须使用真逐帧精灵图（--mode sprite）或图生视频抽帧（--mode video）。\n"
                "仅当用户主动、明确要求单图弹性形变草稿预览时，才可显式传入：--mode fast --allow-warp-draft"
            )
        print("[草稿预览模式] 已显式启用 fast 单图 2.5D 弹性形变（非真逐帧动画，正式上架请改用 sprite / video）。")
    elif args.mode == "auto":
        missing_true_anim = []
        for s in proj["stickers"]:
            sid = int(s["id"])
            vf = next((video_dir / f"{sid:02d}{ext}" for ext in (".mp4", ".mov", ".webm") if (video_dir / f"{sid:02d}{ext}").exists()), None)
            sf = next((sprite_dir / f"{sid:02d}{ext}" for ext in (".png", ".jpg", ".webp") if (sprite_dir / f"{sid:02d}{ext}").exists()), None)
            if not vf and not sf:
                missing_true_anim.append(f"{sid:02d}({s['word']})")
        if missing_true_anim:
            sys.exit(
                "auto 模式严禁静默回退到单图拉扯（fast）！以下表情缺少真逐帧精灵图（05_Animated_Stickers/sprite_sheets/XX.png|jpg）"
                f"或图生视频素材（05_Animated_Stickers/video_clips/XX.mp4）：\n  {', '.join(missing_true_anim)}\n"
                "请先补齐真逐帧精灵图或视频素材再运行 animate；仅当用户明确要求单图弹性草稿预览时，才可显式传入 --mode fast --allow-warp-draft。"
            )

    for s in proj["stickers"]:
        sid = int(s["id"])
        word = s["word"]
        cap_text = (s.get("caption") or "").strip()
        rgb = parse_hex_rgb(s.get("color_hex"), default=default_rgb)
        tilt = float(s.get("tilt", 0.0))
        motion = s.get("motion", "gentle_bounce")

        cap_base = render_caption_rgba(cap_text, rgb, tilt, font_path, font_idx, target_w=420, base_font_3=60, base_font_4=54) if cap_text else None

        # Choose engine: auto only picks true animation engines (video > sprite), NEVER falls back to fast
        vid_file = next((video_dir / f"{sid:02d}{ext}" for ext in (".mp4", ".mov", ".webm") if (video_dir / f"{sid:02d}{ext}").exists()), None)
        spr_file = next((sprite_dir / f"{sid:02d}{ext}" for ext in (".png", ".jpg", ".webp") if (sprite_dir / f"{sid:02d}{ext}").exists()), None)

        mode = args.mode
        if mode == "auto":
            chosen = "video" if vid_file else "sprite"
        else:
            chosen = mode
        engine_map[f"{sid:02d}"] = chosen

        frames_480 = []
        if chosen == "video":
            if not vid_file:
                sys.exit(f"video 模式找不到 {video_dir}/{sid:02d}.mp4")
            raw_frs, bottom = extract_video_frames(vid_file, target_frames=n_frames, pingpong=bool(s.get("pingpong", False)), cell=cell)
            base_cy = max(374, min(cell - (cap_base.height if cap_base else 0) - 12, bottom - 10))
            for fr in raw_frs:
                if cap_base:
                    fr.alpha_composite(cap_base, ((cell - cap_base.width) // 2, base_cy))
                frames_480.append(fr)
            eff_fps = int(s.get("fps", 12))
        elif chosen == "sprite":
            if not spr_file:
                sys.exit(f"sprite 模式找不到 {sprite_dir}/{sid:02d}.png")
            raw_frs, bottom = extract_sprite_frames(spr_file, grid_n=s.get("sprite_grid"), keep_frames=s.get("keep_frames"), cell=cell)
            base_cy = max(374, min(cell - (cap_base.height if cap_base else 0) - 12, bottom - 10))
            for fr in raw_frs:
                if cap_base:
                    fr.alpha_composite(cap_base, ((cell - cap_base.width) // 2, base_cy))
                frames_480.append(fr)
            eff_fps = int(s.get("fps", 10 if len(raw_frs) <= 10 else 12))
        else:
            mp = matte_dir / f"clean_{sid:02d}.png"
            if not mp.exists():
                sys.exit(f"fast 模式找不到抠图：{mp}")
            sheep = Image.open(mp).convert("RGBA")
            a = np.array(sheep.getchannel("A"))
            ys, xs = np.where(a > 18)
            if len(xs) > 0:
                sheep = sheep.crop((max(0, int(xs.min()) - 4), max(0, int(ys.min()) - 4), min(sheep.width, int(xs.max()) + 5), min(sheep.height, int(ys.max()) + 5)))
            r = min(376 / sheep.width, 360 / sheep.height)
            nw, nh = int(round(sheep.width * r)), int(round(sheep.height * r))
            base = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
            sx, sy = (cell - nw) // 2, 26 + (360 - nh) // 2
            base.alpha_composite(sheep.resize((nw, nh), Image.Resampling.LANCZOS), (sx, sy))
            meta = {"sx": sx, "sy": sy, "w": nw, "h": nh, "cx": sx + nw * 0.5, "cy": sy + nh * 0.5, "bottom": sy + nh}
            base_cy = max(374, min(cell - (cap_base.height if cap_base else 0) - 12, int(meta["bottom"]) - 10))
            for fi in range(n_frames):
                t = fi / float(n_frames)
                mp_d, cap_sc, cap_dy, cap_rot = motion_params(motion, t, meta)
                fr = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
                fr.alpha_composite(apply_elastic_deform(base, meta, mp_d, x_grid, y_grid))
                fr.alpha_composite(draw_vfx_layer(motion, t, meta, cell, font_path, font_idx))
                if cap_base:
                    c_im = cap_base.rotate(cap_rot, resample=Image.Resampling.BICUBIC, expand=True) if abs(cap_rot) > 0.05 else cap_base
                    if abs(cap_sc - 1.0) > 0.003:
                        c_im = c_im.resize((max(1, int(round(c_im.width * cap_sc))), max(1, int(round(c_im.height * cap_sc)))), Image.Resampling.LANCZOS)
                    cy = max(355, min(cell - c_im.height - 8, int(round(base_cy - (c_im.height - cap_base.height) / 2.0 + cap_dy))))
                    fr.alpha_composite(c_im, ((cell - c_im.width) // 2, cy))
                frames_480.append(fr)
            eff_fps = fps

        frames_240 = [fr.resize((240, 240), Image.Resampling.LANCZOS) for fr in frames_480]

        if args.format in ("gif", "both"):
            g240 = out_g240 / f"{sid:02d}_{word}.gif"
            g480 = out_g480 / f"{sid:02d}_{word}.gif"
            save_wechat_gif_under_limit(frames_240, g240, fps=eff_fps, alpha_thresh=alpha_thresh, max_bytes=max_bytes)
            encode_transparent_gif_ffmpeg(frames_480, g480, fps=eff_fps, max_colors=255, alpha_thresh=alpha_thresh)
            qa_gifs.append((sid, word, g240))
            print(f"[{sid:02d}] {word:6s} ({chosen:6s}, {len(frames_480):2d}f) | 240px={g240.stat().st_size/1024:5.1f}KB | 480px={g480.stat().st_size/1024:6.1f}KB")

        if args.format in ("apng", "both"):
            ap = out_apng / f"{sid:02d}_{word}.png"
            save_apng(frames_480, ap, fps=eff_fps)

    manifest_path = anim_root / "animation_manifest.json"
    manifest_path.write_text(
        json.dumps({"mode": args.mode, "stickers": engine_map}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Decode actual 240px GIFs onto WeChat Dark (#191919) & Light (#FFFFFF) QA filmstrips
    if qa_gifs:
        sample = qa_gifs[: min(8, len(qa_gifs))]
        dark_s = Image.new("RGBA", (240 * 4, 240 * len(sample)), (25, 25, 25, 255))
        light_s = Image.new("RGBA", (240 * 4, 240 * len(sample)), (255, 255, 255, 255))
        for r, (_, _, gp) in enumerate(sample):
            im = Image.open(gp)
            nf = getattr(im, "n_frames", 1)
            for c, fi in enumerate([0, nf // 4, nf // 2, (3 * nf) // 4]):
                im.seek(fi)
                fr = im.convert("RGBA")
                dark_s.alpha_composite(fr, (c * 240, r * 240))
                light_s.alpha_composite(fr, (c * 240, r * 240))
        dark_s.convert("RGB").save(anim_root / "qa_gif_wechat_dark.jpg", quality=92)
        light_s.convert("RGB").save(anim_root / "qa_gif_wechat_light.jpg", quality=92)

        # Interactive HTML gallery
        cards = "".join(
            f'<div class="card"><div class="stage"><img src="gifs_240px/{gp.name}" alt="{w}"></div>'
            f'<div class="meta"><span>{sid:02d} {w}</span><span class="sz">{gp.stat().st_size//1024}KB</span></div></div>'
            for sid, w, gp in qa_gifs
        )
        (anim_root / "动图预览画廊.html").write_text(
            f"""<!doctype html><meta charset="utf-8"><title>{proj.get('name','Hunter Emo')} · 动图预览</title>
<style>body{{margin:0;padding:24px;font:14px -apple-system,"PingFang SC",sans-serif;background:#111;color:#eee}}
body.light{{background:#ededed;color:#222}}.bar{{max-width:1160px;margin:0 auto 18px;display:flex;justify-content:space-between;align-items:center}}
button{{padding:8px 14px;border-radius:999px;border:none;background:#da2a26;color:#fff;font-weight:600;cursor:pointer}}
.grid{{max-width:1160px;margin:0 auto;display:grid;grid-template-columns:repeat(5,1fr);gap:14px}}
.card{{background:#191919;border-radius:12px;padding:10px;text-align:center}}body.light .card{{background:#fff}}
.stage img{{width:100%;aspect-ratio:1/1;object-fit:contain;display:block}}.meta{{margin-top:6px;display:flex;justify-content:center;gap:6px;font-size:12px}}.sz{{opacity:.55}}</style>
<div class="bar"><h2>{proj.get('name','Hunter Emo')} · 微信透明 GIF 预览</h2><button onclick="document.body.classList.toggle('light')">切换微信浅色/深色背景</button></div>
<div class="grid">{cards}</div>""",
            encoding="utf-8",
        )
        print(f"动图质检图与交互画廊已输出至：{anim_root}")


def _fit_launch_png(src_path, size, dst_path, limit_bytes, keep_alpha, pad_ratio=0.03):
    im = Image.open(src_path).convert("RGBA")
    if keep_alpha:
        # If input is opaque white background, run Vision matting first!
        if im.getchannel("A").getextrema()[0] > 240:
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
                tmp = tf.name
            try:
                matte_image_white_bg(src_path, tmp, rescue_particles=False, border_trim=2)
                im = Image.open(tmp).convert("RGBA")
            finally:
                if os.path.exists(tmp):
                    os.unlink(tmp)
        bbox = im.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox()
        if bbox:
            im = im.crop(bbox)
        side = max(im.size)
        pad = int(round(side * pad_ratio))
        sq = Image.new("RGBA", (side + pad * 2, side + pad * 2), (0, 0, 0, 0))
        sq.paste(im, ((sq.width - im.width) // 2, (sq.height - im.height) // 2), im)
        out = sq.resize(size, Image.Resampling.LANCZOS)
        out.save(dst_path, optimize=True)
        if dst_path.stat().st_size > limit_bytes:
            out.quantize(colors=256).save(dst_path, optimize=True)
    else:
        out = ImageOps.fit(im.convert("RGB"), size, Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        out.save(dst_path, optimize=True)
        for cols in (256, 224, 192, 160):
            if dst_path.stat().st_size <= limit_bytes:
                break
            out.quantize(colors=cols, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(dst_path, optimize=True)


def cmd_build_launch_kit(args):
    p, proj = load_project(args.project_dir)
    pack_dir = p / "06_WeChat_Submit_Pack"
    raw_dir = pack_dir / "assets_raw"
    sub_dir = pack_dir / "submit"
    sub_gif = sub_dir / "表情图"
    backup_dir = pack_dir / "备用表情"
    for d in [raw_dir, sub_gif, backup_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # Clear old gifs in submit/表情图
    for old in sub_gif.glob("*.gif"):
        old.unlink()

    gif_src = p / "05_Animated_Stickers" / "gifs_240px"
    by_id = {int(s["id"]): s for s in proj["stickers"]}
    submit_ids = proj.get("submit_ids") or [int(s["id"]) for s in proj["stickers"][:24]]
    submit_set = set(submit_ids)

    submitted = []
    for idx, sid in enumerate(submit_ids, 1):
        s = by_id[sid]
        src = gif_src / f"{sid:02d}_{s['word']}.gif"
        if not src.exists():
            sys.exit(f"缺少动图：{src}，请先运行 animate。")
        dst = sub_gif / f"{idx:02d}.gif"
        shutil.copy2(src, dst)
        submitted.append((idx, s, dst))

    for sid, s in by_id.items():
        if sid not in submit_set:
            src = gif_src / f"{sid:02d}_{s['word']}.gif"
            if src.exists():
                shutil.copy2(src, backup_dir / src.name)

    asset_specs = [
        ("cover",         (240, 240), "封面图.png",       500 * 1024, True,  0.03),
        ("icon",          (50, 50),   "聊天面板图标.png", 100 * 1024, True,  0.02),
        ("banner",        (750, 400), "详情页横幅.png",   500 * 1024, False, 0.0),
        ("reward_guide",  (750, 560), "赞赏引导图.png",   500 * 1024, False, 0.0),
        ("reward_thanks", (750, 750), "赞赏致谢图.png",   500 * 1024, False, 0.0),
    ]
    for stem, size, fn, lim, alpha, pad in asset_specs:
        src = next((raw_dir / f"{stem}{ext}" for ext in (".png", ".jpg", ".jpeg", ".webp") if (raw_dir / f"{stem}{ext}").exists()), None)
        if not src:
            print(f"提示：尚未在 assets_raw/ 中找到 {stem}.(png|jpg)，已跳过 {fn}")
            continue
        dst = sub_dir / fn
        _fit_launch_png(src, size, dst, lim, alpha, pad)
        print(f"已生成 {fn:10s}: {size} {dst.stat().st_size/1024:5.1f}KB")

    # Listing markdown
    lines = [
        f"# {proj.get('name', '')} · 微信表情开放平台上架文案\n",
        f"- **表情名称**：`{proj.get('name', '')}`",
        f"- **表情介绍**：{proj.get('intro', '')}",
        f"- **版权信息**：`{proj.get('copyright', '')}`",
        f"- **赞赏引导语**：`{proj.get('reward_line', '')}`\n",
        "| 序号 | 文件 | 含义词 |",
        "| :---: | :--- | :--- |",
    ]
    for idx, s, _ in submitted:
        lines.append(f"| {idx:02d} | `submit/表情图/{idx:02d}.gif` | {s['word']} |")
    (pack_dir / "上架文案.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Contact preview PNG + HTML
    cols = min(6, max(1, len(submitted)))
    rows = math.ceil(len(submitted) / cols)
    sheet = Image.new("RGB", (cols * 240, rows * 240), "#f3f5f8")
    for i, (_, _, gp) in enumerate(submitted):
        im = Image.open(gp)
        im.seek(im.n_frames // 4)
        fr = im.convert("RGBA")
        sheet.paste(fr, ((i % cols) * 240, (i // cols) * 240), fr)
    sheet.save(pack_dir / "预览.png")

    cells = "".join(f'<figure><img src="submit/表情图/{i:02d}.gif"><figcaption>{i:02d} {s["word"]}</figcaption></figure>' for i, s, _ in submitted)
    (pack_dir / "预览.html").write_text(
        f"""<!doctype html><meta charset="utf-8"><title>{proj.get('name','')} · 微信上架预览</title>
<style>body{{font:14px -apple-system,"PingFang SC",sans-serif;margin:24px auto;max-width:1080px;padding:0 16px;background:#ededed;color:#222}}
body.dark{{background:#111;color:#eee}}button{{padding:8px 14px;border-radius:999px;border:none;background:#da2a26;color:#fff;font-weight:600;cursor:pointer}}
.assets{{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;margin:16px 0 24px}}.box{{background:#fff;padding:10px;border-radius:10px;text-align:center}}
.dark .box{{background:#191919}}main{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}}figure{{margin:0;text-align:center}}
figure img{{width:136px;height:136px;background:#fff;border-radius:10px}}.dark figure img{{background:#191919}}</style>
<div style="display:flex;justify-content:space-between;align-items:center"><h2>{proj.get('name','')} · 微信上架全套预览</h2><button onclick="document.body.classList.toggle('dark')">切换深色聊天底</button></div>
<div class="assets">
  <div class="box"><img src="submit/详情页横幅.png" width="375" height="200"><div>详情页横幅 750×400</div></div>
  <div class="box"><img src="submit/封面图.png" width="160" height="160"><div>封面图 240×240</div></div>
  <div class="box"><img src="submit/聊天面板图标.png" width="50" height="50"><div>图标 50×50</div></div>
  <div class="box"><img src="submit/赞赏引导图.png" width="210" height="157"><div>赞赏引导 750×560</div></div>
  <div class="box"><img src="submit/赞赏致谢图.png" width="157" height="157"><div>赞赏致谢 750×750</div></div>
</div><main>{cells}</main>""",
        encoding="utf-8",
    )

    # Launch assets visual QA board (light + WeChat dark #191919!)
    if all((sub_dir / fn).exists() for _, _, fn, _, _, _ in asset_specs):
        fp_cjk, fi_cjk = find_cjk_font(prefer_sticker=False)
        fl = ImageFont.truetype(fp_cjk, 20, index=fi_cjk)
        board = Image.new("RGB", (1160, 720), (246, 243, 239))
        bd = ImageDraw.Draw(board)
        board.paste(Image.open(sub_dir / "详情页横幅.png").resize((540, 288), Image.Resampling.LANCZOS), (30, 30))
        bd.text((30, 326), "详情页横幅 750×400（无文字）", fill=(55, 42, 36), font=fl)
        cov = Image.open(sub_dir / "封面图.png").convert("RGBA")
        ico = Image.open(sub_dir / "聊天面板图标.png").convert("RGBA")
        bd.rounded_rectangle([600, 30, 840, 270], radius=14, fill=(255, 255, 255), outline=(225, 218, 210), width=2)
        board.paste(cov, (600, 30), cov)
        bd.rounded_rectangle([865, 30, 1105, 270], radius=14, fill=(25, 25, 25))
        board.paste(cov, (865, 30), cov)
        bd.text((600, 280), "封面图 240×240（浅/深色无白边实测）", fill=(55, 42, 36), font=fl)
        bd.rounded_rectangle([600, 320, 670, 390], radius=10, fill=(255, 255, 255), outline=(225, 218, 210), width=2)
        board.paste(ico, (610, 330), ico)
        bd.rounded_rectangle([685, 320, 755, 390], radius=10, fill=(25, 25, 25))
        board.paste(ico, (695, 330), ico)
        bd.text((775, 344), "聊天图标 50×50 原大实测", fill=(55, 42, 36), font=fl)
        board.paste(Image.open(sub_dir / "赞赏引导图.png").resize((360, 269), Image.Resampling.LANCZOS), (30, 400))
        bd.text((30, 676), "赞赏引导图 750×560（无文字/二维码）", fill=(55, 42, 36), font=fl)
        board.paste(Image.open(sub_dir / "赞赏致谢图.png").resize((269, 269), Image.Resampling.LANCZOS), (425, 400))
        bd.text((425, 676), "赞赏致谢图 750×750（无文字）", fill=(55, 42, 36), font=fl)
        board.save(pack_dir / "qa_launch_assets_board.jpg", quality=94)

    zip_p = pack_dir / f"{proj.get('name', 'hunter_emo')}_微信投稿素材包.zip"
    with zipfile.ZipFile(zip_p, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(sub_dir):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                z.write(full, os.path.relpath(full, pack_dir))
        z.write(pack_dir / "上架文案.md", "上架文案.md")
    print(f"微信投稿包已整理完成：{pack_dir}\n打包归档：{zip_p}")


def _dhash(im):
    g = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    px = g.load()
    return sum(1 << (x + y * 8) for y in range(8) for x in range(8) if px[x, y] > px[x + 1, y])


def _flat_frame(im, idx):
    im.seek(idx)
    fr = im.convert("RGBA")
    bg = Image.new("RGBA", fr.size, "white")
    bg.alpha_composite(fr)
    return bg.convert("RGB")


def cmd_check(args):
    p, proj = load_project(args.project_dir)
    sub = p / "06_WeChat_Submit_Pack" / "submit"
    fails, warns = [], []
    F, W = fails.append, warns.append

    name = proj.get("name", "")
    intro = proj.get("intro", "")
    cr = proj.get("copyright", "")
    line = proj.get("reward_line", "")

    if not 1 <= len(name) <= 8 or re.search(r"[\s，。！？、,.!?]", name):
        F(f"表情名称须为 1–8 字且无标点空格：{name!r}")
    if len(intro) > 80:
        F(f"表情介绍超过 80 字（当前 {len(intro)} 字）")
    if len(cr) > 10:
        F(f"版权信息超过 10 字：{cr!r}")
    if line and not 5 <= len(line) <= 15:
        F(f"赞赏引导语须为 5–15 字：{line!r}")
    for field, txt in (("名称", name), ("介绍", intro), ("引导语", line)):
        for b in BANNED_WORDS:
            if b in txt.lower():
                F(f"{field}包含违禁词「{b}」")

    by_id = {int(s["id"]): s for s in proj["stickers"]}
    submit_ids = proj.get("submit_ids") or [int(s["id"]) for s in proj["stickers"][:24]]
    if not 8 <= len(submit_ids) <= 24:
        F(f"微信动态专辑须为 8–24 张，当前 {len(submit_ids)} 张")

    words = [by_id[sid]["word"] for sid in submit_ids]
    for w in words:
        if len(w) > 4 or re.search(r"[^\w]", w):
            F(f"含义词须 ≤4 字且不含符号：{w!r}")
    for dup in {w for w in words if words.count(w) > 1}:
        F(f"含义词重复：{dup}")

    manifest_engines = {}
    manifest_path = p / "05_Animated_Stickers" / "animation_manifest.json"
    if manifest_path.exists():
        try:
            manifest_engines = (json.loads(manifest_path.read_text(encoding="utf-8")).get("stickers") or {})
        except Exception:
            manifest_engines = {}

    hashes = []
    for i, sid in enumerate(submit_ids, 1):
        word = by_id[sid]["word"]
        gp = sub / "表情图" / f"{i:02d}.gif"
        tag = f"{i:02d} {word}"
        if manifest_engines.get(f"{sid:02d}") == "fast" and not getattr(args, "allow_warp_draft", False):
            F(f"{tag} 使用了 fast 单图拉扯草稿而非真逐帧/视频动画（正式上架请改用 sprite/video；如用户明确同意草稿校验请传 --allow-warp-draft）")
        if not gp.exists():
            F(f"{tag} 缺失 GIF：{gp}")
            continue
        im = Image.open(gp)
        if im.size != (240, 240):
            F(f"{tag} 尺寸为 {im.size}，必须为 (240, 240)")
        kb = gp.stat().st_size / 1024.0
        if kb > 500:
            F(f"{tag} 体积 {kb:.1f}KB 超过 500KB 上限")
        nf = getattr(im, "n_frames", 1)
        if nf < 2:
            F(f"{tag} 仅 1 帧，不是动态 GIF")
            continue
        if im.info.get("loop") != 0:
            F(f"{tag} 未设置无限循环 (loop=0)")

        # Multi-quartile motion check (avoids false positive on symmetric 2-beat loops!)
        f0 = _flat_frame(im, 0)
        q_diffs = [
            ImageStat.Stat(ImageChops.difference(f0, _flat_frame(im, q)).convert("L")).mean[0]
            for q in {max(1, nf // 4), max(1, nf // 2), max(1, (3 * nf) // 4)}
        ]
        if max(q_diffs) < 1.0:
            W(f"{tag} 动画变化幅度偏小（最大四分位帧差 {max(q_diffs):.1f}）")
        seam_diff = ImageStat.Stat(ImageChops.difference(f0, _flat_frame(im, nf - 1)).convert("L")).mean[0]
        if seam_diff > 20.0:
            W(f"{tag} 首尾帧衔接跳变较大（帧差 {seam_diff:.1f}）")
        hashes.append((tag, _dhash(_flat_frame(im, nf // 4))))

    for a in range(len(hashes)):
        for b in range(a + 1, len(hashes)):
            if bin(hashes[a][1] ^ hashes[b][1]).count("1") < 5:
                W(f"{hashes[a][0]} 与 {hashes[b][0]} 画面较相似，建议确认动作差异")

    def chk_asset(fn, size, max_kb, need_alpha):
        fp = sub / fn
        if not fp.exists():
            F(f"缺少上架素材：{fn}")
            return
        im = Image.open(fp)
        if im.size != size:
            F(f"{fn} 尺寸 {im.size}，要求 {size}")
        if fp.stat().st_size > max_kb * 1024:
            F(f"{fn} 体积 {fp.stat().st_size/1024:.1f}KB 超过 {max_kb}KB")
        rgba = im.convert("RGBA")
        lo_a = rgba.getchannel("A").getextrema()[0]
        if need_alpha and lo_a > 8:
            F(f"{fn} 必须为透明底 PNG")
        if not need_alpha:
            if lo_a < 250:
                F(f"{fn} 不能带透明背景")
            if min(ImageStat.Stat(rgba.convert("RGB")).mean) > 235:
                W(f"{fn} 背景偏白，微信审核建议高饱和彩色底")

    chk_asset("封面图.png", (240, 240), 500, True)
    chk_asset("聊天面板图标.png", (50, 50), 100, True)
    chk_asset("详情页横幅.png", (750, 400), 500, False)
    if line or (sub / "赞赏引导图.png").exists():
        chk_asset("赞赏引导图.png", (750, 560), 500, False)
        chk_asset("赞赏致谢图.png", (750, 750), 500, False)

    for x in warns:
        print("WARN:", x)
    for x in fails:
        print("FAIL:", x)
    print(f"Hunter Emo 校验结果：{len(fails)} 个 FAIL（必须修复），{len(warns)} 个 WARN（人工复核）。")
    print("人工复核提醒：配字无错别字、角色无变形、横幅/赞赏图零文字零二维码、版权归属清晰。")
    sys.exit(min(len(fails), 100))


def main():
    ap = argparse.ArgumentParser(description="Hunter Emo — 表情包全流程自动化工具")
    sp = ap.add_subparsers(dest="cmd", required=True)

    p_init = sp.add_parser("init", help="初始化标准表情包工程目录与 project.json")
    p_init.add_argument("project_dir")
    p_init.add_argument("--name", default="原创表情包")
    p_init.add_argument("--count", type=int, default=24)
    p_init.add_argument("--intro", default="")
    p_init.add_argument("--copyright", default="原创设计")
    p_init.add_argument("--reward-line", default="请小可爱吃颗糖葫芦吧")
    p_init.add_argument("--color", default="#DA2A26")
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(fn=cmd_init)

    p_board = sp.add_parser("board", help="生成多概念同屏对比板")
    p_board.add_argument("--images", required=True, help="逗号分隔的图片路径")
    p_board.add_argument("--labels", default="", help="逗号分隔的方案标题")
    p_board.add_argument("--title", default="IP 概念方案同屏视觉对比")
    p_board.add_argument("--out", required=True)
    p_board.set_defaults(fn=cmd_board)

    p_sm = sp.add_parser("slice-and-matte", help="批量切分 2x2/1x1 原图并执行神经网络透明抠图")
    p_sm.add_argument("project_dir")
    p_sm.set_defaults(fn=cmd_slice_and_matte)

    p_sh = sp.add_parser("build-sheet", help="合成统一花字整图（纯白底+透明底 PNG）与独立单图")
    p_sh.add_argument("project_dir")
    p_sh.set_defaults(fn=cmd_build_sheet)

    p_an = sp.add_parser("animate", help="单图转真逐帧动图（auto 仅匹配 video/sprite 不回退 fast；fast 需显式加 --allow-warp-draft）")
    p_an.add_argument("project_dir")
    p_an.add_argument("--mode", choices=["auto", "sprite", "video", "fast"], default="auto")
    p_an.add_argument("--format", choices=["gif", "apng", "both"], default="gif")
    p_an.add_argument("--allow-warp-draft", action="store_true", help="显式确认仅生成单图 2.5D 弹性形变草稿预览（配合 --mode fast 使用）")
    p_an.set_defaults(fn=cmd_animate)

    p_lk = sp.add_parser("build-launch-kit", help="精抠裁切 5 项微信上架配套素材并打包 submit/ 与 ZIP")
    p_lk.add_argument("project_dir")
    p_lk.set_defaults(fn=cmd_build_launch_kit)

    p_ck = sp.add_parser("check", help="按微信表情开放平台规格执行全项校验（默认拦截 fast 单图拉扯草稿）")
    p_ck.add_argument("project_dir")
    p_ck.add_argument("--allow-warp-draft", action="store_true", help="显式放行 fast 单图弹性草稿（仅草稿校验使用）")
    p_ck.set_defaults(fn=cmd_check)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
