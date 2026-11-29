import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1280,320
tex=np.asarray(Image.open('work/earth.jpg').convert('RGB')).astype(np.float32)/255
TH,TW,_=tex.shape
R=128; cx,cy=W-230,H//2
FONT='/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf'
def font(sz,w):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_axes([14 if sz<20 else 32,w])
    except Exception:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
# background
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
bg=np.zeros((H,W,3),np.float32)
top=np.array([6,12,24])/255; bot=np.array([11,26,46])/255
t=(yy/H)[...,None]; bg=top*(1-t)+bot*t
glow=np.exp(-(((xx-cx)**2+(yy-cy)**2)/(2*(R*1.15)**2)))[...,None]
bg=bg+glow*np.array([20,90,110])/255*0.35
rng=np.random.default_rng(7)
for _ in range(140):
    x,y=rng.integers(0,W),rng.integers(0,H)
    if (x-cx)**2+(y-cy)**2<(R+30)**2 or x<760: 
        if rng.random()<0.7: continue
    b=rng.uniform(0.25,0.8); bg[y,x]=np.maximum(bg[y,x],b)
# static text layer
base=Image.fromarray((np.clip(bg,0,1)*255).astype(np.uint8))
d=ImageDraw.Draw(base)
d.text((64,70),"M.S. Shyam Sunder",font=font(54,700),fill=(236,242,248))
d.text((66,142),"Machine learning for weather · climate · wildfire",font=font(24,500),fill=(45,212,191))
d.text((66,182),"PhD candidate · Earth & Atmospheric Sciences · NIT Rourkela",font=font(18,400),fill=(148,163,184))
d.line((66,228,286,228),fill=(45,212,191),width=2)
d.text((66,240),"Interpretable emulators · atmosphere–biosphere fluxes · remote sensing",font=font(15,400),fill=(120,136,158))
base_np=np.asarray(base).astype(np.float32)/255
# globe geometry
gy,gx=np.mgrid[-R:R,-R:R].astype(np.float32)+0.5
r2=(gx**2+gy**2)/R**2; mask=r2<=1
z=np.sqrt(np.clip(1-r2,0,1)); X=gx/R; Y=-gy/R
tilt=np.deg2rad(18)  # view latitude ~ show N hemisphere (India)
# rotate about x-axis
Yr=Y*np.cos(tilt)+z*np.sin(tilt); Zr=-Y*np.sin(tilt)+z*np.cos(tilt)
lat=np.arcsin(np.clip(Yr,-1,1)); lon0=np.arctan2(X,Zr)
L=np.array([-0.55,0.35,0.76]); L/=np.linalg.norm(L)
shade=np.clip(X*L[0]+Y*L[1]+z*L[2],0,1)
light=0.18+0.95*shade**0.8
rim=(1-z)**3
alpha=np.clip((1-np.sqrt(r2))*R*1.5,0,1)*mask
# atmosphere halo
hy,hx=np.mgrid[-R-24:R+24,-R-24:R+24].astype(np.float32)
hd=np.sqrt(hx**2+hy**2)
halo=np.clip(1-(hd-R)/22,0,1)*(hd>R-1)
halo=halo**2.2
NF=90
frames=[]
for i in range(NF):
    rot=np.deg2rad(80)-2*np.pi*i/NF   # start with India (~80E) facing; eastward spin
    lon=lon0+rot
    u=(((lon+np.pi)/(2*np.pi))%1)*(TW-1); v=(0.5-lat/np.pi)*(TH-1)
    col=tex[v.astype(int),u.astype(int)]
    col=col*light[...,None]+rim[...,None]*np.array([0.35,0.6,0.9])*0.55
    # graticule
    g=np.zeros_like(lat)
    for k in np.deg2rad(np.arange(-60,61,30)): g=np.maximum(g,np.exp(-((lat-k)/0.006)**2))
    lw=(np.rad2deg(lon)%30); g=np.maximum(g,np.exp(-(np.minimum(lw,30-lw)/0.35)**2)*(np.abs(lat)<np.deg2rad(80)))
    col=col*(1-0.18*g[...,None])+0.18*g[...,None]*np.array([0.5,0.9,0.95])
    fr=base_np.copy()
    sub=fr[cy-R-24:cy+R+24,cx-R-24:cx+R+24]
    sub+=halo[...,None]*np.array([0.25,0.65,0.95])*0.55
    g2=sub[24:-24,24:-24]
    g2[:]=g2*(1-alpha[...,None])+np.clip(col,0,1)*alpha[...,None]
    frames.append(Image.fromarray((np.clip(fr,0,1)*255).astype(np.uint8)))
import os
os.makedirs('work/banner_frames',exist_ok=True)
for i,f in enumerate(frames): f.save(f'work/banner_frames/{i:03d}.png')
