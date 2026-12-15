"""Layer of handling marks in panel coordinates, shared by the RGB and COMP maps.
Input: same fields and units as pbr84. Intensity is an artistic estimate from LYS_1584.
Use a local random stream so all v087 scratches retain their original positions.
"""
import json
prng=np.random.default_rng(1584)
oil=empty()
soil=empty()
plate=empty()
def wipe(x,y,rx,ry,angle,strength):
 # The pad slides over the paint obliquely. Vary pressure across the arc.
 # A broken film on the high spots, dirt caught in the grain next to it.
 r=max(rx,ry)*1.48
 u=slice(max(0,int(23+(x-r)*sx)),min(N,int(24+(x+r)*sx)))
 v=slice(max(0,int(23+(y-r)*sy)),min(N,int(24+(y+r)*sy)))
 t=math.radians(angle)
 a=(X[u]-x)*math.cos(t)+(Y[v]-y)*math.sin(t)
 b=-(X[u]-x)*math.sin(t)+(Y[v]-y)*math.cos(t)
 bend=prng.uniform(-.42,.42)
 b+=ry*bend*(a/rx)**2
 rad=(a/rx)**2+(b/ry)**2
 mid=cloud[v,u];micro=fine[v,u]
 envelope=clip((1.05-rad+.12*mid+.09*large[v,u])*1.15)
 grain=prng.standard_normal((max(2,round(a.shape[0]/12)),max(2,round(a.shape[1]/12))),dtype='f')
 fuzz=cv.resize(grain,a.shape[::-1],interpolation=cv.INTER_CUBIC)
 traces=prng.standard_normal(1024,dtype='f')
 band=cv.remap(traces[None,:],(512+(b+.28*mid+.46*fuzz)*1.36).astype('f'),np.zeros_like(b,dtype='f'),cv.INTER_CUBIC)
 contact=clip(.68+.14*band+.18*mid+.12*fuzz+.12*micro)
 sheen=envelope*strength*contact
 grime=envelope*strength*clip(.58+.26*fuzz-.16*mid+.16*micro+.13*band)
 for channel,layer in [(oil,sheen),(soil,grime)]:
  w=channel[v,u];w[:]=1-(1-w)*(1-clip(layer))
# Small irregular thumb prints and wiped smears, no embedded shadows.
for i,(_,y,z) in json.loads(Path('work/face76.json').read_text())[0].items():
 x=7.4+(y+585.84)*3.072;y=10+(43.36-z)*3.072
 w={1680:.55,1682:.48,1692:.72,1694:.86,1696:.55,1706:.56,1708:.85,1710:.8,
    1736:.67,1738:.68,1740:.78,1742:.45,1744:.71,1746:.67}.get(int(i),.3)
 a=prng.uniform(-55,55)
 sign=prng.choice((-1,1))
 wipe(x+sign*16,y+18,36,23,a,w)
 wipe(x-sign*13,y+29,31,16,a+21,w*.72)
 wipe(x+sign*11,y-13,21,17,a-17,w*.70)
 wipe(x+sign*6,y+39,27,12,a-20,w*.46)
for x,y in [(129,324),(320,324),(512,324),(702,324),(130,678),(311,822),(444,822),(580,822)]:
 for j in range(6):
  a=prng.uniform(0,math.tau)
  wipe(x+50*math.cos(a),y+51*math.sin(a),prng.uniform(23,39),prng.uniform(9,24),
       math.degrees(a)+90+prng.uniform(-23,23),prng.uniform(.26,.64))
for x,y in [(238,511),(195,1064),(265,1064),(732,827)]:
 wipe(x+17,y+40,39,22,-38,.56)
 wipe(x-21,y+28,28,21,28,.41)
# The covered toggle at the converter is more worn on RA-85663.
# Recessed islands use free space under four gauge apertures.
for x,y,load in [(129,471,1.0),(329,655,.46),(477,655,.6),(633,655,.43)]:
 cv.rectangle(plate,(round(23+(x-22)*sx),round(23+(y-41)*sy)),(round(23+(x+22)*sx),round(23+(y+41)*sy)),1,-1)
 wipe(x+4,y+22,25,17,-52,load)
 wipe(x-6,y+29,20,13,39,load)
 wipe(x+2,y-14,22,10,78,load*.81)
for x in [395,641]:
 cv.rectangle(plate,(round(23+x*sx),round(23+986*sy)),(round(23+(x+149)*sx),round(23+1110*sy)),1,-1)
plate=blur(plate,4)
# Local fading, worn lip of the top cover and narrow exposed perimeter.
lip=empty()
spot(lip,129,497,17,14,9)
spot(lip,125,461,13,19,-18)
lip=blur(lip,6)*clip(.49+.33*cloud+.22*fine+.12*dust)
edge88=clip(1.45-dist*.68+cloud*.40+fine*.15)*clip(.865+.24*large+.16*cloud)
loss=np.maximum(loss,np.maximum(edge88,lip*.39))
white_mask=np.maximum(white_mask,loss)
del edge88,lip

