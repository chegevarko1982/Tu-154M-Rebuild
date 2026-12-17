"""Generate side-by-side A/B comparison JPEGs for v099 macro-verified optical APU LIT annunciators."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path.cwd()
WORK = REPO / 'work'
OUT = REPO / 'outputs'

def load_font(size):
    for fp in [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()

def stitch(left_path: Path, right_path: Path, left_lbl: str, right_lbl: str, out_path: Path):
    im_l = Image.open(left_path).convert('RGB')
    im_r = Image.open(right_path).convert('RGB')
    if im_r.size != im_l.size:
        im_r = im_r.resize(im_l.size, Image.Resampling.LANCZOS)
    w, h = im_l.size
    bar = 44; gap = 6
    canvas = Image.new('RGB', (w * 2 + gap, h + bar), (24, 28, 30))
    canvas.paste(im_l, (0, bar))
    canvas.paste(im_r, (w + gap, bar))
    draw = ImageDraw.Draw(canvas)
    font = load_font(22)
    draw.text((16, 9), left_lbl, fill=(235, 240, 240), font=font)
    draw.text((w + gap + 16, 9), right_lbl, fill=(140, 245, 200), font=font)
    canvas.save(out_path, quality=93, optimize=True)
    print(f"SAVED A/B: {out_path} ({canvas.size[0]}x{canvas.size[1]})")

stitch(WORK / 'apu98_after_lamps_lit.png', WORK / 'apu99_after_lamps_lit.png',
       'v098 (Backlit Blocks)', 'v099 (Optical Macro LIT)', OUT / 'APU_lamps_lit_v099_AB.jpg')
stitch(WORK / 'apu97_before_lamps_lit.png', WORK / 'apu99_after_lamps_lit.png',
       'v096 (RC-39)', 'v099 (APU Rebuild + Optical LIT)', OUT / 'APU_lamps_lit_v096_v099_AB.jpg')
