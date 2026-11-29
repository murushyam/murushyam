import csv, numpy as np, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
for n in ('Bold','Regular'): fm.fontManager.addfont(f'work/InterStatic-{n}.ttf')
plt.rcParams['font.family']='InterStatic'
yrs=[];an=[]
for row in csv.reader(open('work/gistemp.csv')):
    if row and row[0].isdigit() and row[13] not in ('***',''):
        yrs.append(int(row[0])); an.append(float(row[13]))
yrs=np.array(yrs); an=np.array(an)
print(yrs[0],yrs[-1],an.min(),an.max(), dict(zip(yrs[-3:],an[-3:])))
# Hawkins-style palette
cmap=LinearSegmentedColormap.from_list('st',['#08306b','#08519c','#2171b5','#4292c6','#6baed6','#9ecae1','#c6dbef','#deebf7','#fee0d2','#fcbba1','#fc9272','#fb6a4a','#ef3b2c','#cb181d','#a50f15','#67000d'])
vmax=1.3; norm=plt.Normalize(-vmax+0.35,vmax)
smooth=np.convolve(an,np.ones(5)/5,mode='same'); smooth[:2]=np.nan; smooth[-2:]=np.nan
N=len(yrs); NREV=64; NHOLD=22
out='work/climate_frames'; os.makedirs(out,exist_ok=True)
W,H,DPI=7.6,4.28,100
k=0
for f in range(NREV+NHOLD):
    n=N if f>=NREV else max(1,int(round((f+1)/NREV*N)))
    fig=plt.figure(figsize=(W,H),dpi=DPI,facecolor='#0b1220')
    ax=fig.add_axes([0,0,1,1]); ax.set_xlim(yrs[0]-0.5,yrs[-1]+0.5); ax.set_ylim(-0.75,2.15); ax.axis('off')
    for i in range(n):
        ax.add_patch(plt.Rectangle((yrs[i]-0.5,-0.75),1.0,2.9,color=cmap(norm(an[i])),lw=0,alpha=0.92))
    # darken top band for text
    ax.add_patch(plt.Rectangle((yrs[0]-0.5,1.62),N,0.6,color='#0b1220',alpha=0.55,lw=0))
    ax.add_patch(plt.Rectangle((yrs[0]-0.5,-0.75),N,0.3,color='#0b1220',alpha=0.55,lw=0))
    ax.plot(yrs[:n],an[:n],color='white',lw=1.0,alpha=0.55)
    ax.plot(yrs[:n],smooth[:n],color='white',lw=2.4,alpha=0.95)
    ax.axhline(0,color='white',lw=0.6,alpha=0.35,ls=(0,(3,3)))
    yr=yrs[n-1]; v=an[n-1]
    ax.scatter([min(yr,yrs[-1]-0.8)],[v],s=26,color='white',zorder=5)
    ax.text(yrs[0]+2,2.02,'Global surface temperature anomaly',color='white',fontsize=15,fontweight='bold',va='top')
    ax.text(yrs[0]+2,1.78,'Annual mean vs 1951–1980 · NASA GISTEMP v4',color='#cbd5e1',fontsize=10,va='top')
    ax.text(yrs[-1]-2,2.02,f'{yr}',color='white',fontsize=22,fontweight='bold',ha='right',va='top')
    ax.text(yrs[-1]-2,1.72,f'{v:+.2f} °C',color='#fecaca' if v>0 else '#bfdbfe',fontsize=14,fontweight='bold',ha='right',va='top')
    for t in (1920,1960,2000):
        ax.text(t,-0.68,str(t),color='#e2e8f0',fontsize=9,ha='center',va='bottom',alpha=0.8)
    ax.text(yrs[0]+1,-0.68,str(yrs[0]),color='#e2e8f0',fontsize=9,ha='left',va='bottom',alpha=0.8)
    ax.text(yrs[-1]-1,-0.68,str(yrs[-1]),color='#e2e8f0',fontsize=9,ha='right',va='bottom',alpha=0.8)
    fig.savefig(f'{out}/{k:03d}.png',dpi=DPI,facecolor=fig.get_facecolor()); plt.close(fig); k+=1
