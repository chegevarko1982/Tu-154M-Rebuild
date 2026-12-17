"""Generate Tu-154M APU panel (Панель ВСУ) vector SVG, UV mapping JSON, and 4K PBR maps (v097).

Pure Python (NumPy + SciPy + Pillow + PyMuPDF). Zero Blender dependency.
Exact visual, RAL 6033 enamel, roughness, orange-peel, GOST stroke engraving, and patina
parity with FE_panel_v095 (scripts/letter84.py, pbr84.py, patina88.py, panel89.py, metal95.py).

Outputs:
  - outputs/APU_panel_v097.svg
  - outputs/APU_panel_v097_ALBD.png  (4096x4096 sRGB)
  - outputs/APU_panel_v097_COMP.png  (4096x4096 linear: R=AO, G=Roughness, B=Metallic)
  - outputs/APU_panel_v097_NORM_DX.png (4096x4096 DirectX tangent-space normal, +v down)
  - work/apu97_panel_uv.json         (exact physical mm <-> UV transform & hardware strips)
  - work/apu97_panel_layout_check.png (QA overlay with all 3D cutouts & clearances)
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

import numpy as np
import pymupdf as fitz
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
WORK = ROOT / "work"
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Physical panel frame (synced with @blender-lead #15 from 2392:688..759)
# ---------------------------------------------------------------------------
W_MM = 269.088
H_MM = 193.306
PANEL_FRAME = {
    "origin_TL_fe_mm": [-76.394, -585.842, -326.343],
    "U_right_axis": [0.0, 1.0, 0.0],
    "V_down_axis": [0.175871, 0.0, -0.984413],
    "normal_axis": [0.984413, 0.0, 0.175871],
    "width_mm": W_MM,
    "height_mm": H_MM,
}

# Exact horizontal texel density of FE_panel_v095: 3.072 * (3920 / 840) = 14.336 px/mm
# Isotropic 14.336 px/mm across BOTH U and V for zero distortion!
N = 4096
PX_PER_MM = 3.072 * (3920.0 / 840.0)  # 14.336 px/mm
MARGIN_X = 40.0
MARGIN_Y = 40.0
W_PX = W_MM * PX_PER_MM  # 3857.6456 px
H_PX = H_MM * PX_PER_MM  # 2771.2348 px

# Hardware & cutout positions in physical (u_mm, v_mm) from #15
TOGGLES = {
    1748: (32.44, 62.11, 6.7),   # bore Ø13.4 mm
    1750: (58.74, 62.11, 6.7),
    1752: (32.44, 101.85, 6.7),
}
WELLS = {
    1754: (29.84, 155.82, 11.5, 12.2),  # 2124-locked center (#17): well Ø23.0 mm, chamfer rim Ø24.4 mm
    1756: (63.99, 155.82, 11.5, 12.2),
}
LAMP_BTN = {
    1598: (63.99, 127.51, 7.2),  # 2124-locked center (#17): hole Ø14.4 mm
}
GAUGES = {
    1760: (193.64, 55.16, 40.0),   # RPM Ø80 mm
    1758: (125.34, 140.12, 30.0),  # Oil Temp Ø60 mm
    1762: (204.04, 140.08, 30.0),  # EGT Ø60 mm
}
ANNUNC_BOX = {
    "u_center": 100.03,
    "w_mm": 56.2,
    "rows_v": [26.17, 41.52, 56.79, 72.10, 87.45],
    "h_mm": 76.6,
    "v_center": 56.81,
}

# ---------------------------------------------------------------------------
# 2. Exact GOST stroke alphabet from scripts/letter84.py (plus degree ring °)
# ---------------------------------------------------------------------------
GLYPHS = {
    "А": "M0 10L3 0H4L7 10M1 7H6",
    "Б": "M6.5 0H0V10H4C8 10 8 4.7 4 4.7H0",
    "В": "M0 0H3.7C7.2 0 7.2 4.8 3.7 4.8H0M3.7 4.8C7.6 4.8 7.6 10 3.7 10H0V0",
    "Г": "M0 10V0H6",
    "Д": "M0 10L1.7 7.5L2.5 0H6.5V10M-.4 11.6V10H8V11.6",
    "Е": "M6 0H0V10H6M0 4.8H5",
    "Ж": "M0 0L3 4.8L0 10M9 0L6 4.8L9 10M4.5 0V10M3 4.8H6",
    "З": "M.3 1Q1.5 0 3 0C7.4 0 7.3 4.7 3.4 4.7H2.1M3.4 4.7C7.7 4.7 7.6 10 3 10Q1 10 0 8.8",
    "И": "M0 0V10L6.6 0V10",
    "Й": "M0 0V10L6.6 0V10M1.3 -2.7Q3.3 -1.2 5.3 -2.7",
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
    "Ф": "M4 -0.5V10.5M4 1.2C-1.6 1.2 -1.6 8.8 4 8.8C9.6 8.8 9.6 1.2 4 1.2Z",
    "Х": "M0 0L6.5 10M6.5 0L0 10",
    "Ч": "M0 0V3.3Q0 6.2 3.4 5.7L6.3 5.2M6.3 0V10",
    "Ш": "M0 0V10H9V0M4.5 0V10",
    "Ь": "M0 0V10H3.1C7.2 10 7.2 4.6 3.1 4.6H0",
    "Ы": "M0 0V10H3.1C7 10 7 4.6 3.1 4.6H0M8.6 0V10",
    "Э": "M0 1.2C2 -1 6.5 -.2 6.5 3.7V6.3C6.5 10.2 2 11 0 8.7M2.4 4.9H6.4",
    "Ю": "M0 0V10M0 5H3M3 3.2C3 -1.1 9.4 -1.1 9.4 3.2V6.8C9.4 11.1 3 11.1 3 6.8Z",
    "Я": "M6.4 10V0H3.2C-.9 0 -.9 5.6 3.2 5.6H6.4M3.2 5.6L0 10",
    ".": "M0 9.6V10",
    "°": "M0 1.6C0 -0.2 3.2 -0.2 3.2 1.6C3.2 3.4 0 3.4 0 1.6Z",
    " ": "",
}
WIDTHS = {
    "М": 8.0, "Л": 6.7, "Т": 7.0, "А": 7.0, "Е": 6.0, "Ф": 8.0,
    "Ш": 9.0, "Ж": 9.0, "Ы": 8.6, "Ю": 9.4, ".": 0.9, "°": 3.4, " ": 4.4,
}


def build_svg() -> str:
    """Build clean grouped SVG in physical mm coordinates (0..269.088 x 0..193.306)."""
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_MM:.3f}mm" height="{H_MM:.3f}mm" '
        f'viewBox="0 0 {W_MM:.3f} {H_MM:.3f}">',
        "<title>Ту-154М · Панель запуска ВСУ · RA-85663 / LYS_1591 (v097)</title>",
        f'<rect width="{W_MM:.3f}" height="{H_MM:.3f}" fill="#000"/>',
        '<g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">',
    ]

    def group(gid: str) -> None:
        svg.append(f'  <g id="{gid}">')

    def end() -> None:
        svg.append("  </g>")

    def path(d: str, w_mm: float = 1.04) -> None:
        svg.append(f'    <path d="{d}" stroke-width="{w_mm:.3f}"/>')

    def label(
        x: float,
        y: float,
        text: str,
        h_mm: float = 2.95,
        w_mm: float | None = None,
        track: float = 3.8,
        sw: float = 1.95,
    ) -> None:
        widths0 = [WIDTHS.get(c, 6.5) for c in text]
        natural = sum(widths0) + track * max(0, len(text) - 1)
        sy = h_mm / 10.0
        sx = sy * 0.95
        if w_mm is not None and len(text) > 1:
            if w_mm > natural * sx:
                track += (w_mm / sx - natural) / (len(text) - 1)
            elif w_mm < natural * sx:
                track = max(3.1, track + (w_mm / sx - natural) / (len(text) - 1))
                sx = w_mm / (sum(widths0) + track * (len(text) - 1))
        span = (sum(widths0) + track * max(0, len(text) - 1)) * sx
        cur = -span / 2.0
        # stroke-width in mm in outer coordinate space (scaled inside each glyph transform -> use sw on glyph)
        svg.append(
            f'    <g aria-label="{html.escape(text)}" transform="translate({x:.3f} {y:.3f})">'
            f"<title>{html.escape(text)}</title>"
        )
        for c, cw in zip(text, widths0):
            dx = cur + cw * sx / 2.0
            if c != " ":
                # Note: stroke-width in glyph coordinates (0..10) = sw; uniform stroke in mm = sw * sy
                svg.append(
                    f'      <path transform="translate({dx:.3f} 0) scale({sx:.5f} {sy:.5f}) '
                    f'translate({-cw / 2:.3f} -5)" stroke-width="{sw:.3f}" d="{GLYPHS[c]}"/>'
                )
            cur += sx * (cw + track)
        svg.append("    </g>")

    def temp_caption(cx: float, y: float, suffix: str, total_w: float) -> None:
        """Render 'Т° <suffix>' matching RA-85663: taller T + superscript degree ring + suffix."""
        # Estimate total width to center the whole caption cleanly at cx
        t_h = 4.35
        s_h = 3.05
        sy_t = t_h / 10.0
        sx_t = sy_t * 0.95
        deg_w = 2.1
        gap_after_deg = 3.2
        # Compute suffix width
        sw_list = [WIDTHS.get(c, 6.5) for c in suffix]
        sy_s = s_h / 10.0
        sx_s = sy_s * 0.95
        track_s = 3.5
        nat_s = (sum(sw_list) + track_s * (len(suffix) - 1)) * sx_s
        target_s = total_w - (7.0 * sx_t + deg_w + gap_after_deg)
        if target_s < nat_s:
            sx_s *= target_s / nat_s
            nat_s = target_s
        full_w = 7.0 * sx_t + deg_w + gap_after_deg + nat_s
        x_start = cx - full_w / 2.0
        # Draw taller 'Т'
        tx = x_start + 3.5 * sx_t
        ty = y - 0.55  # baseline aligned with suffix bottom
        label(tx, ty, "Т", h_mm=t_h, sw=1.82)
        # Draw superscript degree circle '°' right of T top bar
        deg_x = x_start + 7.0 * sx_t + 1.15
        deg_y = ty - 1.40
        svg.append(
            f'    <circle cx="{deg_x:.3f}" cy="{deg_y:.3f}" r="0.68" stroke-width="0.46"/>'
        )
        # Draw suffix
        sx_center = x_start + 7.0 * sx_t + deg_w + gap_after_deg + nat_s / 2.0
        label(sx_center, y, suffix, h_mm=s_h, w_mm=nat_s, track=track_s, sw=1.95)

    # --- Top white divider line (matches FE_panel_v095 divider line width 1.04 mm) ---
    group("border-top")
    path(f"M1.5 1.80 H{W_MM - 1.5:.3f}", w_mm=1.04)
    end()

    # --- Full-width spaced header: З А П У С К   В С У (exact RA-85663 positions) ---
    group("header")
    header_letters = [
        (22.5, "З"), (44.5, "А"), (66.0, "П"), (88.5, "У"), (111.0, "С"), (134.0, "К"),
        (175.0, "В"), (193.6, "С"), (212.5, "У"),
    ]
    for lx, ch in header_letters:
        label(lx, 9.2, ch, h_mm=4.25, sw=1.88)
    end()

    # --- Toggle 1748: Main Switch (ЗАПУСК / ВЫКЛ.) ---
    group("toggle-1748-main")
    u, v, _ = TOGGLES[1748]
    label(u, 46.2, "ЗАПУСК", h_mm=2.90, w_mm=17.2)
    label(u, 77.2, "ВЫКЛ.", h_mm=2.85, w_mm=13.4)
    end()

    # --- Toggle 1750: Start Mode (ЗАПУСК / ХОЛ. ПРОКР.) ---
    group("toggle-1750-mode")
    u, v, _ = TOGGLES[1750]
    label(u, 46.2, "ЗАПУСК", h_mm=2.90, w_mm=17.2)
    label(u, 76.0, "ХОЛ.", h_mm=2.70, w_mm=10.8)
    label(u, 80.5, "ПРОКР.", h_mm=2.70, w_mm=15.8)
    end()

    # --- Toggle 1752: Air Bleed (ОТБОР ВОЗДУХА / ЗАКРЫТ) ---
    group("toggle-1752-bleed")
    u, v, _ = TOGGLES[1752]
    label(u, 86.4, "ОТБОР", h_mm=2.80, w_mm=14.4)
    label(u, 90.8, "ВОЗДУХА", h_mm=2.80, w_mm=20.0)
    label(u, 117.0, "ЗАКРЫТ", h_mm=2.85, w_mm=17.2)
    end()

    # --- Pushbutton 1598: Lamp Test (КОНТРОЛЬ ЛАМП) ---
    group("button-1598-lamptest")
    u, v, _ = LAMP_BTN[1598]
    label(u, 109.8, "КОНТРОЛЬ", h_mm=2.80, w_mm=22.4)
    label(u, 114.2, "ЛАМП", h_mm=2.80, w_mm=12.4)
    end()

    # --- Pushbutton 1754: START (ЗАПУСК) ---
    group("button-1754-start")
    u, v, _, _ = WELLS[1754]
    label(u, 138.2, "ЗАПУСК", h_mm=2.90, w_mm=17.4)
    end()

    # --- Pushbutton 1756: STOP (СТОП) ---
    group("button-1756-stop")
    u, v, _, _ = WELLS[1756]
    # Cleanly centered between 1598 bottom (134.71 mm) and 1756 rim top (143.62 mm)
    label(u, 139.2, "СТОП", h_mm=2.80, w_mm=11.8)
    end()

    # --- Gauge 1758: Oil Temp caption (Т° МАСЛА) ---
    group("gauge-1758-oil-caption")
    u, v, _ = GAUGES[1758]
    temp_caption(u, 180.4, "МАСЛА", total_w=27.5)
    end()

    # --- Gauge 1762: EGT caption (Т° ВЫХОД ГАЗОВ) ---
    group("gauge-1762-egt-caption")
    u, v, _ = GAUGES[1762]
    temp_caption(u, 180.4, "ВЫХОД ГАЗОВ", total_w=47.5)
    end()

    svg.append("</g>")
    svg.append("</svg>")
    return "\n".join(svg)


def rasterize_svg_mask(svg_src: str) -> np.ndarray:
    """Rasterize SVG cleanly into 4096x4096 float32 [0..1] engraving mask."""
    doc = fitz.open(stream=svg_src.encode("utf-8"), filetype="svg")
    pg = doc[0]
    # Supersample 2x for ultra-smooth anti-aliased strokes
    tw = round(W_PX * 2)
    th = round(H_PX * 2)
    pix = pg.get_pixmap(matrix=fitz.Matrix(tw / pg.rect.width, th / pg.rect.height), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    img = img.resize((round(W_PX), round(H_PX)), Image.Resampling.LANCZOS)
    canvas = np.zeros((N, N), dtype=np.float32)
    x0, y0 = round(MARGIN_X), round(MARGIN_Y)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    canvas[y0 : y0 + arr.shape[0], x0 : x0 + arr.shape[1]] = arr
    return canvas


# ---------------------------------------------------------------------------
# 3. PBR Noise, Patina, Hardware Tiles & Well-Rim Strip (exact FE_panel_v095 parity)
# ---------------------------------------------------------------------------
def clip01(a: np.ndarray) -> np.ndarray:
    return np.clip(a, 0.0, 1.0)


def to_u8(a: np.ndarray) -> np.ndarray:
    return np.clip(a + 0.5, 0.0, 255.0).astype(np.uint8)


def resize_bicubic(a: np.ndarray, size_xy: tuple[int, int]) -> np.ndarray:
    """Fast smooth bicubic resize using Pillow float32 image."""
    im = Image.fromarray(a.astype(np.float32), mode="F")
    return np.asarray(im.resize(size_xy, Image.Resampling.BICUBIC), dtype=np.float32)


def rnd_octave(rng: np.random.Generator, cell_px: float, w: int = N, h: int = N) -> np.ndarray:
    if cell_px <= 1.0:
        return rng.standard_normal((h, w), dtype=np.float32)
    gw = max(2, round(w / cell_px))
    gh = max(2, round(h / cell_px))
    a = rng.standard_normal((gh, gw), dtype=np.float32)
    return resize_bicubic(a, (w, h))


def generate_screw_tiles(count: int = 16, tile_size: int = 128) -> dict[str, list[np.ndarray]]:
    """Generate 16 painted/worn slotted screw head tiles matching pbr84.py + metal95.py."""
    r = np.random.default_rng(8566397)
    z, y = np.mgrid[:tile_size, :tile_size].astype(np.float32)
    half = (tile_size - 1) / 2.0
    rad_scale = tile_size * (42.0 / 104.0)
    y = (y - half) / rad_scale
    z = (half - z) / rad_scale
    rad = np.hypot(y, z)
    ang = np.arctan2(z, y)

    # First 8 = gauge corner screws (oil temp + EGT, teal-painted with rim wear);
    # Next 4 = corner panel screws (medium wear);
    # Next 2 = large bottom captive fasteners (heavier worn slot & rim, visible on RA-85663!);
    # Next 2 = center screw + spare
    wear_amounts = [
        0.22, 0.35, 0.28, 0.42, 0.30, 0.48, 0.25, 0.38,
        0.55, 0.62, 0.58, 0.50,
        1.15, 1.25,
        0.72, 0.45,
    ]
    tiles: dict[str, list[np.ndarray]] = {"ALBD": [], "COMP": [], "NORM_DX": []}

    def tnoise(n: int) -> np.ndarray:
        return resize_bicubic(r.standard_normal((n, n), dtype=np.float32), (tile_size, tile_size))

    for a_val in wear_amounts[:count]:
        mid = tnoise(16)
        fine = tnoise(70)
        grain = tnoise(tile_size)
        scuff = tnoise(7) * 0.14 + mid * 0.066 + fine * 0.051 + grain * 0.035
        theta = r.uniform(-math.pi, math.pi)
        rim = np.exp(-((rad - 0.855) / 0.17) ** 2)
        lip = np.exp(-((np.abs(z) - 0.129) / 0.091) ** 2)
        wild = 0.35 * np.cos(ang - theta) + 0.16 * np.sin(ang * 3 + theta)
        wear = clip01((a_val * 0.83 + (0.39 * rim + 0.58 * lip) * (1.0 + wild) + scuff + 0.41 * wild - 0.971) * 6.0 + 0.31)
        patina = clip01((a_val - 0.34 + wild + 0.12 * mid + 0.075 * grain) * 1.5)
        rub = clip01((0.87 * rim + 0.92 * lip) * (0.67 + wild) + 0.10 * fine + 0.11 * mid)
        raw = clip01(wear * (0.82 + 0.13 * patina) + 0.23 * rub)
        slot = clip01((0.098 - np.abs(z)) * 27.0)

        # Apply metal95.py sharpened transition from intact RAL 6033 paint to bare steel
        albd = np.empty((tile_size, tile_size, 3), dtype=np.float32)
        for j, (paint, steel) in enumerate(zip((55.0, 117.0, 112.0), (157.0, 159.0, 153.0))):
            c = paint + mid * 3.1 + fine * 3.2 + grain * 2.0
            c += (steel + 29.0 * rub + 16.0 * patina + grain * 9.0 + mid * 6.0 - c) * raw
            albd[:, :, j] = c * (1.0 - slot) + slot * (34.0 + 7.0 * grain)
        rough = clip01(0.458 - 0.16 * raw - 0.104 * rub * raw + 0.035 * mid + 0.02 * grain + 0.07 * slot)
        metal = clip01(0.043 + 0.945 * raw + 0.21 * slot)
        # Sharpen bare-metal transition exactly like metal95.py
        x_m = clip01((metal - 0.34) / 0.36)
        x_m = x_m * x_m * (3.0 - 2.0 * x_m)
        bare = (albd - 175.0) * 0.61 + np.array([144.0, 151.0, 154.0], dtype=np.float32)
        albd = albd * (1.0 - x_m[:, :, None]) + bare * x_m[:, :, None]
        rough = rough * (1.0 - x_m) + np.clip(rough * 0.70, 34.0 / 255.0, 65.0 / 255.0) * x_m
        metal = x_m
        ao = clip01(1.0 - (62.0 / 255.0) * slot)

        tiles["ALBD"].append(to_u8(albd))
        tiles["COMP"].append(np.stack([to_u8(255.0 * ao), to_u8(255.0 * rough), to_u8(255.0 * metal)], axis=-1))

        h = 0.0013 * fine - 0.013 * wear + 0.00065 * grain
        nx = -ndi.sobel(h, axis=1) * 1.6
        ny = -ndi.sobel(h, axis=0) * 1.6
        nz = 1.0 / np.sqrt(1.0 + nx * nx + ny * ny)
        tiles["NORM_DX"].append(
            np.stack([to_u8(127.5 + 127.5 * q * nz) for q in (nx, ny, np.ones_like(nx))], axis=-1)
        )
    return tiles


def generate_well_strip(w_px: int = 3858, h_px: int = 512) -> dict[str, np.ndarray]:
    """Generate cylindrical finger-well interior strip (RAL 6033 enamel + worn bare-Al chamfer rim at top)."""
    rng = np.random.default_rng(17541756)
    yy, xx = np.mgrid[:h_px, :w_px].astype(np.float32)
    v_norm = yy / float(h_px - 1)  # 0 = front chamfer rim, 1 = deep floor of well
    large = rnd_octave(rng, 200.0, w_px, h_px) * 0.65 + rnd_octave(rng, 60.0, w_px, h_px) * 0.35
    cloud = rnd_octave(rng, 16.0, w_px, h_px) * 0.65 + rnd_octave(rng, 6.0, w_px, h_px) * 0.35
    fine = rnd_octave(rng, 2.4, w_px, h_px)
    dust = rnd_octave(rng, 1.0, w_px, h_px)

    # Worn bare-aluminum chamfer lip concentrated near v_norm = 0..0.16 (with organic chipping!)
    ang = 2.0 * math.pi * (xx / w_px)
    wave = (
        0.35 * np.cos(ang * 2 + 0.7)
        + 0.25 * np.sin(ang * 5 - 1.1)
        + 0.20 * np.cos(ang * 9 + 2.3)
        + 0.15 * np.sin(ang * 17)
    )
    bare = clip01((0.145 + 0.035 * wave + 0.025 * cloud + 0.012 * fine - v_norm) * 18.0)
    # Subtle depth darkening inside well wall (very gentle micro-AO, not baked black shadow)
    albd = np.empty((h_px, w_px, 3), dtype=np.float32)
    for k, (base_c, al_c) in enumerate(zip((71.0, 138.0, 132.0), (168.0, 173.0, 171.0))):
        col = base_c + 2.4 * large + 1.6 * cloud + 1.9 * fine + 1.4 * dust
        metal_col = al_c + 6.0 * cloud + 5.0 * fine + 4.0 * dust
        albd[:, :, k] = col * (1.0 - bare) + metal_col * bare

    rough = clip01(0.468 + 0.021 * large + 0.022 * cloud + 0.027 * fine + 0.016 * dust - 0.18 * bare)
    metal = clip01(0.92 * bare)
    ao = np.full((h_px, w_px), 255, dtype=np.uint8)
    h = 0.0019 * fine + 0.0017 * cloud + 0.00069 * dust - 0.028 * bare
    nx = -ndi.sobel(h, axis=1) * (PX_PER_MM / 8.0)
    ny = -ndi.sobel(h, axis=0) * (PX_PER_MM / 8.0)
    nz = 1.0 / np.sqrt(1.0 + nx * nx + ny * ny)
    return {
        "ALBD": to_u8(albd),
        "COMP": np.stack([ao, to_u8(255.0 * rough), to_u8(255.0 * metal)], axis=-1),
        "NORM_DX": np.stack([to_u8(127.5 + 127.5 * q * nz) for q in (nx, ny, np.ones_like(nx))], axis=-1),
    }


def main() -> None:
    print("1/5 Building GOST stroke SVG...")
    svg_src = build_svg()
    (OUT / "APU_panel_v097.svg").write_text(svg_src, encoding="utf-8")
    print(f"    Saved {OUT / 'APU_panel_v097.svg'} ({svg_src.count('aria-label')} text groups)")

    print("2/5 Rasterizing engraving mask at 2x supersampling...")
    raw_mask = rasterize_svg_mask(svg_src)

    print("3/5 Generating RAL 6033 enamel, patina, rim wear, and engraving fields...")
    rng = np.random.default_rng(85663097)
    # Physical coordinates in mm for every pixel on the 4096x4096 atlas
    u_mm_1d = (np.arange(N, dtype=np.float32) - MARGIN_X) / PX_PER_MM
    v_mm_1d = (np.arange(N, dtype=np.float32) - MARGIN_Y) / PX_PER_MM

    # Multi-scale noise octaves at IDENTICAL physical mm wavelengths to FE_panel_v095
    large = rnd_octave(rng, 240.0) * 0.67 + rnd_octave(rng, 69.0) * 0.33
    cloud = rnd_octave(rng, 16.0) * 0.65 + rnd_octave(rng, 6.0) * 0.35
    fine = rnd_octave(rng, 2.4)
    dust = rnd_octave(rng, 1.0)

    # Local hand patina (oil sheen + subtle grime) matching patina88.py wipe()
    prng = np.random.default_rng(158497)
    oil = np.zeros((N, N), dtype=np.float32)
    soil = np.zeros((N, N), dtype=np.float32)

    def wipe_mm(cx: float, cy: float, rx_mm: float, ry_mm: float, angle_deg: float, strength: float) -> None:
        r_mm = max(rx_mm, ry_mm) * 1.48
        u0 = max(0, int(MARGIN_X + (cx - r_mm) * PX_PER_MM))
        u1 = min(N, int(MARGIN_X + (cx + r_mm) * PX_PER_MM) + 1)
        v0 = max(0, int(MARGIN_Y + (cy - r_mm) * PX_PER_MM))
        v1 = min(N, int(MARGIN_Y + (cy + r_mm) * PX_PER_MM) + 1)
        if u1 <= u0 or v1 <= v0:
            return
        t = math.radians(angle_deg)
        du = u_mm_1d[u0:u1][None, :] - cx
        dv = v_mm_1d[v0:v1][:, None] - cy
        a = du * math.cos(t) + dv * math.sin(t)
        b = -du * math.sin(t) + dv * math.cos(t)
        bend = prng.uniform(-0.42, 0.42)
        b = b + ry_mm * bend * (a / rx_mm) ** 2
        rad = (a / rx_mm) ** 2 + (b / ry_mm) ** 2
        mid = cloud[v0:v1, u0:u1]
        micro = fine[v0:v1, u0:u1]
        env = clip01((1.05 - rad + 0.12 * mid + 0.09 * large[v0:v1, u0:u1]) * 1.15)
        gh = max(2, round((v1 - v0) / 12.0))
        gw = max(2, round((u1 - u0) / 12.0))
        fuzz = resize_bicubic(prng.standard_normal((gh, gw), dtype=np.float32), (u1 - u0, v1 - v0))
        contact = clip01(0.68 + 0.18 * mid + 0.14 * fuzz + 0.12 * micro)
        sheen = env * strength * contact
        grime = env * strength * clip01(0.58 + 0.24 * fuzz - 0.16 * mid + 0.16 * micro)
        oil[v0:v1, u0:u1] = 1.0 - (1.0 - oil[v0:v1, u0:u1]) * (1.0 - clip01(sheen))
        soil[v0:v1, u0:u1] = 1.0 - (1.0 - soil[v0:v1, u0:u1]) * (1.0 - clip01(grime))

    # Finger handling patina around the 3 toggles (heaviest on Main 1748 & Air Bleed 1752)
    for nid, (tx, ty, _) in TOGGLES.items():
        w = {1748: 0.58, 1750: 0.45, 1752: 0.62}[nid]
        ang = prng.uniform(-48, 48)
        sgn = prng.choice((-1, 1))
        wipe_mm(tx + sgn * 4.8, ty + 5.5, 11.5, 7.2, ang, w)
        wipe_mm(tx - sgn * 4.0, ty + 9.0, 9.5, 5.2, ang + 20, w * 0.70)
        wipe_mm(tx + sgn * 3.5, ty - 4.2, 7.0, 5.2, ang - 18, w * 0.62)

    # Finger handling patina around START (1754) & STOP (1756) wells
    for nid, (wx, wy, _, _) in WELLS.items():
        w = 0.74 if nid == 1754 else 0.66
        for _ in range(4):
            a = prng.uniform(0, math.tau)
            wipe_mm(
                wx + 12.5 * math.cos(a),
                wy + 12.5 * math.sin(a),
                prng.uniform(7.5, 12.0),
                prng.uniform(4.0, 6.8),
                math.degrees(a) + 90.0 + prng.uniform(-22, 22),
                prng.uniform(0.32, w),
            )

    # Finger handling patina around Lamp Test pushbutton (1598)
    lx, ly, _ = LAMP_BTN[1598]
    wipe_mm(lx + 4.5, ly + 6.0, 10.5, 7.0, -32, 0.68)
    wipe_mm(lx - 4.0, ly + 4.5, 8.5, 6.0, 26, 0.52)

    # Local bare-aluminum wear halos:
    # 1. Chamfered rims of START & STOP wells (RA-85663 shows bright worn rims around both wells!)
    # 2. Subtle chipped bottom panel lip (v = 191.6..193.3 mm) & top/side micro-edge wear
    bare_al = np.zeros((N, N), dtype=np.float32)
    chip_white = np.zeros((N, N), dtype=np.float32)

    for nid, (wx, wy, r_in, r_rim) in WELLS.items():
        r_box = r_rim + 4.0
        u0 = max(0, int(MARGIN_X + (wx - r_box) * PX_PER_MM))
        u1 = min(N, int(MARGIN_X + (wx + r_box) * PX_PER_MM) + 1)
        v0 = max(0, int(MARGIN_Y + (wy - r_box) * PX_PER_MM))
        v1 = min(N, int(MARGIN_Y + (wy + r_box) * PX_PER_MM) + 1)
        du = u_mm_1d[u0:u1][None, :] - wx
        dv = v_mm_1d[v0:v1][:, None] - wy
        rr = np.hypot(du, dv)
        ang = np.arctan2(dv, du)
        asym = 0.25 * np.cos(ang + (0.6 if nid == 1754 else -1.1)) + 0.18 * np.sin(ang * 3 + 0.4)
        # Rim wear band centered right on the chamfer r = 11.4..12.6 mm, feathered softly outward
        ring = np.exp(-((rr - (r_rim - 0.15)) / 0.85) ** 2)
        c_loc = cloud[v0:v1, u0:u1]
        f_loc = fine[v0:v1, u0:u1]
        rim_wear = clip01((ring * (0.95 + 0.35 * asym) + 0.22 * c_loc + 0.14 * f_loc - 0.32) * 2.4)
        # Keep wear mostly on rim & subtle scuffing just outside
        rim_wear *= clip01(1.0 - np.maximum(rr - (r_rim + 0.9), 0.0) / 1.8)
        bare_al[v0:v1, u0:u1] = np.maximum(bare_al[v0:v1, u0:u1], rim_wear)

    # Bottom horizontal panel lip chipping (confirmed on RA-85663 bottom edge)
    v_panel = v_mm_1d[:, None]
    u_panel = u_mm_1d[None, :]
    in_panel_x = (u_panel >= -1.0) & (u_panel <= W_MM + 1.0)
    dist_bottom = H_MM - v_panel
    dist_left = u_panel
    dist_right = W_MM - u_panel
    dist_top = v_panel
    # Bottom edge: crisp organic bare-metal lip wear along bottom 1.3 mm
    bot_chip = clip01(1.18 - np.maximum(dist_bottom, -0.5) * 0.95 + 0.55 * cloud + 0.28 * fine + 0.12 * dust)
    bot_chip *= clip01(0.72 + 0.36 * large + 0.28 * cloud) * in_panel_x * (v_panel <= H_MM + 1.5)
    bare_al = np.maximum(bare_al, bot_chip * 0.88)

    # Subtle white primer micro-edge wear on left/right/bottom perimeters (matches pbr84.py edge88)
    dist_edge = np.minimum(np.minimum(dist_left, dist_right), np.minimum(dist_top, dist_bottom))
    edge_wear = clip01(0.85 - np.maximum(dist_edge, -0.5) * 1.45 + 0.45 * cloud + 0.20 * fine)
    edge_wear *= clip01(0.65 + 0.30 * large + 0.20 * cloud) * (dist_edge >= -1.0) * (dist_top > 3.5)
    chip_white = np.maximum(chip_white, edge_wear * 0.55)

    # Subtle toggle bore edge scuffing (tiny bright primer/metal specks on toggle cutout lip)
    for nid, (tx, ty, tr) in TOGGLES.items():
        r_box = tr + 3.0
        u0 = max(0, int(MARGIN_X + (tx - r_box) * PX_PER_MM))
        u1 = min(N, int(MARGIN_X + (tx + r_box) * PX_PER_MM) + 1)
        v0 = max(0, int(MARGIN_Y + (ty - r_box) * PX_PER_MM))
        v1 = min(N, int(MARGIN_Y + (ty + r_box) * PX_PER_MM) + 1)
        rr = np.hypot(u_mm_1d[u0:u1][None, :] - tx, v_mm_1d[v0:v1][:, None] - ty)
        t_lip = np.exp(-((rr - (tr + 0.35)) / 0.65) ** 2)
        sc = clip01((t_lip * 0.85 + 0.30 * cloud[v0:v1, u0:u1] + 0.18 * fine[v0:v1, u0:u1] - 0.55) * 2.2)
        bare_al[v0:v1, u0:u1] = np.maximum(bare_al[v0:v1, u0:u1], sc * 0.55)

    # Engraving cutter profile (EXACT pbr84.py formula!)
    cut = clip01(ndi.gaussian_filter(raw_mask, 0.96) * 1.22 - 0.10)
    engraved = clip01(
        ndi.gaussian_filter(raw_mask, 0.77) * 1.24
        - 0.13
        + (0.06 * cloud + 0.035 * fine + 0.015 * dust) * clip01(1.0 - np.abs(raw_mask - 0.5) * 1.85)
    )
    loss = chip_white
    white_mask = np.maximum(engraved, loss)

    # Subtle irregular aging tint inside white engraving cuts (exact panel89.py!)
    age_rng = np.random.default_rng(85663897)
    age_noise = resize_bicubic(age_rng.standard_normal((650, 650), dtype=np.float32), (N, N))
    age_fine = age_rng.standard_normal((N, N), dtype=np.float32)
    cut_tint = np.clip(0.019 + 0.022 * age_noise + 0.013 * age_fine, 0.0, 0.085) * raw_mask
    del age_noise, age_fine

    # --- ALBD (sRGB) ---
    # Exact RAL 6033 enamel (71, 138, 132) and engraving white (234, 231, 214) from FE_panel_v095
    albd = np.empty((N, N, 3), dtype=np.uint8)
    for k, (base_c, white_c, bare_c, soil_w, tint_w) in enumerate(
        zip(
            (71.0, 138.0, 132.0),
            (234.0, 231.0, 214.0),
            (164.0, 169.0, 167.0),
            (0.18, 0.235, 0.258),
            (0.85, 1.00, 1.28),  # panel89.py BGR (1.28,1,0.85) -> RGB (0.85,1,1.28)
        )
    ):
        col = base_c + 2.55 * large + 1.60 * cloud + 1.96 * fine + 1.47 * dust
        stock = white_c + 2.60 * large + 2.00 * cloud + 3.10 * fine + 2.70 * dust
        col += (stock - col) * white_mask
        # Patina oil/soil darkening (patina88.py)
        col *= 1.0 - (0.077 * oil + soil_w * soil) * (1.0 - 0.51 * white_mask)
        # Bare aluminum wear on well rims & bottom lip
        metal_col = bare_c + 5.0 * cloud + 4.5 * fine + 3.5 * dust
        col += (metal_col - col) * bare_al
        # Subtle aging warmth inside engraved strokes (panel89.py)
        col *= 1.0 - tint_w * cut_tint
        albd[:, :, k] = to_u8(col)

    # --- COMP (R=AO, G=Roughness, B=Metallic) ---
    rough = (
        0.468
        + 0.021 * large
        + 0.022 * cloud
        + 0.027 * fine
        + 0.016 * dust
        + 0.081 * cut
        + 0.021 * chip_white
        - 0.163 * oil
        + 0.033 * soil
    )
    # Bare aluminum is smoother/brighter metal
    rough = rough * (1.0 - bare_al) + np.clip(0.27 + 0.03 * cloud + 0.02 * fine, 0.18, 0.38) * bare_al
    metallic = clip01(0.90 * bare_al)

    # Height in mm (EXACT pbr84.py formula: 0.075 mm engraving recess, subtle orange peel!)
    height = (
        0.0019 * fine
        + 0.0017 * cloud
        + 0.00069 * dust
        - 0.075 * np.maximum(cut, loss)
        - 0.028 * bare_al
    )
    # Edge chamfer roll-off at panel boundary (matches pbr84.py line 148)
    edge_roll = clip01(1.0 - np.maximum(dist_edge, 0.0) / 0.63) ** 2 * (dist_edge >= -0.5)
    height -= 0.155 * edge_roll

    # Micro-AO from height + subtle hardware seat contact AO (panel89.py style)
    h_blur = ndi.gaussian_filter(height, 3.0)
    ao = clip01(1.0 - 2.8 * np.maximum(h_blur - height, 0.0))

    def apply_circle_seat_ao(cx: float, cy: float, r_mm: float, strength: float = 0.22) -> None:
        pad = r_mm + 4.5
        u0 = max(0, int(MARGIN_X + (cx - pad) * PX_PER_MM))
        u1 = min(N, int(MARGIN_X + (cx + pad) * PX_PER_MM) + 1)
        v0 = max(0, int(MARGIN_Y + (cy - pad) * PX_PER_MM))
        v1 = min(N, int(MARGIN_Y + (cy + pad) * PX_PER_MM) + 1)
        gap = np.hypot(u_mm_1d[u0:u1][None, :] - cx, v_mm_1d[v0:v1][:, None] - cy) - r_mm
        falloff = 0.60 if r_mm < 10.0 else 1.05
        seat = np.exp(-np.maximum(gap, 0.0) / falloff) * clip01(1.5 + gap)
        ao[v0:v1, u0:u1] *= 1.0 - strength * seat

    for _, (gx, gy, gr) in GAUGES.items():
        apply_circle_seat_ao(gx, gy, gr, 0.22)
    for _, (tx, ty, tr) in TOGGLES.items():
        apply_circle_seat_ao(tx, ty, tr, 0.18)
    for _, (bx, by, br) in LAMP_BTN.items():
        apply_circle_seat_ao(bx, by, br, 0.20)
    for _, (wx, wy, _, wr) in WELLS.items():
        apply_circle_seat_ao(wx, wy, wr, 0.16)

    # Annunciator stack perimeter contact AO
    au0 = ANNUNC_BOX["u_center"] - ANNUNC_BOX["w_mm"] / 2.0
    au1 = ANNUNC_BOX["u_center"] + ANNUNC_BOX["w_mm"] / 2.0
    av0 = ANNUNC_BOX["v_center"] - ANNUNC_BOX["h_mm"] / 2.0
    av1 = ANNUNC_BOX["v_center"] + ANNUNC_BOX["h_mm"] / 2.0
    pu0 = max(0, int(MARGIN_X + (au0 - 5.0) * PX_PER_MM))
    pu1 = min(N, int(MARGIN_X + (au1 + 5.0) * PX_PER_MM) + 1)
    pv0 = max(0, int(MARGIN_Y + (av0 - 5.0) * PX_PER_MM))
    pv1 = min(N, int(MARGIN_Y + (av1 + 5.0) * PX_PER_MM) + 1)
    dx_b = np.maximum(0.0, np.maximum(au0 - u_mm_1d[pu0:pu1][None, :], u_mm_1d[pu0:pu1][None, :] - au1))
    dy_b = np.maximum(0.0, np.maximum(av0 - v_mm_1d[pv0:pv1][:, None], v_mm_1d[pv0:pv1][:, None] - av1))
    gap_b = np.hypot(dx_b, dy_b)
    ao[pv0:pv1, pu0:pu1] *= 1.0 - 0.24 * np.exp(-gap_b / 1.1)

    comp = np.stack([to_u8(255.0 * ao), to_u8(255.0 * clip01(rough)), to_u8(255.0 * metallic)], axis=-1)

    # --- NORM_DX (DirectX tangent-space, +v down, exact pbr84.py scaling) ---
    nx = -ndi.sobel(height, axis=1) * (PX_PER_MM / 8.0)
    ny = -ndi.sobel(height, axis=0) * (PX_PER_MM / 8.0)
    nz = 1.0 / np.sqrt(1.0 + nx * nx + ny * ny)
    norm_dx = np.stack(
        [to_u8(127.5 + 127.5 * nx * nz), to_u8(127.5 + 127.5 * ny * nz), to_u8(127.5 + 127.5 * nz)],
        axis=-1,
    )

    print("    Faceplate stats:")
    sat = rough[100:2700, 100:3800]
    oil_m = oil[100:2700, 100:3800]
    print("      ALBD untouched median RGB:", np.median(albd[100:2700, 100:3800][oil_m < 0.035], axis=0).tolist())
    print("      COMP satin roughness q10/50/90:", np.round(np.quantile(sat[oil_m < 0.035], [0.1, 0.5, 0.9]), 3).tolist())
    print("      COMP touched roughness q10/50/90:", np.round(np.quantile(sat[oil_m > 0.35], [0.1, 0.5, 0.9]), 3).tolist())

    # --- 4. Pack 16 slotted screw tiles & button-well interior strip into spare bottom region ---
    print("4/5 Packing 16 screw-head tiles and recessed button-well strip into spare atlas zone...")
    screws = generate_screw_tiles(16, 128)
    screw_uv_specs = []
    sx_start, sy_start = 48, 2900
    stride_x, stride_y = 148, 148  # 128 px tile + 20 px guard band
    for idx in range(16):
        col_i = idx % 8
        row_i = idx // 8
        tx0 = sx_start + col_i * stride_x
        ty0 = sy_start + row_i * stride_y
        for tag, arr in [("ALBD", albd), ("COMP", comp), ("NORM_DX", norm_dx)]:
            tile = screws[tag][idx]
            arr[ty0 : ty0 + 128, tx0 : tx0 + 128] = tile
            # Edge-extend 8 px guard band
            arr[ty0 - 8 : ty0, tx0 : tx0 + 128] = tile[0:1, :]
            arr[ty0 + 128 : ty0 + 136, tx0 : tx0 + 128] = tile[-1:, :]
            arr[ty0 - 8 : ty0 + 136, tx0 - 8 : tx0] = arr[ty0 - 8 : ty0 + 136, tx0 : tx0 + 1]
            arr[ty0 - 8 : ty0 + 136, tx0 + 128 : tx0 + 136] = arr[ty0 - 8 : ty0 + 136, tx0 + 127 : tx0 + 128]
        cx_px = tx0 + 63.5
        cy_px = ty0 + 63.5
        r_px = 128.0 * (42.0 / 104.0)
        screw_uv_specs.append(
            {
                "index": idx,
                "center_px": [cx_px, cy_px],
                "radius_px": round(r_px, 3),
                "center_uv_blender": [round(cx_px / N, 6), round(1.0 - cy_px / N, 6)],
                "radius_uv": round(r_px / N, 6),
            }
        )

    # Button-well cylindrical wall + bare-aluminum rim strip (y = 3260..3772, x = 40..3898)
    wy0, wx0, ww, wh = 3260, 40, 3858, 512
    well_strip = generate_well_strip(ww, wh)
    for tag, arr in [("ALBD", albd), ("COMP", comp), ("NORM_DX", norm_dx)]:
        s_img = well_strip[tag]
        arr[wy0 : wy0 + wh, wx0 : wx0 + ww] = s_img
        arr[wy0 - 12 : wy0, wx0 : wx0 + ww] = s_img[0:1, :]
        arr[wy0 + wh : wy0 + wh + 12, wx0 : wx0 + ww] = s_img[-1:, :]
        arr[wy0 - 12 : wy0 + wh + 12, wx0 - 12 : wx0] = arr[wy0 - 12 : wy0 + wh + 12, wx0 : wx0 + 1]
        arr[wy0 - 12 : wy0 + wh + 12, wx0 + ww : wx0 + ww + 12] = arr[wy0 - 12 : wy0 + wh + 12, wx0 + ww - 1 : wx0 + ww]

    # Save 4K PNGs
    print("5/5 Saving 4K PBR maps, UV mapping JSON, and QA layout overlay...")
    for tag, arr in [("ALBD", albd), ("COMP", comp), ("NORM_DX", norm_dx)]:
        p = OUT / f"APU_panel_v097_{tag}.png"
        Image.fromarray(arr).save(p, compress_level=2)
        print(f"    Saved {p} {arr.shape}")

    # Save exact UV mapping JSON for @blender-lead
    uv_spec = {
        "version": "v097",
        "textures": {
            "ALBD": "outputs/APU_panel_v097_ALBD.png",
            "COMP": "outputs/APU_panel_v097_COMP.png",
            "NORM_DX": "outputs/APU_panel_v097_NORM_DX.png",
            "SVG": "outputs/APU_panel_v097.svg",
        },
        "resolution": [N, N],
        "uv_layer_name": "APU_Panel",
        "panel_frame_fe_mm": PANEL_FRAME,
        "faceplate_projection": {
            "px_per_mm": PX_PER_MM,
            "margin_px": [MARGIN_X, MARGIN_Y],
            "pixel_box_top_left": [MARGIN_X, MARGIN_Y, MARGIN_X + W_PX, MARGIN_Y + H_PX],
            "formula_blender_uv": {
                "U": f"({MARGIN_X} + u_mm * {PX_PER_MM}) / {N}",
                "V": f"1.0 - ({MARGIN_Y} + v_mm * {PX_PER_MM}) / {N}",
            },
            "u_scale": PX_PER_MM / N,
            "u_offset": MARGIN_X / N,
            "v_scale": -PX_PER_MM / N,
            "v_offset": 1.0 - MARGIN_Y / N,
            "uv_bounds_blender": {
                "u_min": round(MARGIN_X / N, 6),
                "u_max": round((MARGIN_X + W_PX) / N, 6),
                "v_min": round(1.0 - (MARGIN_Y + H_PX) / N, 6),
                "v_max": round(1.0 - MARGIN_Y / N, 6),
            },
        },
        "hardware_screw_tiles": {
            "count": 16,
            "tile_size_px": 128,
            "role_hint": "0..3 oil-temp, 4..7 egt, 8..11 corners, 12..13 large bottom fasteners, 14 center, 15 spare",
            "tiles": screw_uv_specs,
        },
        "button_well_wall_strip": {
            "pixel_box_top_left": [wx0, wy0, wx0 + ww, wy0 + wh],
            "uv_bounds_blender": {
                "u_min": round(wx0 / N, 6),
                "u_max": round((wx0 + ww) / N, 6),
                "v_top_rim": round(1.0 - wy0 / N, 6),
                "v_bottom_floor": round(1.0 - (wy0 + wh) / N, 6),
            },
            "notes": "v_top_rim (top edge) has worn bare-aluminum chamfer lip; lower 85% is RAL 6033 satin enamel",
        },
        "normal_convention": "DirectX (+v down; invert G channel in Blender shader identical to FE84_Panel)",
        "comp_channels": {"R": "Ambient Occlusion", "G": "Roughness", "B": "Metallic"},
    }
    (WORK / "apu97_panel_uv.json").write_text(json.dumps(uv_spec, indent=2), encoding="utf-8")
    print(f"    Saved {WORK / 'apu97_panel_uv.json'}")

    # Generate visual QA overlay (downscaled faceplate crop + magenta cutout guides)
    crop = Image.fromarray(albd[0:2860, 0:3940]).resize((1313, 953), Image.Resampling.LANCZOS)
    dr = ImageDraw.Draw(crop)
    sc = 1313.0 / 3940.0

    def p2d(u_m: float, v_m: float) -> tuple[float, float]:
        return ((MARGIN_X + u_m * PX_PER_MM) * sc, (MARGIN_Y + v_m * PX_PER_MM) * sc)

    # Panel border
    x0, y0 = p2d(0, 0)
    x1, y1 = p2d(W_MM, H_MM)
    dr.rectangle([x0, y0, x1, y1], outline=(255, 255, 0), width=2)
    # Gauges
    for nid, (gx, gy, gr) in GAUGES.items():
        cx, cy = p2d(gx, gy)
        r = gr * PX_PER_MM * sc
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 60, 200), width=2)
    # Toggles
    for nid, (tx, ty, tr) in TOGGLES.items():
        cx, cy = p2d(tx, ty)
        r = tr * PX_PER_MM * sc
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 180, 40), width=2)
    # Lamp button
    for nid, (bx, by, br) in LAMP_BTN.items():
        cx, cy = p2d(bx, by)
        r = br * PX_PER_MM * sc
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(80, 220, 255), width=2)
    # Wells
    for nid, (wx, wy, r_in, r_rim) in WELLS.items():
        cx, cy = p2d(wx, wy)
        for rr, col in [(r_in, (255, 90, 90)), (r_rim, (255, 220, 90))]:
            r = rr * PX_PER_MM * sc
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=2)
    # Annunciator stack
    ax0, ay0 = p2d(au0, av0)
    ax1, ay1 = p2d(au1, av1)
    dr.rectangle([ax0, ay0, ax1, ay1], outline=(255, 80, 80), width=2)

    crop.save(WORK / "apu97_panel_layout_check.png")
    # Also save 1024px preview of full 4096 atlas (ALBD, COMP, NORM_DX side by side)
    strip = Image.new("RGB", (1536, 512))
    for i, arr in enumerate([albd, comp, norm_dx]):
        strip.paste(Image.fromarray(arr).resize((512, 512), Image.Resampling.LANCZOS), (i * 512, 0))
    strip.save(WORK / "apu97_panel_pbr_triptych.png")
    print(f"    Saved QA previews to {WORK / 'apu97_panel_layout_check.png'} and apu97_panel_pbr_triptych.png")


if __name__ == "__main__":
    main()
