"""Render all 7 matched 'after' Cycles views of Tu154M_FE_v097.blend (CPU -t 2).
Uses IDENTICAL cameras, lens, AgX exposure=-0.25, lighting rig, and samples as baseline apu97_before_*.png.
Poses the 3 APU toggles to realistic operating positions (OFF/DOWN) in memory ONLY (never saves .blend)
so rebuilt toggle levers are clearly visible protruding from sockets.
Copies all renders to work/apu97_after_*.png AND optionally copies to a target folder passed via --copy-to <dir>.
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

tag = 'after'
if '--tag' in sys.argv:
    tag = sys.argv[sys.argv.index('--tag') + 1]

s = bpy.context.scene
d = {o.get('node_id'): o for o in s.objects if o.get('node_id') is not None}

# Pose 3 APU toggles to clean operating OFF/DOWN positions in memory ONLY (matching RA-85663 / realistic flight deck!)
# Note: raw v096 pose had 1748/1750 at L=-2 (160 deg, pointing backward into panel) and 1752 at L=-2 (-80 deg).
# Applying +160 deg to 1748/1750 sets them to L=0 (DOWN = ВЫКЛ. / ХОЛ. ПРОКР., -40 deg from normal).
# Applying +40 deg to 1752 sets it to L=-1 (DOWN = ЗАКРЫТ, -40 deg from normal).
for nid, delta_deg in [(1748, 160.0), (1750, 160.0), (1752, 40.0)]:
    par = d[nid].parent
    R0 = par.rotation_euler.to_quaternion() if par.rotation_mode != 'QUATERNION' else par.rotation_quaternion.copy()
    par.rotation_mode = 'QUATERNION'
    par.rotation_quaternion = R0 @ Quaternion((0.0, 0.0, 1.0), math.radians(delta_deg))
bpy.context.view_layer.update()

# Identical Cycles CPU -t 2 settings to baseline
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

# EXACT same normal & camera framing as render_apu_baseline.py
avg_n = Vector((0.9842, -0.0001, 0.1772)).normalized()

def shot(label, cx_mm, cy_mm, cz_mm, width_mm, w, h, ang_y=0.0, ang_z=0.0):
    r.resolution_x, r.resolution_y = w, h
    c = Vector((cx_mm * 0.001, cy_mm * 0.001, cz_mm * 0.001))
    dist = width_mm * 0.0015
    up_hint = Vector((0, 0, 1))
    right = avg_n.cross(up_hint).normalized()
    up = right.cross(avg_n).normalized()
    cam.location = c + (avg_n * dist) + (right * (ang_y * dist)) + (up * (ang_z * dist))
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 54.0 * min(1.0, w / h)
    out = WORK / f"apu97_{tag}_{label}.png"
    r.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {out.name} ({w}x{h})", flush=True)
    return out

rendered = []

# 1. Established FE Seat Camera
eye = Vector((0.79 + 1.610 * 0.3048 - 0.478, 18.205 - 63.592 * 0.3048 + 1.194, 2.4 * 0.3048 + 0.028 - 0.84))
target_seat = Vector((-0.062, -0.458, -0.395))
cam.location = eye
cam.rotation_euler = (target_seat - eye).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 78.0
r.resolution_x, r.resolution_y = 920, 1080
out_seat = WORK / f"apu97_{tag}_seat.png"
r.filepath = str(out_seat)
bpy.ops.render.render(write_still=True)
print(f"RENDERED: {out_seat.name}", flush=True)
rendered.append(out_seat)

# 2. Straight-on APU Panel Overview
rendered.append(shot("panel", -62.0, -458.0, -418.0, 260.0, 1120, 880, ang_y=0.05, ang_z=0.02))

# 3. Close-up: 3 APU Gauges
rendered.append(shot("gauges", -58.0, -415.0, -422.0, 155.0, 920, 820, ang_y=-0.22, ang_z=0.08))

# 4. Close-up: 3 Toggles + 3 Pushbuttons
rendered.append(shot("controls", -60.0, -536.0, -432.0, 145.0, 860, 900, ang_y=0.34, ang_z=0.10))

# 5. Close-up: 10 Annunciators + 5 ТС-5М Modules (OFF/Daylight)
rendered.append(shot("lamps", -63.0, -486.0, -382.0, 108.0, 820, 820, ang_y=0.22, ang_z=0.06))

# Save lighting state before grazing & night shots
light = bpy.data.objects['Window']
orig_loc = light.location.copy()
orig_rot = light.rotation_euler.copy()
orig_size = light.data.size
orig_size_y = light.data.size_y
bg = s.world.node_tree.nodes.get('Background')

# 6. Grazing / Raking Light Shot
bg.inputs[1].default_value = 0.15
light.data.shape = 'RECTANGLE'
light.data.size = 0.11
light.data.size_y = 0.072
light.data.energy = 3.0
rake_target = Vector((-0.062, -0.458, -0.418))
light.location = rake_target + Vector((0.12, -0.22, 0.05))
light.rotation_euler = (rake_target - light.location).to_track_quat('-Z', 'Y').to_euler()
rendered.append(shot("rake", -62.0, -458.0, -418.0, 230.0, 1080, 760, ang_y=0.62, ang_z=0.10))

# 7. Night / Lit Annunciators Shot (simulated night light)
light.location = orig_loc
light.rotation_euler = orig_rot
light.data.size = orig_size
light.data.size_y = orig_size_y
light.data.energy = 1.6
light.data.color = (1.0, 0.72, 0.44)
bg.inputs[1].default_value = 0.028
for nid in range(2172, 2182):
    bs = d[nid].active_material.node_tree.nodes['Principled BSDF']
    if not bs.inputs['Emission Strength'].is_linked:
        bs.inputs['Emission Strength'].default_value = 0.6
rendered.append(shot("lamps_lit", -62.0, -458.0, -418.0, 250.0, 1040, 820, ang_y=0.12, ang_z=0.04))

if copy_dir is not None:
    for p in rendered:
        shutil.copy2(p, copy_dir / p.name)
    print(f"COPIED {len(rendered)} RENDERS TO {copy_dir}")
print("ALL AFTER RENDERS COMPLETE.")
