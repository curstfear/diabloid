# земля трёх областей: цвет + (нормаль xy, высота z)
import sys,os,glob,numpy as np;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
S=1024;rng=np.random.default_rng(4)
def L(n,k,m='RGB'): return np.asarray(Image.open(glob.glob(f'a/{n}/1k/*{k}*')[0]).convert(m).resize((S,S),Image.LANCZOS),float)/255
def fbm(c,o=5):
    a=np.zeros((S,S))
    for i in range(o):
        n=c<<i;g=rng.random((n,n));g=np.pad(g,2,mode='wrap');k=S//n;im=np.asarray(Image.fromarray((g*255).astype('uint8')).resize(((n+4)*k,)*2,Image.BICUBIC),float)/255;a+=im[2*k:2*k+S,2*k:2*k+S]*.5**i
    return (a-a.min())/(a.max()-a.min())
def gr(c,sat,gam,gain,tint=(1,1,1)): l=(c@[.3,.59,.11])[...,None];return np.clip(l+(c-l)*sat,0,1)**gam*gain*np.array(tint)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def get(n): 
    h=L(n,'disp','L');h=(h-np.percentile(h,1))/(np.percentile(h,99)-np.percentile(h,1));return L(n,'diff'),L(n,'nor_gl'),np.clip(h,0,1)
def out(k,c,n,h):
    a=np.dstack([n[...,0],n[...,1],h]);Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).save(f'b/g_{k}.webp',quality=80,method=6);Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'b/g_{k}_n.webp',quality=82,method=6);print(k,[os.path.getsize(f'b/g_{k}{s}.webp')//1024 for s in ('','_n')],c.mean((0,1)).round(3))
c,n,h=get('rock_tile_floor');b=ss(.62,.8,fbm(4))[...,None];c=gr(c,.35,1.5,.62,(1,.98,.95))*(.4+.6*ss(.1,.6,h))[...,None]*(.6+.6*fbm(8))[...,None];c=c*(1-b*.75)+np.array([.13,.012,.01])*b*.75;out('crypt',c,n,h)
c,n,h=get('brown_mud_03');c2,n2,h2=get('brown_mud_leaves_01');m=ss(.5,.68,fbm(4))[...,None];c=gr(c,.7,1.1,.75)*(1-m)+gr(c2,.35,1.2,.62)*m;out('grave',c,n*(1-m)+n2*m,h*(1-m[...,0])+h2*m[...,0])
c,n,h=get('volcanic_rock_tiles');out('abyss',gr(c,.8,1.0,.95,(1.05,.92,.9))*(.6+.6*fbm(4))[...,None],n,h)
S0=Image.new('RGB',(1536,512))
for i,k in enumerate(('crypt','grave','abyss')): S0.paste(Image.open(f'b/g_{k}.webp').resize((512,512)),(i*512,0))
S0.save('g.png')
