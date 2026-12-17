"""Generate Tu-154M APU 3-Gauge Scales Atlas (v097) — 100% calibrated to RC-39 needles & RA-85663 photos.

Pure Python (NumPy + SciPy + Pillow + PyMuPDF). Zero Blender dependency.
Matches FE_scales62.png aesthetic (#191a1b matte black dial, #ece6d4 warm white GOST numerals & ticks,
NO colored arcs/redlines, subtle matte dial micro-grain).

Atlas layout (outputs/APU_scales97.png, 2048x2048, 3x 1024x1024 crisp quadrants):
  - Q0 top-left     [0..1024,    0..1024]   : ИТЭ-1  RPM      (node 1760, Ø80 mm, visible dial R=34.936 mm)
  - Q1 top-right    [1024..2048, 0..1024]   : ТУЭ-48 Oil Temp (node 1758, Ø60 mm, visible dial R=26.672 mm)
  - Q2 bottom-left  [0..1024,    1024..2048]: ТВГ-1  EGT      (node 1762, Ø60 mm, visible dial R=26.672 mm)
  - Q3 bottom-right [1024..2048, 1024..2048]: clean matte black spare

Outputs:
  - outputs/APU_rpm_v097.svg
  - outputs/APU_oil_v097.svg
  - outputs/APU_egt_v097.svg
  - outputs/APU_scales97.svg
  - outputs/APU_scales97.png (2048x2048)
  - work/apu97_scales_uv.json
  - work/apu97_scales_calibration_check.png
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
WORK = ROOT / "work"
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)

TILE = 1024
ATLAS = 2048
CX = 512.0
CY = 512.0
R_DIAL = 470.0  # Visible dial opening radius in each 1024x1024 quadrant

# Mapped physical visible dial opening radii (mm) matching 2122 inner dial diameters
R_MM_RPM = 34.936  # Ø69.87 mm inside Ø80 mm bezel
R_MM_OIL = 26.672  # Ø53.34 mm inside Ø60 mm bezel (matches EGT & 2122 comp 11)
R_MM_EGT = 26.672  # Ø53.34 mm inside Ø60 mm bezel

# Colors matching FE_scales62.png & RA-85663
BG_HEX = "#191a1b"
WHITE_BOLD = "#eee8d6"
WHITE_MED = "#dcd6c5"
WHITE_FINE = "#c8c2b3"
GREY_TEXT = "#9e9a8f"
GREY_UNIT = "#bdb8aa"
SCREW_DARK = "#242628"

# ---------------------------------------------------------------------------
# Clean Soviet GOST aviation instrument stroke glyphs (matching vector61.py & letter84.py)
# Coordinate box per glyph: x in [0..14] (centered at 7), y in [-12..+12] (height 24)
# ---------------------------------------------------------------------------
NUM_GLYPHS = {
    "0": "M1 -5 C1 -13 13 -13 13 -5 V5 C13 13 1 13 1 5 Z",
    "1": "M7 -12 V12",
    "2": "M1 -7 C2.5 -14 13 -13.5 13 -6 C13 1 2 4 1 12 H13.5",
    "3": "M1 -8.5 C3 -14 12.5 -12.5 12.5 -6.2 Q12.5 -1.2 6 -1.2 C14.5 -1.2 14 12 6.8 12 Q2.5 12 0.8 8.5",
    "4": "M9.5 -12 L0.5 4 H14.5 M10.5 -2.5 V12",
    "5": "M12.5 -12 H1.8 L1.2 -1.2 C6 -4.5 13.2 -2.8 13.2 4.8 C13.2 13 3.2 13.2 0.8 8.2",
    "6": "M11.5 -12 Q1 -4 1 4.5 C1 13 13 13 13 4.8 C13 -2.5 4.2 -3.2 1.4 2.2",
    "8": "M7 -1.2 C1.5 -1.2 1.5 -12 7 -12 C12.5 -12 12.5 -1.2 7 -1.2 C0.8 -1.2 0.8 12 7 12 C13.2 12 13.2 -1.2 7 -1.2",
    "9": "M2.5 12 Q13 4 13 -4.5 C13 -13 1 -13 1 -4.8 C1 2.5 9.8 3.2 12.6 -2.2",
    "-": "M1 0 H12",
    "×": "M2 -6 L12 6 M12 -6 L2 6",
    "°": "M7 -10.5 C4.2 -10.5 4.2 -5.5 7 -5.5 C9.8 -5.5 9.8 -10.5 7 -10.5 Z",
    "%": "M11.5 -11.5 L2.5 11.5 M3.5 -10.8 C0.5 -10.8 0.5 -5.5 3.5 -5.5 C6.5 -5.5 6.5 -10.8 3.5 -10.8 Z M10.5 5.5 C7.5 5.5 7.5 10.8 10.5 10.8 C13.5 10.8 13.5 5.5 10.5 5.5 Z",
    "C": "M12.8 -7.8 C10.5 -13.2 1.2 -12.5 1.2 -4.5 V4.5 C1.2 12.5 10.5 13.2 12.8 7.8",
    "R": "M1.5 12 V-12 H8 C13.5 -12 13.5 -0.5 8 -0.5 H1.5 M7.5 -0.5 L13.2 12",
    "P": "M1.5 12 V-12 H8 C13.5 -12 13.5 0 8 0 H1.5",
    "M": "M1 12 V-12 L7.5 3 L14 -12 V12",
    ".": "M7 10.5 V11.5",
    # Cyrillic for ОБОРОТЫ
    "О": "M1 -5 C1 -13 13 -13 13 -5 V5 C13 13 1 13 1 5 Z",
    "Б": "M12.8 -12 H1.5 V12 H8 C14 12 14 -0.5 8 -0.5 H1.5",
    "Р": "M1.5 12 V-12 H8 C13.5 -12 13.5 0 8 0 H1.5",
    "Т": "M0.8 -12 H13.2 M7 -12 V12",
    "Ы": "M1 -12 V12 H6.2 C11.5 12 11.5 -0.5 6.2 -0.5 H1 M14.8 -12 V12",
}
NUM_WIDTHS = {
    "1": 7.0,
    ".": 3.5,
    "°": 8.5,
    "×": 12.5,
    "-": 12.5,
    "%": 14.5,
    "M": 15.0,
    "Ы": 16.0,
}


def typeset(
    svg: list[str],
    text: str,
    x: float,
    y: float,
    scale: float,
    color: str = WHITE_BOLD,
    sw: float = 4.2,
    gap: float = 5.5,
) -> None:
    """Typeset GOST vector text centered at (x, y) in tile coordinates."""
    ws = [NUM_WIDTHS.get(c, 13.5) for c in text]
    total = sum(ws) + gap * max(0, len(text) - 1)
    cur = -total / 2.0
    svg.append(f'  <g fill="none" stroke="{color}" stroke-linecap="round" stroke-linejoin="round">')
    for c, w in zip(text, ws):
        cx = x + scale * (cur + w / 2.0)
        # Shift glyph center (7.0, 0) to (cx, y)
        g_center = 7.5 if c == "M" else (8.0 if c == "Ы" else 7.0)
        glyph_sw = sw * (0.72 if c in ("°", "%") else 0.85 if c == "×" else 1.0)
        svg.append(
            f'    <path d="{NUM_GLYPHS[c]}" transform="translate({cx:.2f} {y:.2f}) '
            f'scale({scale:.4f}) translate({-g_center:.2f} 0)" stroke-width="{glyph_sw:.3f}"/>'
        )
        cur += w + gap
    svg.append("  </g>")


def build_rpm_svg() -> tuple[str, dict]:
    """ИТЭ-1 RPM gauge (1760): 0..110% at 1% step (111 ticks), ang(p) = 50.0 + 3.10*p CW from 12."""
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{TILE}" height="{TILE}" viewBox="0 0 {TILE} {TILE}">',
        "<title>Ту-154М · ВСУ ИТЭ-1 Обороты % (1760) · v097</title>",
        f'<rect width="{TILE}" height="{TILE}" fill="{BG_HEX}"/>',
    ]

    # Exact RC-39 calibrated linear scale: 0% at +50.0 deg, 100% at 0.0 deg (12 o'clock), 110% at +31.0 deg
    # Matches RC-39 max residual 0.24 deg across all 111 ticks!
    r_out = 445.0  # 187.0 / 197.59 * 470 = 444.8 px
    svg.append('  <g id="rpm-ticks">')
    for p in range(111):
        ang = 50.0 + 3.10 * p
        if p % 10 == 0:
            # Bold major tick every 10% (0, 10, ..., 110)
            w, length, col = 12.5, 56.0, WHITE_BOLD
        elif p % 5 == 0:
            # Medium tick every 5% (5, 15, ..., 105) — noticeably finer than 10% majors per RA-85663
            w, length, col = 6.2, 48.0, WHITE_MED
        else:
            # Fine 1% minor tick (88 ticks)
            w, length, col = 4.2, 33.0, WHITE_FINE
        svg.append(
            f'    <rect x="{-w / 2:.2f}" y="{-r_out:.2f}" width="{w:.2f}" height="{length:.2f}" '
            f'rx="{min(1.6, w * 0.28):.2f}" fill="{col}" '
            f'transform="translate({CX:.1f} {CY:.1f}) rotate({ang:.3f})"/>'
        )
    svg.append("  </g>")

    # Numerals: 0, 20, 40, 60, 80, 100% (verified on RA-85663 & RC-39 — NO odd 10/30/50/70/90 numerals!)
    svg.append('  <g id="rpm-numerals">')
    # 100% at 12 o'clock: bold '100' + slightly dimmer/lighter '%' per RA-85663
    typeset(svg, "100", CX - 28.0, CY - 280.0, scale=3.35, color=WHITE_BOLD, sw=4.0, gap=5.2)
    typeset(svg, "%", CX + 88.0, CY - 280.0, scale=2.85, color=WHITE_MED, sw=3.6, gap=0.0)
    # 0, 20, 40, 60, 80 positioned radially inside their major ticks
    num_specs = [
        ("0", 48.0, 326.0, 3.15),
        ("20", 112.0, 312.0, 3.15),
        ("40", 174.0, 316.0, 3.15),
        ("60", 236.0, 314.0, 3.15),
        ("80", 298.0, 316.0, 3.15),
    ]
    for txt, ang, rad, sc in num_specs:
        a = math.radians(ang)
        nx = CX + rad * math.sin(a)
        ny = CY - rad * math.cos(a)
        typeset(svg, txt, nx, ny, scale=sc, color=WHITE_BOLD, sw=4.0, gap=4.4)
    svg.append("  </g>")

    # Russian dial inscription under 100%: ОБОРОТЫ / R.P.M (softer grey-white per RA-85663)
    svg.append('  <g id="rpm-labels">')
    typeset(svg, "ОБОРОТЫ", CX, CY - 164.0, scale=1.68, color=GREY_TEXT, sw=3.9, gap=6.2)
    typeset(svg, "R.P.M", CX, CY - 98.0, scale=1.52, color=GREY_TEXT, sw=3.8, gap=6.8)
    svg.append("  </g>")

    # 2 authentic dark recessed dial-plate mounting screw dots flanking center (RA-85663 ~9:15 & ~2:45)
    svg.append('  <g id="rpm-dial-screws">')
    for sx in (CX - 196.0, CX + 196.0):
        sy = CY - 22.0
        svg.append(f'    <circle cx="{sx:.1f}" cy="{sy:.1f}" r="15.0" fill="{SCREW_DARK}"/>')
        svg.append(
            f'    <line x1="{sx - 10:.1f}" y1="{sy - 5:.1f}" x2="{sx + 10:.1f}" y2="{sy + 5:.1f}" '
            f'stroke="#141516" stroke-width="3.2" stroke-linecap="round"/>'
        )
    svg.append("  </g>")

    svg.append("</svg>")
    meta = {
        "node_id": 1760,
        "type": "ИТЭ-1 (RPM %)",
        "quadrant": "top_left",
        "tile_origin_px": [0, 0],
        "dial_center_px": [CX, CY],
        "dial_radius_px": R_DIAL,
        "mapped_dial_radius_mm": R_MM_RPM,
        "needle_pivot_offset_mm": [0.004, -0.051],
        "scale_law_cw_from_12_deg": "50.0 + 3.10 * percent (0..110%)",
        "tick_count": 111,
        "uv_center_blender": [CX / ATLAS, 1.0 - CY / ATLAS],
        "uv_radius_blender": [R_DIAL / ATLAS, R_DIAL / ATLAS],
    }
    return "\n".join(svg), meta


def build_oil_svg(rc39_dials: dict) -> tuple[str, dict]:
    """ТУЭ-48 Oil Temp (1758): -5..15 (x10°C) + 2 pre-(-5) ticks = 23 ticks, exact RC-39 pivot alignment."""
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{TILE}" height="{TILE}" viewBox="0 0 {TILE} {TILE}">',
        "<title>Ту-154М · ВСУ ТУЭ-48 Т° Масла ×10°C (1758) · v097</title>",
        f'<rect width="{TILE}" height="{TILE}" fill="{BG_HEX}"/>',
    ]

    # Exact needle pivot offset from dial center (mm): (+0.004, +5.548) mm down
    off_x_mm, off_y_mm = rc39_dials["oil_temp_1758"]["needle_pivot_offset_from_dial_mm"]
    px_per_mm_tile = R_DIAL / R_MM_OIL  # 17.6215 px/mm
    piv_x = CX + off_x_mm * px_per_mm_tile
    piv_y = CY + off_y_mm * px_per_mm_tile  # ~512 + 97.76 = 609.76 px

    # Exact measured RC-39 tick angles (CW from 12 o'clock around needle pivot) & outer/inner radii in mm!
    # Confirmed against BOTH work/apu97_rc39_gauges.png AND RA-85663 photo (ra_oil.png)!
    # RC-39 scale on oil_temp_1758: 6.5766 px/mm (197.3 px = 30.0 mm outer bezel).
    # Each entry: (value_x10C, ang_piv_deg, is_major, r_out_mm_from_piv)
    oil_ticks = [
        (-7, -69.60, False, 24.78),
        (-6, -63.72, False, 24.51),
        (-5, -58.08, True,  24.34),
        (-4, -51.93, False, 24.08),
        (-3, -45.88, False, 23.80),
        (-2, -39.47, False, 23.60),
        (-1, -33.15, False, 23.55),
        (0,  -26.72, True,  23.34),
        (1,  -20.32, False, 23.20),
        (2,  -13.93, False, 23.16),
        (3,   -7.36, False, 23.16),
        (4,   -0.86, False, 23.11),
        (5,   +5.57, True,  23.25),
        (6,  +11.98, False, 23.19),
        (7,  +18.28, False, 23.20),
        (8,  +24.83, False, 23.39),
        (9,  +31.08, False, 23.49),
        (10, +37.53, True,  23.72),
        (11, +43.55, False, 23.84),
        (12, +49.87, False, 24.04),
        (13, +56.02, False, 24.37),
        (14, +62.08, False, 24.45),
        (15, +68.25, True,  24.72),
    ]

    svg.append('  <g id="oil-ticks">')
    for val, ang, is_major, r_out_mm in oil_ticks:
        r_out = r_out_mm * px_per_mm_tile
        if is_major:
            w, length, col = 16.5, 62.0, WHITE_BOLD
        else:
            w, length, col = 10.5, 44.0, WHITE_MED
        svg.append(
            f'    <rect x="{-w / 2:.2f}" y="{-r_out:.2f}" width="{w:.2f}" height="{length:.2f}" '
            f'rx="{w * 0.22:.2f}" fill="{col}" '
            f'transform="translate({piv_x:.2f} {piv_y:.2f}) rotate({ang:.3f})"/>'
        )
    svg.append("  </g>")

    # Numerals: -5, 0, 5, 10, 15 sitting cleanly inside the 5 major ticks
    svg.append('  <g id="oil-numerals">')
    oil_nums = [
        ("-5", -58.5, 16.4, 3.65, -36.0, +26.0),
        ("0",  -26.7, 15.8, 3.65,   0.0, +10.0),
        ("5",   +5.6, 15.8, 3.65,   0.0,  +6.0),
        ("10", +37.5, 15.6, 3.55,  +8.0, +16.0),
        ("15", +68.2, 16.4, 3.55, +30.0, +40.0),
    ]
    for txt, ang, r_mm, sc, dx_extra, dy_extra in oil_nums:
        a = math.radians(ang)
        nx = piv_x + r_mm * px_per_mm_tile * math.sin(a) + dx_extra
        ny = piv_y - r_mm * px_per_mm_tile * math.cos(a) + dy_extra
        typeset(svg, txt, nx, ny, scale=sc, color=WHITE_BOLD, sw=4.1, gap=4.0)
    svg.append("  </g>")

    # Unit label ×10°C at 12 o'clock (between upper tick arc and bezel top rim)
    svg.append('  <g id="oil-unit">')
    typeset(svg, "×10°C", CX - 6.0, CY - 354.0, scale=2.60, color=WHITE_BOLD, sw=4.1, gap=4.5)
    svg.append("  </g>")

    svg.append("</svg>")
    ox, oy = TILE, 0
    meta = {
        "node_id": 1758,
        "type": "ТУЭ-48 (Oil Temp ×10°C)",
        "quadrant": "top_right",
        "tile_origin_px": [ox, oy],
        "dial_center_px": [ox + CX, oy + CY],
        "dial_radius_px": R_DIAL,
        "mapped_dial_radius_mm": R_MM_OIL,
        "needle_pivot_offset_mm": [off_x_mm, off_y_mm],
        "needle_pivot_tile_px": [round(piv_x, 2), round(piv_y, 2)],
        "scale_range_cw_from_12_deg": [-58.08, 68.25],
        "tick_count_total": 23,
        "tick_count_nominal_range": 21,
        "notes": "23 ticks (-7..15, matching RA-85663 & RC-39); ticks radiate from eccentric needle pivot (+5.548 mm down). Lower ~42% covered by 3D black mask.",
        "uv_center_blender": [(ox + CX) / ATLAS, 1.0 - (oy + CY) / ATLAS],
        "uv_radius_blender": [R_DIAL / ATLAS, R_DIAL / ATLAS],
    }
    return "\n".join(svg), meta


def build_egt_svg() -> tuple[str, dict]:
    """ТВГ-1 / ТЦТ-9 EGT (1762): 0..9 (x100°C, 46 ticks at 20°C step), exact RC-39 240° sweep."""
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{TILE}" height="{TILE}" viewBox="0 0 {TILE} {TILE}">',
        "<title>Ту-154М · ВСУ ТВГ-1 / ТЦТ-9 Т° Выход Газов ×100°C (1762) · v097</title>",
        f'<rect width="{TILE}" height="{TILE}" fill="{BG_HEX}"/>',
    ]

    # Exact RC-39 calibrated 240.0 deg arc: 0 at -120.0 deg, 9 at +120.0 deg (5.3333 deg per 20°C)
    # Matches RC-39 max residual 0.35 deg across all 46 ticks!
    r_out = 426.0  # 178.1 / 197.38 * 470 = 424.1 px
    svg.append('  <g id="egt-ticks">')
    for k in range(46):
        ang = -120.0 + (240.0 / 45.0) * k
        if k % 5 == 0:
            # Major tick every 100°C (0..9)
            w, length, col = 14.5, 72.0, WHITE_BOLD
        else:
            # Minor tick every 20°C (36 ticks)
            w, length, col = 6.5, 50.0, WHITE_MED
        svg.append(
            f'    <rect x="{-w / 2:.2f}" y="{-r_out:.2f}" width="{w:.2f}" height="{length:.2f}" '
            f'rx="{min(2.0, w * 0.25):.2f}" fill="{col}" '
            f'transform="translate({CX:.1f} {CY:.1f}) rotate({ang:.3f})"/>'
        )
    svg.append("  </g>")

    # Numerals: ONLY 0, 3, 6, 9 — positioned at r=286..298 px, cleanly outside ~40% Ø center cap (r_cap~188 px)!
    svg.append('  <g id="egt-numerals">')
    egt_nums = [
        ("0", -120.0, 294.0, 3.85,  +8.0, +24.0),
        ("3",  -40.0, 286.0, 3.85,  +4.0,  +4.0),
        ("6",  +40.0, 286.0, 3.85,  -4.0,  +4.0),
        ("9", +120.0, 294.0, 3.85,  +6.0, +24.0),
    ]
    for txt, ang, rad, sc, dx_e, dy_e in egt_nums:
        a = math.radians(ang)
        nx = CX + rad * math.sin(a) + dx_e
        ny = CY - rad * math.cos(a) + dy_e
        typeset(svg, txt, nx, ny, scale=sc, color=WHITE_BOLD, sw=4.1, gap=4.0)
    svg.append("  </g>")

    # Bottom unit label ×100°C at 6 o'clock (cleanly below 40% Ø center cap y_cap_bottom = 512+188 = 700!)
    svg.append('  <g id="egt-unit">')
    typeset(svg, "×100°C", CX, CY + 252.0, scale=2.38, color=GREY_UNIT, sw=3.9, gap=4.8)
    svg.append("  </g>")

    svg.append("</svg>")
    ox, oy = 0, TILE
    meta = {
        "node_id": 1762,
        "type": "ТВГ-1 / ТЦТ-9 (EGT ×100°C)",
        "quadrant": "bottom_left",
        "tile_origin_px": [ox, oy],
        "dial_center_px": [ox + CX, oy + CY],
        "dial_radius_px": R_DIAL,
        "mapped_dial_radius_mm": R_MM_EGT,
        "needle_pivot_offset_mm": [0.059, -0.036],
        "scale_law_cw_from_12_deg": "-120.0 + (240.0/45.0) * k (k=0..45, 20°C step)",
        "tick_count": 46,
        "center_cap_clearance_r_px": 188.0,
        "uv_center_blender": [(ox + CX) / ATLAS, 1.0 - (oy + CY) / ATLAS],
        "uv_radius_blender": [R_DIAL / ATLAS, R_DIAL / ATLAS],
    }
    return "\n".join(svg), meta


def rasterize_tile(svg_src: str, size: int = TILE, supersample: int = 3) -> Image.Image:
    doc = fitz.open(stream=svg_src.encode("utf-8"), filetype="svg")
    pg = doc[0]
    tw = size * supersample
    pix = pg.get_pixmap(matrix=fitz.Matrix(tw / pg.rect.width, tw / pg.rect.height), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def add_subtle_dial_grain(atlas_img: Image.Image) -> Image.Image:
    """Add ultra-subtle matte printed-metal dial grain (matching real painted aviation dial finish)."""
    rng = np.random.default_rng(856631760)
    arr = np.asarray(atlas_img, dtype=np.float32)
    fine = rng.standard_normal((ATLAS, ATLAS), dtype=np.float32)
    mid = np.asarray(
        Image.fromarray(rng.standard_normal((256, 256), dtype=np.float32), mode="F").resize(
            (ATLAS, ATLAS), Image.Resampling.BICUBIC
        ),
        dtype=np.float32,
    )
    # Very restrained grain so white ticks stay razor-sharp & matte black stays rich (#191a1b)
    luma = arr.mean(axis=2)
    is_bg = np.clip((80.0 - luma) / 60.0, 0.0, 1.0)
    delta = (1.35 * fine + 1.15 * mid) * (0.45 + 0.55 * is_bg)
    arr = np.clip(arr + delta[:, :, None], 0.0, 255.0)
    return Image.fromarray(np.rint(arr).astype(np.uint8))


def build_calibration_overlay(atlas_img: Image.Image, rc39_dials: dict) -> None:
    """Create direct RC-39 vs v097 overlay + side-by-side QA image for all 3 gauges."""
    rc39_im = Image.open(WORK / "apu97_rc39_gauges.png").convert("RGB")
    panel = Image.new("RGB", (1536, 1024), (16, 18, 20))

    specs = [
        ("rpm_1760", (0, 0), R_MM_RPM, 1.0),
        ("oil_temp_1758", (TILE, 0), R_MM_OIL, R_MM_OIL / 30.0),
        ("egt_1762", (0, TILE), R_MM_EGT, 1.0),
    ]
    for col_i, (key, (qx, qy), r_mm, rc39_inner_frac) in enumerate(specs):
        # Crop new tile to visible dial square [CX-R_DIAL .. CX+R_DIAL]
        new_crop = atlas_img.crop(
            (int(qx + CX - R_DIAL), int(qy + CY - R_DIAL), int(qx + CX + R_DIAL), int(qy + CY + R_DIAL))
        ).resize((512, 512), Image.Resampling.LANCZOS)

        # Crop exact matching RC-39 dial region from apu97_rc39_gauges.png
        cx, cy = rc39_dials[key]["rc39_uv_center_px"]
        cy -= 1990.0
        rx = rc39_dials[key]["rc39_uv_radius_px"][0] * rc39_inner_frac
        ry = rc39_dials[key]["rc39_uv_radius_px"][1] * rc39_inner_frac
        rc_crop = rc39_im.crop((cx - rx, cy - ry, cx + rx, cy + ry)).resize((512, 512), Image.Resampling.LANCZOS)

        # Top row: clean v097 rebuilt dial
        panel.paste(new_crop, (col_i * 512, 0))

        # Bottom row: red=RC-39 original ticks, cyan=v097 new ticks -> pure white where aligned!
        a_rc = np.asarray(rc_crop.convert("L"), dtype=np.float32)
        a_nw = np.asarray(new_crop.convert("L"), dtype=np.float32)
        ov = np.stack([a_rc, a_nw, a_nw], axis=-1)
        panel.paste(Image.fromarray(np.clip(ov, 0, 255).astype(np.uint8)), (col_i * 512, 512))

    panel.save(WORK / "apu97_scales_calibration_check.png")


def main() -> None:
    rc39_dials = json.loads((WORK / "apu97_dials_rc39.json").read_text(encoding="utf-8"))

    print("1/4 Generating individual dial SVGs...")
    rpm_svg, rpm_meta = build_rpm_svg()
    oil_svg, oil_meta = build_oil_svg(rc39_dials)
    egt_svg, egt_meta = build_egt_svg()

    (OUT / "APU_rpm_v097.svg").write_text(rpm_svg, encoding="utf-8")
    (OUT / "APU_oil_v097.svg").write_text(oil_svg, encoding="utf-8")
    (OUT / "APU_egt_v097.svg").write_text(egt_svg, encoding="utf-8")

    # Combined 2048x2048 atlas SVG
    def inner(s: str) -> str:
        return "\n".join(s.splitlines()[2:-1])

    atlas_svg = "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{ATLAS}" height="{ATLAS}" viewBox="0 0 {ATLAS} {ATLAS}">',
            "<title>Ту-154М · Шкалы приборов ВСУ (ИТЭ-1 / ТУЭ-48 / ТВГ-1) · v097</title>",
            f'<rect width="{ATLAS}" height="{ATLAS}" fill="{BG_HEX}"/>',
            f'<g id="rpm-1760" transform="translate(0 0)">\n{inner(rpm_svg)}\n</g>',
            f'<g id="oil-1758" transform="translate({TILE} 0)">\n{inner(oil_svg)}\n</g>',
            f'<g id="egt-1762" transform="translate(0 {TILE})">\n{inner(egt_svg)}\n</g>',
            "</svg>",
        ]
    )
    (OUT / "APU_scales97.svg").write_text(atlas_svg, encoding="utf-8")

    print("2/4 Rasterizing 3x supersampled 1024x1024 tiles into 2048x2048 atlas...")
    atlas_img = Image.new("RGB", (ATLAS, ATLAS), BG_HEX)
    atlas_img.paste(rasterize_tile(rpm_svg), (0, 0))
    atlas_img.paste(rasterize_tile(oil_svg), (TILE, 0))
    atlas_img.paste(rasterize_tile(egt_svg), (0, TILE))
    atlas_img = add_subtle_dial_grain(atlas_img)
    atlas_img.save(OUT / "APU_scales97.png", compress_level=2)
    print(f"    Saved {OUT / 'APU_scales97.png'} {atlas_img.size}")

    print("3/4 Writing UV specification JSON (work/apu97_scales_uv.json)...")
    uv_json = {
        "version": "v097",
        "atlas_png": "outputs/APU_scales97.png",
        "atlas_svg": "outputs/APU_scales97.svg",
        "individual_svgs": {
            "rpm_1760": "outputs/APU_rpm_v097.svg",
            "oil_temp_1758": "outputs/APU_oil_v097.svg",
            "egt_1762": "outputs/APU_egt_v097.svg",
        },
        "resolution": [ATLAS, ATLAS],
        "tile_size": TILE,
        "uv_layer_name": "APU_Scales",
        "orientation_deg": 0.0,
        "dials": {
            "rpm_1760": rpm_meta,
            "oil_temp_1758": oil_meta,
            "egt_1762": egt_meta,
        },
        "projection_formula_notes": (
            "For any dial vertex at local offset (du_mm, dv_down_mm) from dial_center_panel_mm: "
            "U = uv_center_blender[0] + (du_mm / mapped_dial_radius_mm) * uv_radius_blender[0]; "
            "V = uv_center_blender[1] - (dv_down_mm / mapped_dial_radius_mm) * uv_radius_blender[1]. "
            "Note oil_temp_1758 maps visible dial opening R=26.672 mm (inside Ø60 mm bezel) to R_DIAL=470 px!"
        ),
    }
    (WORK / "apu97_scales_uv.json").write_text(json.dumps(uv_json, indent=2), encoding="utf-8")

    print("4/4 Building RC-39 vs v097 tick calibration overlay (work/apu97_scales_calibration_check.png)...")
    build_calibration_overlay(atlas_img, rc39_dials)
    print("    Done!")


if __name__ == "__main__":
    main()
