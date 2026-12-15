"""Build a dedicated RGB emission atlas. Reconstruct hue from each RC-39 LIT
island excluding blown-out highlights. Values are relative, not photometry."""
from pathlib import Path
import numpy as np,json
from PIL import Image
from scipy.ndimage import gaussian_filter
out=Path('outputs')
rows=json.loads(Path('work/lamps90.json').read_text())
raw=Image.open('work/cockpit_eng_lamps_M_RUS_LIT.png').convert('RGB')
atlas=np.zeros((512,1024,3),float)
# Filter-to-filter variation. Fixed values retain a stable relationship across
# simultaneous lamp tests and dimming. Related positions use similar diffusion.
transmit={2154:.85,2268:1.04,2266:.93,2267:1.09,
 2264:1.03,2263:.88,2262:1.07,2265:.87,2261:1.02,
 2249:.91,2250:1.07,2251:.84,2252:.98,2253:1.03,2257:.89,
 2254:.92,2255:.82,2256:1.04,2258:.81,2259:1.03,2260:.97}
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return np.where(x<.0031308,12.92*x,1.055*x**(1/2.4)-.055)
Y,X=(np.mgrid[:200,:200]+.5-100)/95
R=np.hypot(X,Y)
y,x=(np.mgrid[:128,:128]+.5-64)/55
r=np.hypot(x,y)
def field(rng,sigma):
 f=gaussian_filter(rng.normal(size=r.shape),sigma)
 return (f-f.mean())/f.std()
meta={}
for j,(key,(name,uv,verts,obj)) in enumerate(rows.items()):
 i=int(key);rng=np.random.default_rng(856630+i)
 uv=np.asarray(uv);center=(uv.min(0)+uv.max(0))/2;u,v=np.rint(center).astype(int)
 src=np.array(raw.crop((u-100,v-100,u+100,v+100)),float)/255
 pick=(R<.88)&(src.max(2)>.55)&(src.min(2)<.25)
 dye=lin(src[pick].mean(0));dye/=dye.max()
 family='green' if dye[1]>.95 else 'red' if dye[2]>dye[1] else 'amber'
 # Angular registration of the native lamp. For diffuse amber islands a
 # weak third harmonic is sufficient as the phase of the internal reflector.
 f=src.max(2)*(R<.88)*(R>.21)
 phase=np.angle((f*np.exp(3j*np.arctan2(Y,X))).sum())/3
 salt=field(rng,.66);glass=field(rng,5);wisp=field(rng,1.45)
 haze={'red':.0,'green':.13,'amber':.21}[family]+rng.uniform(-.026,.028)
 spread=1+haze+rng.uniform(-.037,.04)
 dx=x+.012*glass+.005*wisp+rng.uniform(-.045,.045)
 dy=y+.013*field(rng,6)+.004*salt+rng.uniform(-.04,.04)
 core=np.zeros_like(r);broad=core.copy();hot=core.copy()
 for k in range(3):
  t=phase+k*2*np.pi/3+rng.uniform(-.07,.07)
  a=dx*np.cos(t)+dy*np.sin(t);b=dy*np.cos(t)-dx*np.sin(t)
  ra=rng.uniform(.396,.461)
  l=(a-ra)/(.246*spread);w=b/(np.clip(.226+.26*(a-ra),.122,.30)*spread)
  z=(l*l+w*w)
  core+=rng.uniform(.84,1.07)/(1+z**2.25)
  broad+=np.exp(-((a-ra)**2+b*b)/.133)
  hot+=np.exp(-((l+.14)**2+(w+.10)**2)/.26)
 texture=np.clip(1+.040*glass+.029*wisp+.021*salt,.78,1.2)
 roll=np.clip((1.065-r)/.29,0,1)
 base=.018+.106*(1-np.minimum(r,1)**2)+.113*broad+.074*np.exp(-r*r/.022)
 scatter=(.58*core+.157*hot)*texture
 # Keep the native filter away from the filament. Only the hottest areas
 # approach white, retaining a warm or pink shoulder as on IMG_2513.
 tint=dye**rng.uniform(.965,1.035)
 peak={'red':np.array([1.,.51,.60]),'amber':np.array([1.,.89,.40]),'green':np.array([.59,1.,.35])}[family]
 bleach=np.clip((.46*core**1.72+.57*hot)*texture,0,1)
 rgb=(base*texture+scatter)[:,:,None]*tint+((scatter*bleach)[:,:,None]*(peak-tint))
 # A clear red filter resolves the three sectors. Frosted filters wash
 # them into a broad pool. Preserve the native angular structure, including
 # the tiny centre return, instead of stamping the GEN pattern on all 21.
 group='generator' if i in (2262,2263,2264) else family
 if group=='generator':
  rgb*=.86+.25*np.minimum(core,1)[:,:,None]
  rgb+=np.exp(-(dx*dx+dy*dy)/.012)[:,:,None]*[.12,.025,.014]
 else:
  from scipy.ndimage import map_coordinates
  native=map_coordinates(lin(src).max(2),[99.5+dy*95,99.5+dx*95],order=1,mode='nearest')
  diffusion={'red':.58,'green':.26,'amber':.21}[family]*rng.uniform(.77,1.08)
  soft=gaussian_filter(native,3.8 if family=='red' else 5.3)
  soft=np.minimum(soft/(np.quantile(soft[r<.82],.975)+.001),1)
  rho=np.hypot(dx,dy)
  pool=np.exp(-(rho/.695)**2)
  spot=np.exp(-(rho/rng.uniform(.135,.245))**2)
  if family=='red':
   pattern=.33*soft+.67*np.minimum(1,core)
   glow=.067+.101*pool+.039*spot+diffusion*pattern
   light=.38*pattern**2+.046*spot
  else:
   pattern=.85*soft+.15*np.minimum(1,core)
   glow=(.048+.173*pool+.295*spot+diffusion*pattern)*(.98-.41*np.minimum(r,1)**2)
   light=.37*spot+.019*pool+.037*pattern**3
  rgb=(glow*texture)[:,:,None]*(tint+(peak-tint)*light[:,:,None])
 rgb*=((.1+.90*roll)*transmit[i])[:,:,None]
 rgb*=.901
 rgb=np.minimum(rgb,1.0)
 a,b=j%8,j//8
 atlas[128*b:128*b+128,128*a:128*a+128]=rgb
 meta[key]=dict(name=name,object=obj,tile=[a,b],center=center.tolist(),radius=(np.ptp(uv,axis=0)/2).tolist(),family=family,profile=group,dye=dye.tolist(),transmission=transmit[i],axis=float(phase),mean=rgb[r<.88].mean(0).tolist())
 print(i,family,round(rgb.max(),3),np.round(rgb[r<.88].mean(0),3))
Image.fromarray(np.uint8(np.clip(srgb(atlas)*255+.5,0,255))).save(out/'FE_SLM61_v090_LIT.png')
(out/'FE_SLM61_v090.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')

