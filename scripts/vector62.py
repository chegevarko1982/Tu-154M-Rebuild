"""Print unit labels in previously unused atlas tiles. Other tiles stay pixel-identical."""
from pathlib import Path
from PIL import Image
import pymupdf as fitz
out=Path('outputs')
image=Image.open(out/'FE_scales61.png').convert('RGB')
for j,(label,d,width) in enumerate([
 ('Hz','M-51 -33 V34 M-2 -33 V34 M-51 -1 H-2 M10 -10 H49 L10 32 H50',6.5),
 ('A','M-26 34 L-10 -31 Q-9 -34 -6 -34 H19 L24 34 M-18 7 H21',10.6),
 ('V','M-23 -34 L0 33 L23 -34',10.2)]):
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="-110 -110 220 220"><rect x="-110" y="-110" width="220" height="220" fill="#101114"/><path d="{d}" fill="none" stroke="#e6e5db" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/></svg>'
 (out/f'FE_{label}_v062.svg').write_text(svg)
 doc=fitz.open(stream=svg.encode(),filetype='svg');pg=doc[0]
 pix=pg.get_pixmap(matrix=fitz.Matrix(1536/pg.rect.width,1536/pg.rect.height),alpha=False)
 tile=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).resize((512,512),Image.Resampling.LANCZOS)
 image.paste(tile,(512*(j+1),512))
image.save(out/'FE_scales62.png')
