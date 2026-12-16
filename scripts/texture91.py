from pathlib import Path
import struct
d=Path('F:/MSFS2024_ADDONS/tu154m-fs-native/SimObjects/Airplanes/TU154M_NATIVE/common/texture')
from PIL import Image
from io import BytesIO
import numpy as np
import json,sys
out=Path('work/tex91')
out.mkdir(exist_ok=True)
FILES={'ALBD':'FE_panel_v089_ALBD','COMP':'FE_panel_v089_COMP','NORM':'FE_panel_v088_NORM_DX','LIT':'FE_SLM61_v090_LIT','SCALE':'FE_scales62','VOLT':'V115_v061','INDEX':'FE91_INDEX','WEAR':'FE91_WEAR'}
if '--v095' in sys.argv or Path('work/v095.stage').is_file():
    FILES.update(ALBD='FE_panel_v095_ALBD',COMP='FE_panel_v095_COMP',WEAR='FE_controls_v095_COMP',
                 RIM='FE_rims_v095_ALBD',RIM_COMP='FE_rims_v095_COMP',
                 CAPS='FE_caps_v095_ALBD',CAPS_COMP='FE_caps_v095_COMP',CAPS_NORM='FE_caps_v095_NORM_DX')
def snorm(im):
    # BC5 SNORM comprises two BC4 SNORM blocks per 4 x 4 texels.
    a=np.asarray(im)[:,:,:2].astype(np.int16)-128
    h,w,_=a.shape
    blocks=a.reshape(h//4,4,w//4,4,2).transpose(0,2,4,1,3).reshape(-1,16).clip(-127,127)
    parts=[]
    for j in range(0,len(blocks),65536):
        v=blocks[j:j+65536]
        hi,lo=v.max(1),v.min(1)
        scale=np.maximum(hi-lo,1)
        index=((hi[:,None]-v)*7+scale[:,None]//2)//scale[:,None]
        index=np.array([0,2,3,4,5,6,7,1],np.uint64)[index]
        enc=(hi.astype(np.uint64)&255)|((lo.astype(np.uint64)&255)<<8)
        for k in range(16):
            enc|=index[:,k]<<(16+3*k)
        parts.append(enc.astype('<u8').tobytes())
    return b''.join(parts)

def compress(im,fmt):
    if min(im.size)<4:
        im=Image.fromarray(np.pad(np.array(im),((0,max(0,4-im.height)),(0,max(0,4-im.width)),(0,0)),mode='edge'))
    if fmt==142: return snorm(im)
    b=BytesIO()
    im.convert('RGBA').save(b,format='DDS',pixel_format={133:'DXT1',137:'DXT5'}[fmt])
    return b.getvalue()[128:]

def convert(k):
    base=FILES[k]
    img=Path('work' if base.startswith('FE91_') else 'outputs')/(base+'.png')
    im=Image.open(img).convert('RGB')
    w,h=im.size
    assert (w&(w-1))==(h&(h-1))==0
    template={142:'ANTENNA_NORM',133:'ANTENNA_COMP',137:'COCKPIT_ENG_PANEL_RUS'}
    fmt=142 if k.endswith('NORM') else 133 if k.endswith('COMP') or k=='WEAR' else 137
    f=d/(template[fmt]+'.PNG.KTX2')
    with f.open('rb') as r: a=r.read(1024)
    head=list(struct.unpack_from('<13I2Q',a,12))
    assert head[0]==fmt and head[8]==0
    levels=max(w,h).bit_length()
    dfd=a[head[9]:head[9]+head[10]]
    kvd=a[head[11]:head[11]+head[12]]
    kvd=kvd.replace(b'ASOBO_transp\0\1',b'ASOBO_transp\0\0')
    head[2:4]=w,h
    head[7]=levels
    head[9]=80+24*levels
    head[11]=head[9]+len(dfd)
    b=bytearray(a[:12]+struct.pack('<13I2Q',*head)+bytes(24*levels)+dfd+kvd)
    unit=8 if fmt==133 else 16
    b.extend(bytes(-len(b)%unit))
    pyramid=[im]
    for i in range(1,levels):
        pyramid.append(pyramid[-1].resize((max(1,w>>i),max(1,h>>i)),Image.Resampling.BOX))
    for i in reversed(range(levels)):
        mip=pyramid[i]
        raw=compress(mip,fmt)
        size=unit*((mip.width+3)//4)*((mip.height+3)//4)
        assert len(raw)==size
        struct.pack_into('<3Q',b,80+24*i,len(b),size,size)
        b.extend(raw)
    dest=out/('FE91_'+k+'.PNG.KTX2')
    dest.write_bytes(b)
    meta=json.loads(Path(str(f)+'.json').read_bytes())
    meta.pop('HasTransp',None)
    meta['SourceFileDate']=img.stat().st_mtime_ns//100+116444736000000000
    Path(str(dest)+'.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
    data=dest.read_bytes()
    assert data==b
    prev=len(data)
    for i in range(levels):
        start,size,rawsize=struct.unpack_from('<3Q',data,80+24*i)
        assert start%unit==0 and start+size==prev and size==rawsize
        prev=start
    print(k,w,h,fmt,levels,len(data),flush=True)

if __name__=='__main__':
    for key in sys.argv[1:] or FILES: convert(key)

