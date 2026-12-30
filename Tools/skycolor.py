from pathlib import Path
from PIL import Image
import numpy as np
rng=np.random.default_rng(365)
W,H=4096,1536
rng=np.random.default_rng(365)
def field(cols,rows):
    # wrap on the horizon, then sample smooth cloud layers
    values=rng.standard_normal((rows,cols)).astype('f')
    tile=np.pad(values,((0,0),(2,2)),mode='wrap')
    return np.asarray(Image.fromarray(tile).resize((W,H),Image.Resampling.BICUBIC,box=(2,0,cols+2,rows)))
def ramp(data,low,high):
    a=np.clip((data-low)/(high-low),0,1)
    return a*a*(3-2*a)
yaw=np.linspace(-180,180,W,dtype='f',endpoint=False)[None,:]
el=np.linspace(90,-45,H,dtype='f')[:,None]
dx=np.abs(yaw+109)
dx=np.minimum(dx,360-dx)
radius=np.hypot(dx*.93,el-21)
haze=np.exp(-radius/44)
sky=np.empty((H,W,3),np.float32)
n=field(8,9)*.54+field(18,22)*.4+field(38,60)*.29+field(82,120)*.17+field(190,240)*.1+field(450,400)*.064+field(950,770)*.044
streaks=field(13,39)*.48+field(25,86)*.25+field(52,170)*.15+field(130,340)*.105+field(300,650)*.06
clouds=ramp(n+.28*streaks,-.04,.96)*ramp(el,3,20)*(1-ramp(el,38,76))
veil=ramp(streaks,.04,1.13)*ramp(el,9,32)*(1-ramp(el,40,82))
for k,(horizon,mid,high,sunset,shadow,glint) in enumerate(zip(
    (254,189,152),(92,136,173),(19,46,91),(255,183,132),(72,80,115),(255,204,164))):
    base=np.interp(el,[-45,0,10,30,70,90],[68,horizon,horizon*.93,mid,high,high]).astype('f')
    base=base+(sunset-base)*haze*.74
    base+=veil*(glint-base)*.36
    cloud=shadow+(glint-shadow)*np.clip(.42+haze*.67-n*.28+streaks*.12,.08,1)
    sky[:,:,k]=base*(1-clouds*.87)+cloud*clouds*.87+np.exp(-radius/7)*[113,115,105][k]+(1-ramp(radius,.79,1.12))*195
sky+=rng.normal(0,.68,(H,W,1)).astype('f')
Image.fromarray(np.clip(sky,0,255).astype(np.uint8)).save(Path('SourceArt')/'WinterGlow.png')

