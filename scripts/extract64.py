"""Run with v063 from project root to extract the donor LIT map."""
import bpy
from pathlib import Path
src=bpy.data.images['cockpit_eng_lamps_M_RUS_LIT.png']
assert src.packed_file and tuple(src.size)==(4096,4096)
out=Path('work')/src.name
if out.exists():assert out.read_bytes()==src.packed_file.data
else:out.write_bytes(src.packed_file.data)
