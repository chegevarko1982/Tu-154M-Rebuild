"""Generate Tu-154M APU 10-annunciator LIT atlas (v098) faithfully matched to RA-85663 & oblique Tu-154M photos.

Pure Python (NumPy + SciPy + Pillow + PyMuPDF). Zero Blender dependency.
References:
  - references/apu/ra85663-apu-lit.jpg (RA-85663 lamp-test: 5 red backlit + 4 luminous green-on-emerald + dark RPM)
  - references/apu/tu154m-oblique-apu-lit.jpg (oblique Tu-154M: bright glowing green annunciators & START/STOP wells)
  - references/apu/ra85574-fe-panel.jpg (lit amber ЗАПУСТИ ВСУ)

Atlas layout (outputs/APU_lamps_v098_LIT.png, 1024x1024, 5 rows x 2 cols matching cockpit arrangement):
  - Cell size: 512 x 204 px (rows y0 = 2 + r*204, r=0..4; cols x0 = c*512, c=0..1)
  - Active lens rect inside each cell: 400 x 188 px (exact 2.128:1 aspect matching 21.53 x 10.09 mm ТС-5М lens)
    with >=8 px vertical & 56 px horizontal edge-extended guard bands (zero mipmap bleed!).

Outputs:
  - outputs/APU_lamps_v098_LIT.png (1024x1024 sRGB)
  - outputs/APU_lamps_v098.json    (exact node_id -> UV mapping for 2172..2181)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pymupdf as fitz
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

ATLAS_W = 1024
ATLAS_H = 1024
CELL_W = 512
CELL_H = 204
LENS_W = 400
LENS_H = 188
PAD_X = (CELL_W - LENS_W) // 2  # 56 px
PAD_Y = (CELL_H - LENS_H) // 2  # 8 px
TOP_OFF = 2

# Exact GOST stroke alphabet matching letter84.py & apu97_panel_pbr.py (plus digits & punctuation)
GLYPHS = {
    "А": "M0 10L3 0H4L7 10M1 7H6",
    "Б": "M6.5 0H0V10H4C8 10 8 4.7 4 4.7H0",
    "В": "M0 0H3.7C7.2 0 7.2 4.8 3.7 4.8H0M3.7 4.8C7.6 4.8 7.6 10 3.7 10H0V0",
    "Г": "M0 10V0H6",
    "Д": "M0 10L1.7 7.5L2.5 0H6.5V10M-.4 11.4V10H7.8V11.4",
    "Е": "M6 0H0V10H6M0 4.8H5",
    "Ж": "M0 0L3 4.8L0 10M9 0L6 4.8L9 10M4.5 0V10M3 4.8H6",
    "З": "M.3 1Q1.5 0 3 0C7.4 0 7.3 4.7 3.4 4.7H2.1M3.4 4.7C7.7 4.7 7.6 10 3 10Q1 10 0 8.8",
    "И": "M0 0V10L6.6 0V10",
    "К": "M0 0V10M6.4 0L2.6 4.7L6.5 10M0 4.7H2.6",
    "Л": "M0 10Q1.2 10 1.5 7.6L2.2 0H6.7V10",
    "М": "M0 10V0L4 7L8 0V10",
    "Н": "M0 0V10M6.5 0V10M0 4.8H6.5",
    "О": "M0 3.3C0 -1.2 6.7 -1.2 6.7 3.3V6.7C6.7 11.2 0 11.2 0 6.7Z",
    "П": "M0 10V0H6.5V10",
    "Р": "M0 10V0H3.5C7.4 0 7.4 5.7 3.5 5.7H0",
    "С": "M6.3 1.6C5 -1 0 -.5 0 3.2V6.8C0 10.5 5 11 6.3 8.3",
    "Т": "M0 0H7M3.5 0V10",
    "У": "M0 0L3.5 6.4M6.8 0L2.7 8.5Q2.1 10 0.6 10",
    "Х": "M0 0L6.5 10M6.5 0L0 10",
    "Ь": "M0 0V10H3.1C7.2 10 7.2 4.6 3.1 4.6H0",
    "Ы": "M0 0V10H3.1C7 10 7 4.6 3.1 4.6H0M8.6 0V10",
    "6": "M5.8 .6C2.5 -1 0 1.5 0 6.4C0 11.4 6.4 10.8 6.4 6.8C6.4 3.5 2 2.8 0 6",
    "-": "M0 5H5.0",
    ".": "M0 9.6V10",
    " ": "",
}
WIDTHS = {
    "М": 8.0, "Л": 6.7, "Т": 7.0, "А": 7.0, "Е": 6.0, "Ж": 9.0,
    "Ы": 8.6, "Д": 7.4, "-": 5.0, ".": 1.1, " ": 4.2,
}

# 10 APU annunciators in exact cockpit 5x2 layout (verified against RA-85663 lit photo + RC-39 node IDs)
ANNUNCIATORS = [
    # (node_id, row, col, role, color_kind, line1, line2, mat_name_rc39)
    (2180, 0, 0, "ann_low_oil",       "red",   "УРОВЕНЬ",   "МАСЛА",     "cockpit_eng_lamps_M_RUS_llghts_apu_low_oil_new_lit"),
    (2181, 0, 1, "ann_doors_open",    "green", "СТВОРКА",   "ОТКРЫТА",   "cockpit_eng_lamps_M_RUS_lls_apu_doors_open_new_lit"),
    (2178, 1, 0, "ann_low_oil_press", "red",   "Р",         "МАСЛА",     "cockpit_eng_lamps_M_RUS_llpu_low_oil_press_new_lit"),
    (2179, 1, 1, "ann_fuel_press",    "green", "Р",         "ТОПЛИВА",   "cockpit_eng_lamps_M_RUS_lls_apu_fuel_press_new_lit"),
    (2176, 2, 0, "ann_high_temp",     "red",   "ПРЕДЕЛЬН.", "ТЕМПЕРАТ.", "cockpit_eng_lamps_M_RUS_llts_apu_high_temp_new_lit"),
    (2177, 2, 1, "ann_start_ready",   "green", "ГОТОВ К",   "ЗАПУСКУ",   "cockpit_eng_lamps_M_RUS_ll_apu_start_ready_new_lit"),
    (2175, 3, 0, "ann_high_rpm",      "red",   "ПРЕДЕЛЬН.", "ОБОРОТЫ",   "cockpit_eng_lamps_M_RUS_llhts_apu_high_rpm_new_lit"),
    (2174, 3, 1, "ann_work_mode",     "green", "ВЫХОД НА",  "РЕЖИМ",     "cockpit_eng_lamps_M_RUS_llts_apu_work_mode_new_lit"),
    (2172, 4, 0, "ann_pta6_fail",     "red",   "ПТА-6М",    "НЕИСПРАВ.", "cockpit_eng_lamps_M_RUS_llts_apu_pta6_fail_new_lit"),
    (2173, 4, 1, "ann_start_apu",     "amber", "ЗАПУСТИ",   "ВСУ",       "cockpit_eng_lamps_M_RUS_llts_apu_start_apu_new_lit"),
]


def render_text_mask(line1: str, line2: str, w: int = LENS_W, h: int = LENS_H, sw_scale: float = 1.0) -> np.ndarray:
    """Render 2-line centered bold GOST stencil text cleanly into [0..1] float32 mask."""
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" fill="#000"/>',
        '<g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">',
    ]
    max_w = w * 0.84
    base_h = 56.0
    ys = [h * 0.30, h * 0.72]

    for txt, cy in zip((line1, line2), ys):
        ws = [WIDTHS.get(c, 6.5) for c in txt]
        track = 2.6 if len(txt) >= 8 else 3.2
        sy = base_h / 10.0
        sx = sy * 0.86
        nat = (sum(ws) + track * max(0, len(txt) - 1)) * sx
        if nat > max_w:
            factor = max_w / nat
            sx *= factor
            # Slightly compress height only if very wide (e.g. 9 chars ПРЕДЕЛЬН.)
            sy *= max(0.86, factor ** 0.45)
        span = (sum(ws) + track * max(0, len(txt) - 1)) * sx
        cur = -span / 2.0
        sw_glyph = 2.25 * sw_scale
        for c, cw in zip(txt, ws):
            dx = w / 2.0 + cur + cw * sx / 2.0
            if c != " ":
                svg.append(
                    f'  <path transform="translate({dx:.2f} {cy:.2f}) scale({sx:.4f} {sy:.4f}) '
                    f'translate({-cw / 2:.2f} -5)" stroke-width="{sw_glyph:.3f}" d="{GLYPHS[c]}"/>'
                )
            cur += sx * (cw + track)

    svg.append("</g></svg>")
    src = "\n".join(svg)
    doc = fitz.open(stream=src.encode("utf-8"), filetype="svg")
    pg = doc[0]
    pix = pg.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    im = im.resize((w, h), Image.Resampling.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def render_tile(node_id: int, kind: str, line1: str, line2: str) -> np.ndarray:
    """Render one physically plausible backlit ТС-5М annunciator window (LENS_H x LENS_W x 3 uint8)."""
    rng = np.random.default_rng(98000 + node_id)
    yy, xx = np.mgrid[:LENS_H, :LENS_W].astype(np.float32)
    nx = (xx - (LENS_W - 1) / 2.0) / (LENS_W / 2.0)  # [-1..1]
    ny = (yy - (LENS_H - 1) / 2.0) / (LENS_H / 2.0)  # [-1..1]

    # Dual miniature incandescent bulb core inside ТС-5М housing + subtle per-lamp asymmetry
    b_shift = rng.uniform(-0.06, 0.06)
    bulb1 = np.exp(-(((nx + 0.36 + b_shift) / 0.72) ** 2 + ((ny + rng.uniform(-0.05, 0.05)) / 0.85) ** 2))
    bulb2 = np.exp(-(((nx - 0.36 + b_shift) / 0.72) ** 2 + ((ny + rng.uniform(-0.05, 0.05)) / 0.85) ** 2))
    core = np.clip(0.55 + 0.52 * np.maximum(bulb1, bulb2) + 0.14 * (bulb1 * bulb2), 0.0, 1.15)

    # Frame/bezel edge vignette & subtle darkened rounded corners (authentic recessed ТС-5М diffuser)
    edge_x = np.clip((1.0 - np.abs(nx)) / 0.14, 0.0, 1.0)
    edge_y = np.clip((1.0 - np.abs(ny)) / 0.18, 0.0, 1.0)
    corner = np.clip(1.26 - np.hypot(np.maximum(0.0, np.abs(nx) - 0.55), np.maximum(0.0, np.abs(ny) - 0.38)), 0.42, 1.0)
    vignette = (0.48 + 0.52 * (edge_x ** 0.55) * (edge_y ** 0.55)) * corner

    # Subtle translucent frosted acrylic micro-grain
    grain = rng.standard_normal((LENS_H, LENS_W), dtype=np.float32) * 0.015
    cloud = np.asarray(
        Image.fromarray(rng.standard_normal((24, 48), dtype=np.float32), mode="F").resize(
            (LENS_W, LENS_H), Image.Resampling.BICUBIC
        ),
        dtype=np.float32,
    ) * 0.022
    field = np.clip(core * vignette + grain + cloud, 0.15, 1.12)

    if kind == "red":
        # Backlit translucent red-orange diffuser + crisp dark stencil text (RA-85663 left column)
        text = render_text_mask(line1, line2, sw_scale=1.08)
        # Tiny optical light scatter around dark stencil edges so letters sit INSIDE the glowing lens
        text_soft = np.clip(ndi.gaussian_filter(text, 0.65) * 1.15 - 0.06, 0.0, 1.0)
        # Warm incandescent red-orange gradient: hot core leans orange-red, edges deep ruby-crimson
        r = np.clip(255.0 * (0.62 + 0.42 * field), 0, 255)
        g = np.clip(255.0 * (0.04 + 0.25 * (field ** 1.75)), 0, 255)
        b = np.clip(255.0 * (0.01 + 0.045 * (field ** 2.2)), 0, 255)
        bg = np.stack([r, g, b], axis=-1)
        ink = np.array([34.0, 5.0, 2.0], dtype=np.float32) * (0.75 + 0.35 * field[:, :, None])
        img = bg * (1.0 - text_soft[:, :, None]) + ink * text_soft[:, :, None]

    elif kind == "amber":
        # Backlit translucent warm amber-yellow diffuser + crisp dark stencil text (RA-85574 ЗАПУСТИ ВСУ)
        text = render_text_mask(line1, line2, sw_scale=1.08)
        text_soft = np.clip(ndi.gaussian_filter(text, 0.65) * 1.15 - 0.06, 0.0, 1.0)
        r = np.clip(255.0 * (0.68 + 0.36 * field), 0, 255)
        g = np.clip(255.0 * (0.34 + 0.56 * (field ** 1.25)), 0, 255)
        b = np.clip(255.0 * (0.02 + 0.20 * (field ** 2.1)), 0, 255)
        bg = np.stack([r, g, b], axis=-1)
        ink = np.array([38.0, 18.0, 3.0], dtype=np.float32) * (0.75 + 0.35 * field[:, :, None])
        img = bg * (1.0 - text_soft[:, :, None]) + ink * text_soft[:, :, None]

    else:  # green
        # Matched to RA-85663 (ra85663-apu-lit.jpg) & oblique Tu-154M (tu154m-oblique-apu-lit.jpg):
        # Luminous bright yellow-green stencil lettering + translucent dark-emerald backlit diffuser (NOT dead #000!)
        text = render_text_mask(line1, line2, sw_scale=1.02)
        bloom_tight = ndi.gaussian_filter(text, 2.2)
        bloom_wide = ndi.gaussian_filter(text, 9.0)
        # Subtle backlit translucent emerald base across whole lens + warm incandescent halo around glowing letters
        bg_r = np.clip(255.0 * (0.02 + 0.05 * field + 0.14 * bloom_wide), 0, 255)
        bg_g = np.clip(255.0 * (0.11 + 0.24 * field + 0.34 * bloom_wide), 0, 255)
        bg_b = np.clip(255.0 * (0.02 + 0.05 * field + 0.07 * bloom_wide), 0, 255)
        bg = np.stack([bg_r, bg_g, bg_b], axis=-1)

        # Glowing yellow-green letters (matching exact lime-emerald hue of RA-85663 APU green tiles)
        glow = np.clip(text * 1.05 + 0.45 * bloom_tight, 0.0, 1.0)
        lit_r = np.clip(255.0 * (0.64 + 0.24 * field), 0, 255)
        lit_g = np.clip(255.0 * (0.94 + 0.08 * field), 0, 255)
        lit_b = np.clip(255.0 * (0.28 + 0.22 * (field ** 1.4)), 0, 255)
        fg = np.stack([lit_r, lit_g, lit_b], axis=-1)
        img = bg * (1.0 - glow[:, :, None]) + fg * glow[:, :, None]

    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


def main() -> None:
    atlas = np.zeros((ATLAS_H, ATLAS_W, 3), dtype=np.uint8)
    mapping = {
        "version": "v098",
        "texture": "outputs/APU_lamps_v098_LIT.png",
        "resolution": [ATLAS_W, ATLAS_H],
        "uv_layer_name": "APU98_Lit",
        "references": [
            "references/apu/ra85663-apu-lit.jpg",
            "references/apu/tu154m-oblique-apu-lit.jpg",
            "references/apu/ra85574-fe-panel.jpg",
        ],
        "notes": (
            "5 rows x 2 cols matching physical APU ТС-5М stack. Red (5 left) & Amber (2173) are full backlit "
            "diffusers with dark GOST stencil text (fixing RC-39 black-bg 2180); Green (4 right) are luminous "
            "yellow-green GOST text on translucent glowing emerald-green diffuser matching RA-85663 photo. "
            "2181 uses photo-confirmed RA-85663 legend 'СТВОРКА / ОТКРЫТА'."
        ),
        "tiles": {},
    }

    for node_id, row, col, role, kind, l1, l2, mat_name in ANNUNCIATORS:
        tile = render_tile(node_id, kind, l1, l2)
        cx0 = col * CELL_W
        cy0 = TOP_OFF + row * CELL_H
        ax0 = cx0 + PAD_X
        ay0 = cy0 + PAD_Y
        ax1 = ax0 + LENS_W
        ay1 = ay0 + LENS_H

        # Place active tile + edge-extend full cell guard bands to prevent any mip bleed
        atlas[ay0:ay1, ax0:ax1] = tile
        atlas[cy0:ay0, ax0:ax1] = tile[0:1, :]
        atlas[ay1 : cy0 + CELL_H, ax0:ax1] = tile[-1:, :]
        atlas[cy0 : cy0 + CELL_H, cx0:ax0] = atlas[cy0 : cy0 + CELL_H, ax0 : ax0 + 1]
        atlas[cy0 : cy0 + CELL_H, ax1 : cx0 + CELL_W] = atlas[cy0 : cy0 + CELL_H, ax1 - 1 : ax1]

        mapping["tiles"][str(node_id)] = {
            "node_id": node_id,
            "role": role,
            "row": row,
            "col": col,
            "color_kind": kind,
            "text": [l1, l2],
            "rc39_material_name": mat_name,
            "pixel_box_top_left": [ax0, ay0, ax1, ay1],
            "uv_box_blender": {
                "u_min": round(ax0 / ATLAS_W, 6),
                "u_max": round(ax1 / ATLAS_W, 6),
                "v_min": round(1.0 - ay1 / ATLAS_H, 6),
                "v_max": round(1.0 - ay0 / ATLAS_H, 6),
            },
        }

    out_png = OUT / "APU_lamps_v098_LIT.png"
    out_json = OUT / "APU_lamps_v098.json"
    Image.fromarray(atlas).save(out_png, compress_level=2)
    out_json.write_text(json.dumps(mapping, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out_png} ({ATLAS_W}x{ATLAS_H}) and {out_json} (10 tiles)")


if __name__ == "__main__":
    main()
