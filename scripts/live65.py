import bpy,traceback
from pathlib import Path
bpy.context.preferences.view.show_splash=False
def check():
 try:
  w=bpy.context.window_manager.windows[0]
  a=next(a for a in w.screen.areas if a.type=='VIEW_3D')
  r=next(r for r in a.regions if r.type=='WINDOW')
  with bpy.context.temp_override(window=w,area=a,region=r):
   print(w.screen.name,a.spaces.active.shading.type,flush=True)
   bpy.ops.screen.screenshot_area(filepath=str(Path.cwd()/'work'/'Live65.png'))
 except:traceback.print_exc()
 bpy.ops.wm.quit_blender()
bpy.app.timers.register(check,first_interval=5)









