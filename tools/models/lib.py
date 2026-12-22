import numpy as np,json,struct,gzip
from PIL import Image,ImageFilter
def nz(v): return v/(np.linalg.norm(v)+1e-9)
def rotab(a,b):
    a,b=nz(a),nz(b);v=np.cross(a,b);c=a@b
    if c>.99999: return np.eye(3)
    if c<-.9999: return np.diag([-1.,-1,1])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def euler(x,y,z):
    x,y,z=np.radians([x,y,z]);c,s=np.cos,np.sin
    return np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])
def m2q(R):
    t=np.trace(R)
    if t>0: s=2*np.sqrt(t+1);q=[(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(R)));j,k=(i+1)%3,(i+2)%3;s=2*np.sqrt(max(1e-12,1+R[i,i]-R[j,j]-R[k,k]));q=[0]*4;q[i]=s/4;q[j]=(R[j,i]+R[i,j])/s;q[k]=(R[k,i]+R[i,k])/s;q[3]=(R[k,j]-R[j,k])/s
    return np.array(q)/np.linalg.norm(q)
def q2m(q):
    a,b,c,d=q;return np.array([[1-2*(b*b+c*c),2*(a*b-c*d),2*(a*c+b*d)],[2*(a*b+c*d),1-2*(a*a+c*c),2*(b*c-a*d)],[2*(a*c-b*d),2*(b*c+a*d),1-2*(a*a+b*b)]])
class Atlas:
    def __init__(s,S,U=64): s.S=S;s.U=U;s.g=np.zeros((S//U,S//U),bool);s.im=Image.new('RGB',(S,S),(60,55,50));s.nr=Image.new('RGB',(S,S),(128,128,102));s.r={}
    def add(s,key,im,w,h=None,nr=None,rm=.85): # rm: шероховатость числом или картинка из enc()
        h=h or w;a,b=w//s.U,h//s.U
        for y in range(0,s.g.shape[0]-b+1):
            for x in range(0,s.g.shape[1]-a+1):
                if y%min(b,8)==0 and x%min(a,8)==0 and not s.g[y:y+b,x:x+a].any():
                    s.g[y:y+b,x:x+a]=1;X,Y=x*s.U,y*s.U;s.im.paste(im.convert('RGB').resize((w,h),Image.LANCZOS),(X,Y))
                    n=np.asarray((relief(im) if nr is None else nr).convert('RGB').resize((w,h),Image.LANCZOS));r=np.full((h,w),int(rm*120),'u1') if isinstance(rm,float) else np.asarray(rm.convert('L').resize((w,h),Image.BILINEAR))
                    s.nr.paste(Image.fromarray(np.dstack([n[...,0],n[...,1],r])),(X,Y))
                    p=1.0;s.r[key]=((X+p)/s.S,(Y+p)/s.S,(w-2*p)/s.S,(h-2*p)/s.S);return s.r[key]
        raise Exception('атлас полон: '+key)
    def uv(s,key,U,wrap=False):
        x,y,w,h=s.r[key];U=np.array(U,float);U=U-np.floor(U) if wrap else np.clip(U,0,1)
        return np.stack([x+U[:,0]*w,y+(1-U[:,1])*h],1) # вход: v снизу вверх (blender)
def relief(im,k=1.6): # рельеф из яркости, когда своей карты нормалей нет
    a=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(1)),float)/255;a=a/(np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(24)),float)/255+.08);S=im.width/512
    x=(np.roll(a,1,1)-np.roll(a,-1,1))*k*max(S,.5);y=(np.roll(a,-1,0)-np.roll(a,1,0))*k*max(S,.5);l=1/np.sqrt(x*x+y*y+1);return Image.fromarray(np.dstack([(v*127.5+127.5).clip(0,255) for v in (x*l,y*l,l)]).astype('u1'))
def enc(rough,metal): # шероховатость и металл в одном канале: до середины камень/кожа, выше металл
    return Image.fromarray(np.where(np.asarray(metal)>.5,134+np.clip(rough,0,1)*120,np.clip(rough,0,1)*120).astype('u1'))
def rmap(im,rough=.85,var=.25,metal=None,mr=.45): # из цвета: темнее = шершавее; metal: порог насыщенности для серого железа
    a=np.asarray(im.convert('RGB'),float)/255;l=a@[.3,.59,.11];b=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(12)),float)/255;d=np.clip((l-b)*4,-1,1);r=np.clip(rough-d*var,.2,1)
    if metal is None: return enc(r,0*r)
    sat=(a.max(2)-a.min(2))/(a.max(2)+.02);m=np.asarray(Image.fromarray((((sat<metal)&(l>.07))*255).astype('u1')).filter(ImageFilter.MedianFilter(5)));return enc(np.where(m>127,np.clip(mr-d*.3,.22,.9),r),m>127)
_E=None
def bake_ao(P,N,T,ground=True,dist=1.4,rays=96): # затенение углов по вершинам
    import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
    P=np.asarray(P,float);N=np.asarray(N,float);V=P;F=np.asarray(T)
    if ground: V=np.vstack([P,[[-30,-.01,-30],[30,-.01,-30],[30,-.01,30],[-30,-.01,30]]]);n=len(P);F=np.vstack([F,[[n,n+2,n+1],[n,n+3,n+2]]])
    R=RI(trimesh.Trimesh(V,F,process=False));g=np.random.default_rng(1);D=g.normal(size=(rays,3));D/=np.linalg.norm(D,axis=1,keepdims=True)
    N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);d=nzr(N[:,None]*1.02+D[None]);o=np.repeat(P+N*.012,rays,0);d=d.reshape(-1,3);loc,ir,_=R.intersects_location(o,d,multiple_hits=False);h=np.zeros(len(o));h[ir]=np.clip(1-np.linalg.norm(loc-o[ir],axis=1)/dist,0,1)**.7
    return np.clip(1-h.reshape(-1,rays).mean(1)*1.12,.06,1)
def nzr(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def cavity(im,n,k=1.0,dx=False):
    N=np.asarray(n.convert('RGB').resize(im.size),float)/127.5-1;ny=N[...,1]*(-1 if dx else 1);f=np.clip(N[...,2],0,1)**(1.5*k)*(1+.45*k*ny);return Image.fromarray(np.clip(np.asarray(im.convert('RGB'),float)*f[...,None]*1.08,0,255).astype('uint8'))
def mul(im,ao,k=1.0):
    a=np.asarray(ao.convert('L').resize(im.size),float)/255;return Image.fromarray(np.clip(np.asarray(im.convert('RGB'),float)*(1-k+k*a)[...,None],0,255).astype('uint8'))
def grade(im,sat=1,gam=1,gain=1,tint=(1,1,1),con=0):
    a=np.asarray(im.convert('RGB'),float)/255;l=(a@[.3,.59,.11])[...,None];a=l+(a-l)*sat;a=np.clip(a,0,1)**gam*gain*np.array(tint);a=a+con*(a-a.mean());return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
class Glb:
    def __init__(s): s.b=bytearray();s.j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],skins=[],animations=[])
    def acc(s,a,typ,ct,target=None,mm=False,norm=False):
        while len(s.b)%4: s.b.append(0)
        d=a.tobytes();v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(d))
        if target: v['target']=target
        s.b+=d;s.j['bufferViews'].append(v);o=dict(bufferView=len(s.j['bufferViews'])-1,componentType=ct,count=len(a),type=typ)
        if norm:o['normalized']=True
        if mm: o['min']=np.atleast_1d(a.min(0)).astype(float).tolist();o['max']=np.atleast_1d(a.max(0)).astype(float).tolist()
        s.j['accessors'].append(o);return len(s.j['accessors'])-1
    def node(s,**k): s.j['nodes'].append(k);return len(s.j['nodes'])-1
    def mesh(s,P,N,U,T,J=None,W=None,A=None):
        n8=np.zeros((len(N),4),np.int8);n8[:,:3]=np.round(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)*127)
        # нормали int8 (выравнивание 4)
        while len(s.b)%4: s.b.append(0)
        s.j['bufferViews'].append(dict(buffer=0,byteOffset=len(s.b),byteLength=len(n8)*4,byteStride=4,target=34962));s.b+=n8.tobytes();s.j['accessors'].append(dict(bufferView=len(s.j['bufferViews'])-1,componentType=5120,normalized=True,count=len(n8),type='VEC3'));na=len(s.j['accessors'])-1
        at=dict(POSITION=s.acc(P.astype('<f4'),'VEC3',5126,34962,True),NORMAL=na,TEXCOORD_0=s.acc(U.astype('<f4'),'VEC2',5126,34962))
        if A is not None: at['_AO']=s.acc(np.round(np.asarray(A)*255).astype('u1'),'SCALAR',5121,34962,norm=True)
        if J is not None: at['JOINTS_0']=s.acc(J.astype('u1'),'VEC4',5121,34962);w=np.round(W*255);w[:,0]+=255-w.sum(1);at['WEIGHTS_0']=s.acc(w.astype('u1'),'VEC4',5121,34962,norm=True)
        s.j['meshes'].append(dict(primitives=[dict(attributes=at,indices=s.acc(T.astype('<u2').ravel(),'SCALAR',5123,34963))]));return len(s.j['meshes'])-1
    def save(s,f):
        for k in ['skins','animations','meshes']:
            if not s.j[k]: del s.j[k]
        while len(s.b)%4: s.b.append(0)
        s.j['buffers']=[dict(byteLength=len(s.b))];d=json.dumps(s.j,separators=(',',':')).encode();d+=b' '*(-len(d)%4);o=struct.pack('<4sII',b'glTF',2,28+len(d)+len(s.b))+struct.pack('<I4s',len(d),b'JSON')+d+struct.pack('<I4s',len(s.b),b'BIN\0')+bytes(s.b)
        open(f,'wb').write(gzip.compress(o,9,mtime=0));print(f.split('/')[-1],len(o)//1024,'К ->',len(gzip.compress(o,9))//1024,'К')
