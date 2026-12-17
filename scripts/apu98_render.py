"""Targeted Cycles renders for Tu154M_FE_v098.blend (CPU -t 2, matched to v097 lighting/cameras).
Renders:
  1. work/apu98_after_lamps_lit.png       (exact matched night panel view vs v097/v096)
  2. work/apu98_after_lamps_lit_close.png (macro close-up of the 10 lit RA-85663 annunciators)
  3. work/apu98_after_seat_lit.png        (FE seat simulated dusk/night view with 10 lit annunciators)
Never saves .blend. Copies all 3 renders to --copy-to <dir>.
"""
from pathlib import Path
import bpy, math, sys, shutil
from mathutils import Vector, Quaternion

REPO = Path.cwd()
WORK = REPO / 'work'
WORK.mkdir(parents=True, exist_ok=True)

copy_dir = None
if '--copy-to' in sys.argv:
    copy_dir = Path(sys.argv[sys.argv.index('--copy-to') + 1])
    copy_dir.mkdir(parents=True, exist_ok=True)

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}

# Pose 3 APU toggles to operating OFF/DOWN positions in memory only (matching v097 renders)
for nid, delta_deg in [(1748, 160.0), (1750, 160.0), (1752, 40.0)]:
    par = d[nid].parent
    R0 = par.rotation_euler.to_quaternion() if par.rotation_mode != 'QUATERNION' else par.rotation_quaternion.copy()
    par.rotation_mode = 'QUATERNION'
    par.rotation_quaternion = R0 @ Quaternion((0.0, 0.0, 1.0), math.radians(delta_deg))
bpy.context.view_layer.update()

r = s.render
r.engine = 'CYCLES'
s.cycles.device = 'CPU'
r.threads_mode = 'FIXED'
r.threads = 2
r.resolution_percentage = 100
r.use_border = False
r.image_settings.file_format = 'PNG'
s.cycles.samples = 10
s.cycles.seed = 39
s.cycles.use_adaptive_sampling = False
s.cycles.max_bounces = 2
s.cycles.transparent_max_bounces = 5
s.cycles.use_denoising = True

cam = s.camera
cam.data.type = 'PERSP'
cam.data.clip_start = 0.001

# Simulated night/warm light matching v097 lamps_lit exactly
light = bpy.data.objects['Window']
light.data.energy = 1.6
light.data.color = (1.0, 0.72, 0.44)
s.world.node_tree.nodes.get('Background').inputs[1].default_value = 0.028

# Activate all 10 annunciators in memory only (0.85 matches vivid backlit incandescent glow under AgX exposure=-0.25)
for nid in range(2172, 2182):
    bs = d[nid].active_material.node_tree.nodes['Principled BSDF']
    if not bs.inputs['Emission Strength'].is_linked:
        bs.inputs['Emission Strength'].default_value = 0.85

avg_n = Vector((0.9842, -0.0001, 0.1772)).normalized()

def shot(name, cx_mm, cy_mm, cz_mm, width_mm, w, h, ang_y=0.0, ang_z=0.0):
    r.resolution_x, r.resolution_y = w, h
    c = Vector((cx_mm * 0.001, cy_mm * 0.001, cz_mm * 0.001))
    dist = width_mm * 0.0015
    right = avg_n.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(avg_n).normalized()
    cam.location = c + (avg_n * dist) + (right * (ang_y * dist)) + (up * (ang_z * dist))
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 54.0 * min(1.0, w / h)
    out = WORK / name
    r.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {out.name} ({w}x{h})", flush=True)
    return out

rendered = []
# 1. Matched panel night lit view (identical framing to apu97_before/after_lamps_lit.png)
rendered.append(shot("apu98_after_lamps_lit.png", -62.0, -458.0, -418.0, 250.0, 1040, 820, ang_y=0.12, ang_z=0.04))

# 2. Macro close-up of the 10 lit annunciators (identical framing to apu97_after_lamps.png)
rendered.append(shot("apu98_after_lamps_lit_close.png", -63.0, -486.0, -382.0, 108.0, 820, 820, ang_y=0.22, ang_z=0.06))

# 3. Established FE seat view with lit APU annunciators (dusk/night check at working distance)
eye = Vector((0.79 + 1.610 * 0.3048 - 0.478, 18.205 - 63.592 * 0.3048 + 1.194, 2.4 * 0.3048 + 0.028 - 0.84))
target_seat = Vector((-0.062, -0.458, -0.395))
cam.location = eye
cam.rotation_euler = (target_seat - eye).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 78.0
r.resolution_x, r.resolution_y = 920, 1080
out_seat = WORK / "apu98_after_seat_lit.png"
r.filepath = str(out_seat)
bpy.ops.render.render(write_still=True)
print(f"RENDERED: {out_seat.name}", flush=True)
rendered.append(out_seat)

if copy_dir is not None:
    for p in rendered:
        shutil.copy2(p, copy_dir / p.name)
    print(f"COPIED {len(rendered)} RENDERS TO {copy_dir}")
print("ALL v098 RENDERS COMPLETE.")
