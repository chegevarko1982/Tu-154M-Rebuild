from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
n=256
z,y=np.mgrid[:n,:n].astype('f')
y=(y+.5-128)/40;z=(127.5-z)/40
rng=np.random.default_rng(154)
def noise(s):
 a=gaussian_filter(rng.normal(size=y.shape),s)
 return a/a.std()
edge=.135*noise(1.7)+.09*noise(.51)+.14*noise(3.2)
a=0
for u,v,ru,rv in [(1.48,.387,.52,.123),(1.85,.426,.235,.133),(1.12,.395,.15,.07),(1.67,.51,.113,.067),(-1.68,-.40,.41,.097),(-1.99,-.421,.145,.102),(-1.44,-.45,.086,.102),(-.83,-.4,.09,.055),(2.19,.403,.073,.06)]:
 a=np.maximum(a,1-np.hypot((y-u)/ru,(z-v)/rv))
a=np.clip((a+edge-.13)*5+.36,0,1)*(a>0)
Image.fromarray(np.uint8(a*255)).save('work/Slot54.png')
