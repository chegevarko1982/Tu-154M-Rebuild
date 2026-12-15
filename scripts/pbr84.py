"""Generate new, neutral-light enamel maps. The reference is not sampled as albedo.
Dimensions are those of the vector design. Heights in mm, roughness perceptual."""
import cv2 as cv,numpy as np,sys,math
from pathlib import Path
out=Path('outputs')
late='v088' in sys.argv
mint=late or 'v087' in sys.argv
ral=mint or 'v086' in sys.argv
tuned=ral or 'v085' in sys.argv
prefix=('FE_panel_v088' if late else 'FE_panel_v087' if mint else 'FE_panel_v086' if ral else 'FE_panel_v085' if tuned else 'FE_panel_v084')+('_trial' if 'trial' in sys.argv else '')
cv.setNumThreads(5)
rng=np.random.default_rng(85663)
N=4096
sx,sy=3920/840,4050/1152
X=(np.arange(N,dtype='f')-23)/sx
Y=((np.arange(N,dtype='f')-23)/sy)[:,None]
def rnd(d):
 a=rng.standard_normal((round(N/d),round(N/d)),dtype=np.float32)
 return cv.resize(a,(N,N),interpolation=cv.INTER_CUBIC) if d!=1 else a
def clip(a):return np.clip(a,0,1)
def byte(a):return np.clip(a+.5,0,255).astype('uint8')
def blur(a,k):return cv.GaussianBlur(a,(0,0),k)
def field(strokes):
 a=np.zeros((N,N),'uint8')
 for w,points in strokes:
  cv.polylines(a,[np.rint(np.array(points)*[sx,sy]+23).astype('i')],False,255,max(1,round(w*4)),cv.LINE_AA)
 return a.astype('f')/255
def spot(a,x,y,w,h,ang=0):
 cv.ellipse(a,(round(x*sx+23),round(y*sy+23)),(round(w*sx),round(h*sy)),ang,0,360,1,-1)
def empty():return np.zeros((N,N),'f')
def hardware():
 # 39 individual 104 px stampings down the right margin, 8 px guard bands.
 # Rims, slot lips and burnished steel share the three sheet textures.
 r=np.random.default_rng(56863)
 z,y=np.mgrid[:104,:104].astype('f')
 y=(y-51.5)/42;z=(51.5-z)/42
 rad=np.hypot(y,z);ang=np.arctan2(z,y)
 original=cv.imread('work/Slot54.png',0)
 preserved=cv.remap(original,128+123.6*y,128-123.6*z,cv.INTER_LINEAR).astype('f')/255
 # V115, frequency, AC current, 36V, DC voltage, DC left/right.
 # Small variations between heads approximate the observed finish, not serial IDs.
 amount=[.18,.08,.2,.13, .92,.27,.39,.42, .48,.1,.36,.91, .72,.26,.27,.68,
         .84,.16,.28,.7, .31,.86,.27,.55, .28,.81,.65,.36,
         1.65,1.28,1.41,.84,.29,.26,.91,1.17,.23,.61,.88]
 tiles={k:[] for k in ('ALBD','COMP','NORM_DX')}
 def tile_noise(n):
  return cv.resize(r.standard_normal((n,n),dtype='f'),(104,104),interpolation=cv.INTER_CUBIC)
 for i,a in enumerate(amount):
  mid=tile_noise(16);fine=tile_noise(70);grain=tile_noise(104)
  scuff=tile_noise(7)*.14+mid*.066+fine*.051+grain*.035
  theta=r.uniform(-math.pi,math.pi)
  rim=np.exp(-((rad-.855)/.17)**2)
  lip=np.exp(-((np.abs(z)-.129)/.091)**2)
  wild=.35*np.cos(ang-theta)+.16*np.sin(ang*3+theta)
  wear=clip((a*.83+(.39*rim+.58*lip)*(1+wild)+scuff+.41*wild-.971)*6+.31)
  if i==0:wear=np.maximum(wear,preserved)
  patina=clip((a-.34+wild+.12*mid+.075*grain)*1.5)
  rub=clip((.87*rim+.92*lip)*(.67+wild)+.10*fine+.11*mid)
  # Upper fasteners have a worn plated face, the rest retain the surrounding paint.
  raw=clip(wear*(.82+.13*patina)+.23*rub)
  slot=clip((.098-abs(z))*27)
  alb=np.empty((104,104,3),'uint8')
  for j,(paint,steel) in enumerate(zip((55,117,112) if mint else (25,115,119) if ral else (17,111,113) if tuned else (26,99,94),(157,159,153))):
   c=paint+mid*3.1+fine*3.2+grain*2
   c+=(steel+29*rub+16*patina+grain*9+mid*6-c)*raw
   alb[:,:,j]=byte(c*(1-slot)+slot*(34+7*grain))
  tiles['ALBD'].append(alb)
  comp=np.stack([byte(255-62*slot),byte(255*clip(.458-.16*raw-.104*rub*raw+.035*mid+.02*grain+.07*slot)),byte(255*clip(.043+.945*raw+.21*slot))],axis=2)
  tiles['COMP'].append(comp)
  h=.0013*fine-.013*wear+.00065*grain
  nx=-cv.Sobel(h,-1,1,0)*1.6;ny=-cv.Sobel(h,-1,0,1)*1.6
  nz=1/np.sqrt(1+nx*nx+ny*ny)
  tiles['NORM_DX'].append(np.stack([byte(127.5+127.5*q*nz) for q in (nx,ny,1)],axis=-1))
 return {k:np.vstack(a) for k,a in tiles.items()}
heads=hardware()
def save(k,a):
 a[20:4076,3976:4080]=heads[k]
 a[:20,3976:4080]=a[20:21,3976:4080];a[4076:,3976:4080]=a[4075:4076,3976:4080]
 a[:,3964:3976]=a[:,3976:3977];a[:,4080:]=a[:,4079:4080]
 f=str(out/(prefix+'_'+k+'.png'))
 assert cv.imwrite(f,a[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,2])
 print(k,a.shape,flush=True)
large=rnd(240)*.67+rnd(69)*.33
cloud=rnd(16)*.65+rnd(6)*.35
fine=rnd(2.4)
dust=rnd(1)
# Local polished tracks around the knobs. Restrict visible paint loss to
# the marks on RA-85663 and the surviving chips visible in RC-39.
rub=empty()
for x,y,w,h in [(129,324,74,68),(320,324,59,61),(512,324,55,53),(702,324,68,65),(130,678,63,59),(311,822,60,58),(444,822,58,56),(580,822,60,55)]:
 spot(rub,x,y,w,h)
rub=clip(blur(cv.resize(rub,(512,512)),6))
rub=cv.resize(rub,(N,N))
arc=field([(9.1,[(164,278),(173,285),(184,303),(188,318),(187,333)]),
 (4.1,[(179,292),(190,309),(192,323)]),(3.1,[(708,270),(719,272),(732,278),(741,288)]),
 (1.9,[(303,373),(326,376),(339,375),(354,370)])])
spot(arc,80,276,14,7,-6)
spot(arc,93,274,9,4,-12)
spot(arc,651,78,4,9,-38)
arc_region=clip(blur(arc,6.1)*2.5)
arc=clip(blur(arc,3.8)*1.18-.14+cloud*.25+fine*.19+dust*.09)
arc*=arc_region
del arc_region
dist=np.minimum(np.minimum(X-7.4,834-X),np.minimum(Y-10,1144-Y))
edge=clip(1.05-np.maximum(dist,-1)*.79+cloud*.65+fine*.32+dust*.15)*clip(.66+.42*large+.37*cloud)
scratches=field([(.58,[(619,28),(639,31),(673,25),(705,28)]),(.42,[(667,22),(690,26)]),
 (.63,[(619,33),(637,35),(649,39)]),(1.2,[(650,66),(655,83),(663,88)]),
 (.65,[(645,65),(654,73),(668,79)]),(.55,[(90,49),(77,22),(73,19)]),
 (.8,[(42,29),(31,53),(34,61)]),(.46,[(145,41),(163,43),(168,48)]),
 (.65,[(24,403),(30,428),(37,472)]),(.65,[(783,588),(809,613),(826,621)]),
 (.5,[(388,18),(427,16),(456,23)]),(.7,[(458,20),(472,21)])])
spot(scratches,34,44,10,9,-7)
spot(scratches,30,39,7,5,-25)
spot(scratches,38,51,4,7,-28)
spot(scratches,648,72,5,8,7)
spot(scratches,658,82,3,4)
# Broken traces on worn enamel, with rough edges from coarse and fine scale variation.
chip=clip(blur(scratches,1.4)*1.26-.36+.33*cloud+.23*fine+.16*dust)*clip(blur(scratches,2.7)*3.2)
chip*=clip(.73+.24*large+.18*cloud+.06*dust)
chip=np.maximum(chip,edge)
del edge,scratches
# The cutter removes the green surface down to the white layer.
# An independent fraction of the same topcoat is lost by rubbing / chipping.
a=cv.imread('work/'+prefix+'_mask.png',0).astype('f')/255
cut=clip(blur(a,.96)*1.22-.10)
engraved=clip(blur(a,.77)*1.24-.13+(.06*cloud+.035*fine+.015*dust)*clip(1-abs(a-.5)*1.85))
loss=np.maximum(chip,arc*clip(.46+.066*cloud+.023*fine))
white_mask=np.maximum(engraved,loss)
del a,engraved
if late:exec(Path('scripts/patina88.py').read_text(encoding='utf-8-sig'))
rgb=np.empty((N,N,3),'uint8')
for k,(base,white) in enumerate(zip((71,138,132) if mint else (33,136,143) if ral else (5,125,129) if tuned else (13,101,103),(234,231,214))):
 col=base+2.55*large+1.6*cloud+1.96*fine+1.47*dust-3.7*rub
 stock=white+2.6*large+2*cloud+fine*3.1+dust*2.7
 col+=(stock-col)*white_mask
 if late:
  col*=1-(.077*oil+(.18,.235,.258)[k]*soil)*(1-.51*white_mask)
  col-=plate*(1.9,3.8,3.7)[k]
 rgb[:,:,k]=byte(col)
save('ALBD',rgb)
del col,rgb,stock
rough=.516+.021*large+.022*cloud+.027*fine+.016*dust-.100*rub-.108*arc+.081*cut+.021*chip
metallic=np.zeros((N,N),dtype='f')
# 0.075 mm nominal layer depth, estimated visually. No positive height over letters.
height=.0019*fine+.0017*cloud+.00069*dust-.075*np.maximum(cut,loss)
if late:
 rough+=-.048+.042*rub-.163*oil+.033*soil+.017*plate
 height+=plate*(.0028*fine+.0017*cloud)-.155*clip(1-dist/1.94)**2
 print('satin',np.quantile(rough[oil<.035],[.1,.5,.9]),'touched',np.quantile(rough[oil>.42],[.1,.5,.9]),'areas',np.mean(oil>.12),np.mean(soil>.12))
 del oil,soil,plate
del cut,white_mask,loss,large,cloud,fine,dust,chip,rub,arc
comp=np.empty((N,N,3),'uint8')
comp[:,:,0]=byte(255*clip(1-2.8*np.maximum(blur(height,3)-height,0)))
comp[:,:,1]=byte(255*clip(rough))
comp[:,:,2]=byte(255*metallic)
save('COMP',comp)
del rough,metallic,comp
# DirectX convention, +v down. Blender inverts the green component at the sampler.
nx=-cv.Sobel(height,-1,1,0,ksize=3)*(3.072*sx/8)
ny=-cv.Sobel(height,-1,0,1,ksize=3)*(3.072*sy/8)
nz=1/np.sqrt(1+nx*nx+ny*ny)
save('NORM_DX',np.stack([byte(127.5+127.5*q*nz) for q in (nx,ny,1)],axis=-1))

