"""Lay out unretouched Cycles before/after A/B comparison JPEGs for v097 APU panel rebuild."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)


def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


def make_ab(tag: str, out_stem: str, subtitle: str) -> Path:
    before = Image.open(WORK / f"apu97_before_{tag}.png").convert("RGB")
    after = Image.open(WORK / f"apu97_after_{tag}.png").convert("RGB")
    assert before.size == after.size, (tag, before.size, after.size)

    w, h = before.size
    pad = 20
    gap = 14
    top_h = 84
    bot_h = 38
    canvas_w = pad * 2 + w * 2 + gap
    canvas_h = top_h + h + bot_h

    board = Image.new("RGB", (canvas_w, canvas_h), "#101a1d")
    dr = ImageDraw.Draw(board)

    # Column headers
    f_col = get_font(24, bold=True)
    f_sub = get_font(19, bold=False)
    f_foot = get_font(17, bold=False)

    dr.text((pad, 16), "v096 (RC-39)", font=f_col, fill="#e6f4f3")
    dr.text((pad + w + gap, 16), "v097 (APU Rebuild)", font=f_col, fill="#e6f4f3")
    dr.text((pad, 50), subtitle, font=f_sub, fill="#9fbbc0")

    board.paste(before, (pad, top_h))
    board.paste(after, (pad + w + gap, top_h))

    dr.text(
        (pad, top_h + h + 9),
        "Ту-154М   /   Панель запуска ВСУ   •   Blender Cycles   /   Одинаковые камера, свет и экспозиция",
        font=f_foot,
        fill="#9fbbc0",
    )

    dest = OUT / f"{out_stem}.jpg"
    board.save(dest, quality=96, subsampling=0)
    print(f"Saved {dest} ({board.size[0]}x{board.size[1]})")
    return dest


VIEWS = [
    ("seat", "APU_seat_v097_AB", "Вид с места бортинженера  —  стык с электропанелью и общий силуэт"),
    ("panel", "APU_panel_v097_AB", "Общий фронтальный план  —  эмаль RAL 6033, гравировка RA-85663, приборы и органы управления"),
    ("gauges", "APU_gauges_v097_AB", "Приборы ВСУ  —  ИТЭ-1 (1% шаг), ТУЭ-48 (маска и корректор), ТВГ-1 (колпачок), оптика и стрелки"),
    ("controls", "APU_controls_v097_AB", "Органы управления  —  тумблеры ППГ-15К и углублённые защитные колодцы ЗАПУСК / СТОП"),
    ("lamps", "APU_lamps_v097_AB", "Табло ВСУ  —  5 сдвоенных корпусов ТС-5М со шлицевыми винтами и калиброванные линзы (выкл.)"),
    ("rake", "APU_rake_v097_AB", "Косой свет  —  рельеф гравировки, матовая эмаль ЭП-140, фаски и блики оптики"),
    ("lamps_lit", "APU_lamps_lit_v097_AB", "Имитация ночной проверки ламп в Blender  —  штатные привязки LIT RC-39 сохранены"),
]


def main() -> None:
    for tag, stem, sub in VIEWS:
        make_ab(tag, stem, sub)


if __name__ == "__main__":
    main()
