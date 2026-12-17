"""Generate Tu-154M APU 10-annunciator LIT atlas (v099) matching real Soviet ТС-5М optical macro photo.

Pure Python (NumPy + SciPy + Pillow + PyMuPDF). Zero Blender dependency.
Reference: references/apu/ts5m-apu-lit-macro.jpg (luminous colored GOST letters on deep dark smoky
tinted translucent glass with subtle inner stepped glass bevel reflection — ALL 10 windows!).
Preserves exact Tu-154M RC-39 / RA-85663 node layout, colors, and bindings (2172..2181),
and IDENTICAL 1024x1024 UV tile coordinates to outputs/APU_lamps_v098.json (APU98_Lit UV works 1:1).

Outputs:
  - outputs/APU_lamps_v099_LIT.png (1024x1024 sRGB)
  - outputs/APU_lamps_v099.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pymupdf as fitz
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# IDENTICAL grid to v098 so APU98_Lit UV coordinates match 1:1!
ATLAS_W = 1024
ATLAS_H = 1024
CELL_W = 512
CELL_H = 204
LENS_W = 400
LENS_H = 188
PAD_X = (CELL_W - LENS_W) // 2  # 56 px
PAD_Y = (CELL_H - LENS_H) // 2  # 8 px
TOP_OFF = 2

# Crisp Soviet GOST sans-serif stroke alphabet (matching macro photo proportions)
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
    "-": "M0 5H4.8",
    ".": "M0 9.6V10",
    " ": "",
}
WIDTHS = {
    "М": 8.0, "Л": 6.7, "Т": 7.0, "А": 7.0, "Е": 6.0, "Ж": 9.0,
    "Ы": 8.6, "Д": 7.4, "-": 4.8, ".": 1.1, " ": 4.0,
}

# Exact Tu-154M RC-39 / RA-85663 10-annunciator positions & colors (macro-confirmed line layout!)
ANNUNCIATORS = [
    # (node_id, row, col, role, color_kind, lines_list, mat_name_rc39)
    (2180, 0, 0, "ann_low_oil",       "red",   ["УРОВЕНЬ", "МАСЛА"],     "cockpit_eng_lamps_M_RUS_llghts_apu_low_oil_new_lit"),
    (2181, 0, 1, "ann_doors_open",    "green", ["СТВОРКИ", "ОТКРЫТЫ"],   "cockpit_eng_lamps_M_RUS_lls_apu_doors_open_new_lit"),
    (2178, 1, 0, "ann_low_oil_press", "red",   ["Р МАСЛА"],              "cockpit_eng_lamps_M_RUS_llpu_low_oil_press_new_lit"),
    (2179, 1, 1, "ann_fuel_press",    "green", ["Р ТОПЛИВА"],            "cockpit_eng_lamps_M_RUS_lls_apu_fuel_press_new_lit"),
    (2176, 2, 0, "ann_high_temp",     "red",   ["ПРЕДЕЛЬН.", "ТЕМПЕРАТ."], "cockpit_eng_lamps_M_RUS_llts_apu_high_temp_new_lit"),
    (2177, 2, 1, "ann_start_ready",   "green", ["ГОТОВ К", "ЗАПУСКУ"],   "cockpit_eng_lamps_M_RUS_ll_apu_start_ready_new_lit"),
    (2175, 3, 0, "ann_high_rpm",      "red",   ["ПРЕДЕЛЬН.", "ОБОРОТЫ"], "cockpit_eng_lamps_M_RUS_llhts_apu_high_rpm_new_lit"),
    (2174, 3, 1, "ann_work_mode",     "green", ["ВЫХОД НА", "РЕЖИМ"],    "cockpit_eng_lamps_M_RUS_llts_apu_work_mode_new_lit"),
    (2172, 4, 0, "ann_pta6_fail",     "red",   ["ПТА-6М", "НЕИСПРАВ."],  "cockpit_eng_lamps_M_RUS_llts_apu_pta6_fail_new_lit"),
    (2173, 4, 1, "ann_start_apu",     "amber", ["ЗАПУСТИ", "ВСУ"],       "cockpit_eng_lamps_M_RUS_llts_apu_start_apu_new_lit"),
]


def render_text_mask(lines: list[str], w: int = LENS_W, h: int = LENS_H) -> np.ndarray:
    """Render 1- or 2-line crisp condensed Soviet GOST stencil text inside stepped glass margins."""
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" fill="#000"/>',
        '<g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">',
    ]
    # Generous breathing margin matching ts5m-apu-lit-macro.jpg (~12% each side)
    max_w = w * 0.76
    if len(lines) == 1:
        base_h = 52.0
        ys = [h * 0.51]
    else:
        base_h = 46.5
        ys = [h * 0.335, h * 0.685]

    for txt, cy in zip(lines, ys):
        ws = [WIDTHS.get(c, 6.5) for c in txt]
        track = 2.4 if len(txt) >= 8 else 2.8
        sy = base_h / 10.0
        sx = sy * 0.80  # authentic condensed Soviet ТС-5М typeface
        nat = (sum(ws) + track * max(0, len(txt) - 1)) * sx
        if nat > max_w:
            factor = max_w / nat
            sx *= factor
            sy *= max(0.88, factor ** 0.35)
        span = (sum(ws) + track * max(0, len(txt) - 1)) * sx
        cur = -span / 2.0
        sw_glyph = 1.92
        for c, cw in zip(txt, ws):
            dx = w / 2.0 + cur + cw * sx / 2.0
            if c != " ":
                svg.append(
                    f'  <path transform="translate({dx:.2f} {cy:.2f}) scale({sx:.4f} {sy:.4f}) '
                    f'translate({-cw / 2:.2f} -5)" stroke-width="{sw_glyph:.3f}" d="{GLYPHS[c]}"/>'
                )
            cur += sx * (cw + track)

    svg.append("</g></svg>")
    doc = fitz.open(stream="\n".join(svg).encode("utf-8"), filetype="svg")
    pg = doc[0]
    pix = pg.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    im = im.resize((w, h), Image.Resampling.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def render_tile(node_id: int, kind: str, lines: list[str]) -> np.ndarray:
    """Render one authentic dark-smoky-glass backlit ТС-5М window matching ts5m-apu-lit-macro.jpg."""
    rng = np.random.default_rng(99000 + node_id)
    yy, xx = np.mgrid[:LENS_H, :LENS_W].astype(np.float32)
    nx = (xx - (LENS_W - 1) / 2.0) / (LENS_W / 2.0)  # [-1..1]
    ny = (yy - (LENS_H - 1) / 2.0) / (LENS_H / 2.0)  # [-1..1]

    # Subtle internal incandescent bulb hot-spot variation (gives real photographic depth across letters)
    bx1 = -0.30 + rng.uniform(-0.08, 0.08)
    bx2 = +0.30 + rng.uniform(-0.08, 0.08)
    by = rng.uniform(-0.08, 0.10)
    bulb = np.clip(
        0.72
        + 0.34 * np.exp(-(((nx - bx1) / 0.65) ** 2 + ((ny - by) / 0.80) ** 2))
        + 0.34 * np.exp(-(((nx - bx2) / 0.65) ** 2 + ((ny - by) / 0.80) ** 2)),
        0.65,
        1.12,
    )

    # Subtle translucent glass grain
    grain = rng.standard_normal((LENS_H, LENS_W), dtype=np.float32) * 0.012
    cloud = np.asarray(
        Image.fromarray(rng.standard_normal((24, 48), dtype=np.float32), mode="F").resize(
            (LENS_W, LENS_H), Image.Resampling.BICUBIC
        ),
        dtype=np.float32,
    ) * 0.025

    # Stepped inner glass bevel edge & subtle internal light-piping scatter near glass perimeter
    dx_edge = np.minimum(xx, (LENS_W - 1) - xx)
    dy_edge = np.minimum(yy, (LENS_H - 1) - yy)
    d_edge = np.minimum(dx_edge, dy_edge)
    # Dark outer bevel step (0..5 px) + faint glowing internal glass lip (6..14 px, slightly stronger at bottom)
    bevel_dark = np.clip((d_edge - 2.0) / 4.5, 0.28, 1.0)
    lip_glow = np.exp(-((d_edge - 8.5) / 4.2) ** 2) * (0.55 + 0.45 * np.clip((ny + 0.3) / 1.3, 0.0, 1.0))

    # Crisp luminous stencil text + multi-radius optical halation/bloom into smoky glass
    text = render_text_mask(lines)
    # Subtle soft stroke shoulder + medium glow + wide internal glass scatter
    bloom_tight = ndi.gaussian_filter(text, 2.0)
    bloom_mid = ndi.gaussian_filter(text, 6.5)
    bloom_wide = ndi.gaussian_filter(text, 18.0)

    # Color palettes sampled directly from references/apu/ts5m-apu-lit-macro.jpg
    if kind == "red":
        # Deep dark ruby-burgundy smoky glass + incandescent crimson-orange-red letters
        glass_base = np.array([56.0, 14.0, 15.0], dtype=np.float32)
        lip_col = np.array([32.0, 8.0, 7.0], dtype=np.float32)
        halo_col = np.array([155.0, 18.0, 14.0], dtype=np.float32)
        letter_mid = np.array([255.0, 48.0, 34.0], dtype=np.float32)
        letter_hot = np.array([255.0, 108.0, 72.0], dtype=np.float32)
    elif kind == "green":
        # Deep dark charcoal-emerald smoky glass + cool bright mint-emerald letters
        glass_base = np.array([17.0, 32.0, 22.0], dtype=np.float32)
        lip_col = np.array([10.0, 22.0, 14.0], dtype=np.float32)
        halo_col = np.array([24.0, 105.0, 52.0], dtype=np.float32)
        letter_mid = np.array([86.0, 244.0, 138.0], dtype=np.float32)
        letter_hot = np.array([168.0, 255.0, 194.0], dtype=np.float32)
    else:  # amber
        # Deep dark smoky-amber glass + warm glowing golden-amber letters + lower glass lip scatter
        glass_base = np.array([58.0, 36.0, 15.0], dtype=np.float32)
        lip_col = np.array([52.0, 30.0, 8.0], dtype=np.float32)
        halo_col = np.array([148.0, 84.0, 16.0], dtype=np.float32)
        letter_mid = np.array([255.0, 188.0, 46.0], dtype=np.float32)
        letter_hot = np.array([255.0, 232.0, 114.0], dtype=np.float32)

    # Compose smoky glass background with subtle bulb warmth & bevel rim scatter
    bg = (
        glass_base[None, None, :] * (0.72 + 0.34 * bulb[:, :, None] + cloud[:, :, None] * 1.8)
        + lip_col[None, None, :] * lip_glow[:, :, None]
        + halo_col[None, None, :] * (0.36 * bloom_wide[:, :, None] + 0.42 * bloom_mid[:, :, None])
    )
    bg *= bevel_dark[:, :, None]

    # Compose luminous letter strokes (brighter warm core in center of bulb hot-spots)
    hot_w = np.clip((bulb - 0.80) / 0.32, 0.0, 1.0)
    letter_col = letter_mid[None, None, :] * (1.0 - hot_w[:, :, None]) + letter_hot[None, None, :] * hot_w[:, :, None]
    # Blend crisp core + tight optical halation seamlessly onto smoky glass
    stroke_alpha = np.clip(text * 1.08 + 0.24 * bloom_tight, 0.0, 1.0)
    img = bg * (1.0 - stroke_alpha[:, :, None]) + letter_col * stroke_alpha[:, :, None]
    # Add fine optical grain
    img += grain[:, :, None] * 18.0
    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


def main() -> None:
    atlas = np.zeros((ATLAS_H, ATLAS_W, 3), dtype=np.uint8)
    mapping = {
        "version": "v099",
        "texture": "outputs/APU_lamps_v099_LIT.png",
        "resolution": [ATLAS_W, ATLAS_H],
        "uv_layer_name": "APU98_Lit",
        "references": [
            "references/apu/ts5m-apu-lit-macro.jpg",
            "references/apu/ra85663-apu-lit.jpg",
            "references/apu/tu154m-oblique-apu-lit.jpg",
        ],
        "notes": (
            "Matches real Soviet ТС-5М optical macro (ts5m-apu-lit-macro.jpg): ALL 10 windows use bright "
            "luminous colored GOST letters on deep dark smoky tinted glass with subtle inner glass bevel scatter. "
            "Identical 1024x1024 UV coordinates to v098 so APU98_Lit UV maps 1:1. Keeps exact Tu-154M RC-39 / "
            "RA-85663 node positions & colors (2172..2181); Р МАСЛА and Р ТОПЛИВА centered on 1 single line."
        ),
        "tiles": {},
    }

    for node_id, row, col, role, kind, lines, mat_name in ANNUNCIATORS:
        tile = render_tile(node_id, kind, lines)
        cx0 = col * CELL_W
        cy0 = TOP_OFF + row * CELL_H
        ax0 = cx0 + PAD_X
        ay0 = cy0 + PAD_Y
        ax1 = ax0 + LENS_W
        ay1 = ay0 + LENS_H

        # Place active tile + edge-extend full cell guard bands (zero mipmap bleed)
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
            "text": lines,
            "rc39_material_name": mat_name,
            "pixel_box_top_left": [ax0, ay0, ax1, ay1],
            "uv_box_blender": {
                "u_min": round(ax0 / ATLAS_W, 6),
                "u_max": round(ax1 / ATLAS_W, 6),
                "v_min": round(1.0 - ay1 / ATLAS_H, 6),
                "v_max": round(1.0 - ay0 / ATLAS_H, 6),
            },
        }

    out_png = OUT / "APU_lamps_v099_LIT.png"
    out_json = OUT / "APU_lamps_v099.json"
    Image.fromarray(atlas).save(out_png, compress_level=2)
    out_json.write_text(json.dumps(mapping, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out_png} ({ATLAS_W}x{ATLAS_H}) and {out_json} (10 tiles)")


if __name__ == "__main__":
    main()
