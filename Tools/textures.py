import numpy as np
from PIL import Image
from pathlib import Path
rng=np.random.default_rng(727)
root=Path('SourceArt')
n=1024
y,x=np.mgrid[0:n,0:n]/n
def noise(w,h):
    v=rng.normal(size=(h,w)).astype('f')
    field=Image.fromarray(np.tile(v,(3,3))).resize((n*3,n*3),Image.Resampling.BICUBIC)
    return np.array(field)[n:2*n,n:2*n]
def save(name,a):
    channel=np.clip(a,20,255).astype('uint8')
    Image.fromarray(np.stack([channel]*3,axis=2)).save(root/(name+'.png'))
bends=noise(4,5)*1.6+noise(11,17)*.23
grain=np.sin(6.283*39*y+bends*4+noise(10,73)*.35)
wood=204+noise(6,44)*22+noise(16,280)*10+noise(63,534)*8+grain*9-np.maximum(grain,.0)**6*25
save('Larch',wood)
snow=238+noise(7,14)*6+noise(30,105)*4+noise(112,277)*3+noise(800,800)*7
save('Powder',snow)
stone=191+sum(noise(2**k,2**(k+1))*(23-1.65*k) for k in range(2,10))
save('Schist',stone)
