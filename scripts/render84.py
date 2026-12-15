from pathlib import Path
exec(Path("scripts/render74.py").read_text(encoding="utf-8-sig").split("\naim73()")[0].replace("fe74_","fe84_"))
aim73()
def panelshot(name,y,z,width,w,h,ang=0):
 cam.data.type='ORTHO';cam.data.ortho_scale=.001*width*max(1,h/w)
 shot(name,y,z,width,w,h,ang)
cam.data.type='PERSP'
shot('gen',-420,-112,210,1110,424,.08)
if mode!='trial':
 panelshot('panel',-451,-142,284,1330,1800)
 cam.data.type='PERSP'
 cam.location=Vector((.79+1.610*.3048-.478,18.205-63.592*.3048+1.194,2.4*.3048+.028-.84))
 cam.rotation_euler=(Vector((-.069,-.454,-.142))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=78
 r.resolution_x=870;r.resolution_y=1100
 r.filepath=str(Path.cwd()/'work'/f'fe84_{mode}_seat.png')
 bpy.ops.render.render(write_still=True)
 shot('top',-419,17,211,1180,404,.19)
 shot('low',-453,-260,288,1344,711,.13)

