import sys,os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from rig import *
W0="a/greatsword-warriorwith-sword-rigged/Greatsword Warrior Rigged/Greatsword Warrior Rigged/Albedo Maps/Warrior_Albedo.png";Z='a/male-city-zombie-ready-for-use-in-game-engines/Male City Zombie/InfectedCityMan_';HM='a/horror-monster-0/horror_monster_fbx/Monster_';SB='a/3d-dungeon-debris-skull-and-bones/dungeon_debris_-_skull_and_bones_2/dungeon_debris_-_skull_and_bones_2/'
I=lambda p:Image.open(p).convert('RGB')
AT=Atlas(2048)
RM=lambda *a,**k:(lambda im:rmap(im,*a,**k))
def arm(p,o=0): # карта ORM/ARM: зелёный = шероховатость, синий = металл
    a=np.asarray(I(p),float)/255;return enc(np.clip(a[...,1]+o,.2,1),a[...,2])
def tex(k,p,s,n=None,c=1,ao=None,h=None,dx=False,rm=.85,**g):
    im=I(p);im=im.resize((min(1024,im.width),min(1024,im.height)),Image.LANCZOS)
    if ao: im=mul(im,I(ao))
    nr=None
    if n:
        nr=I(n);im=cavity(im,nr,c*.7,dx)
        if dx: a=np.asarray(nr).copy();a[...,1]=255-a[...,1];nr=Image.fromarray(a)
    im=grade(im,**g);AT.add(k,im,s,h,nr=nr,rm=rm(im) if callable(rm) else rm)
def dull(p):
    a=np.asarray(I(p),float)/255;l=a.max(2,keepdims=True);b=a*np.minimum(1,.42/np.maximum(l,1e-3))**.75;return Image.fromarray((b*255).astype('uint8'))
dull(W0).save('b/war.png');tex('warrior','b/war.png',512,rm=RM(.88,.3,.30,.42),sat=.42,gam=1.05,gain=.95)
tex('ranger','b/ranger.png',512,rm=RM(.86,.35),sat=.35,gam=1.15,gain=.85,tint=(1.05,.95,.85))
tex('monk','b/monk.png',512,'b/monk_n.png',rm=.96,ao='b/monk_ao.png',sat=.3,gam=1.15,gain=.72,tint=(.98,.92,1.04))
tex('horror',HM+'baseMap.png',512,HM+'normal.png',rm=RM(.5,.3),sat=.95,gain=1.05,gam=1.05)
tex('outfit',Z+'City_Man_Infected_Outfit1_BaseColor.png',256,Z+'City_Man_Infected_Outfit1_Normal.png',sat=.7,gain=.8)
tex('flayed',Z+'City_Infected_Man_Body1_BaseColor.png',512,Z+'City_Infected_Man_Body1_Normal.png',rm=RM(.48,.3),sat=.95,gain=1.0)
tex('zombie','a/mobile-ready-zombie/Zombie/Zombie.png',512,rm=RM(.72,.35),sat=.8,gain=.95,tint=(1.02,1,.9))
tex('creep','a/3d-horror-game-monster/Poses/Poses/UnityTexture/test_StingrayPBS1SG_AlbedoTransparency.png',512,'a/3d-horror-game-monster/Poses/Poses/UnityTexture/test_StingrayPBS1SG_Normal.png',rm=RM(.42,.3),sat=.95)
tex('bone',SB+'textures_2/bone_1_001_d.png',256,SB+'textures_2/bone_1_001_n.png',rm=RM(.74,.3),sat=1,gam=1.2,gain=.95,tint=(1,.9,.72))
tex('skull',SB+'textures_1/skull_1_001_d.png',256,SB+'textures_1/skull_1_001_n.png',rm=RM(.7,.3),gam=1.2,gain=.95,tint=(1,.9,.72))
tex('monkh','b/monkh.png',256,rm=.7,sat=.6,gam=1.25,gain=.55);tex('hair','b/hair.png',128,sat=.4,gain=.5);tex('skin','b/skin.png',256,sat=.6,gain=.8)
tex('bucket','a/bucket-helmet/Bucket Helmet/Bucket Helmet.png',256,rm=RM(.6,.3,2.,.5),sat=.6,gam=1.2,gain=.62,tint=(1,.93,.85))
# рваная ткань и ржавое железо: процедурно
rng=np.random.default_rng(5)
def noise(S,o=5):
    a=np.zeros((S,S))
    for k in range(o): n=4<<k; a+=np.asarray(Image.fromarray((rng.random((n,n))*255).astype('uint8')).resize((S,S),Image.BICUBIC),float)/255*.5**k
    return (a-a.min())/(a.max()-a.min())
def cloth(c,blood=.5):
    S=256;n=noise(S);w=.85+.15*np.sin(np.arange(S)*1.9)[None]*np.sin(np.arange(S)*1.7)[:,None];fold=.75+.25*np.sin(np.arange(S)/S*19+n[:,0:1]*4)[None][0].reshape(S,-1).mean() if 0 else .8+.2*np.sin(np.linspace(0,22,S)+n*3)
    a=np.array(c)[None,None]*(.45+.8*n*w*fold)[...,None];m=np.clip((noise(S)-.62)*6,0,1)[...,None]*blood;return Image.fromarray((np.clip(a*(1-m)+np.array([.22,.015,.01])*m,0,1)*255).astype('uint8'))
AT.add('rag',cloth([.23,.17,.12]),128,rm=.97);AT.add('ragr',cloth([.27,.05,.04],.8),128);AT.add('ragk',cloth([.09,.085,.1],.3),128)
def iron(c=(.33,.31,.29)):
    S=256;n=noise(S,6);r=np.clip((noise(S,5)-.5)*5,0,1)[...,None];a=np.array(c)*(.55+.8*n)[...,None];return Image.fromarray((np.clip(a*(1-r*.7)+np.array([.26,.12,.05])*r*.7*(.6+n[...,None]*.6),0,1)*255).astype('uint8'))
q=iron();AT.add('iron',q,128,rm=rmap(q,.8,.2,.45,.5))
# ---------- сборка частей ----------
class Char:
    def __init__(s): s.P=[];s.N=[];s.U=[];s.T=[];s.W=[];s.n=0
    def add(s,P,N,U,T,W):
        if not isinstance(W,np.ndarray): w=np.zeros((len(P),len(BN)));w[:,BN.index(W)]=1;W=w
        s.P.append(P);s.N.append(N);s.U.append(U);s.T.append(np.asarray(T)+s.n);s.W.append(W);s.n+=len(P)
    def out(s): return [np.concatenate(x) for x in (s.P,s.N,s.U,s.T,s.W)]
def body(c,name,texmap,ang=62,drop=None):
    d=np.load(f'b/{name}.npz');P,N=curl(d,g2(d['P']),g2(d['N']),ang) if len(d['jn']) else (g2(d['P']),g2(d['N']));J=joints(d) if len(d['jn']) else None
    jn=set(map(str,d['jn']));W=np.zeros((len(P),len(BN)))
    for i,b in enumerate(d['bones']):
        if str(b) in jn: W[:,BN.index(kkmap(str(b)))]+=d['W'][:,i]
    W/=np.maximum(W.sum(1,keepdims=True),1e-6);U=np.zeros((len(P),2));M=d['M'];mats=[str(m) for m in d['mats']];keep=np.ones(len(P),bool)
    for i,m in enumerate(mats):
        t=texmap.get(m,texmap.get('*'));q=M==i
        if t is None: keep&=~q;continue
        U[q]=AT.uv(t,d['U'][q],wrap=True)
    T=d['T'][keep[d['T']].all(1)]
    if drop is not None: T=T[~drop(P,W)[T].any(1)]
    u,inv=np.unique(T,return_inverse=True);c.add(P[u],N[u],U[u],inv.reshape(-1,3),W[u]);return J
def rigid(c,name,t,bone,S,R,at,mir=False,pre=None,wrap=False,sel=None): # S масштаб, R поворот в blender-осях, at — точка в gltf-осях (метры)
    d=np.load(f'b/{name}.npz');P=d['P'].astype(float);N=d['N'].astype(float);T=d['T']
    if pre: P=pre(P)
    S=np.ones(3)*S;P=P*S;N=N/S;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;P=P@R.T;N=N@R.T
    if mir: P=P*[-1,1,1];N=N*[-1,1,1];T=T[:,::-1]
    P=g2(P)+np.array(at);N=g2(N);U=AT.uv(t,d['U'],wrap=wrap);W=bone(P) if callable(bone) else bone
    if sel is not None: T=T[sel(P)[T].all(1)]
    c.add(P,N,U,T,W)
def two(b0,b1,f): # плавный вес между двумя костями
    def g(P): w=np.zeros((len(P),len(BN)));k=np.clip(f(P),0,1);w[:,BN.index(b0)]=1-k;w[:,BN.index(b1)]+=k;return w
    return g
def eyes(c,ps,r,bone='head'):
    V=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1.]]);F=[[0,2,4],[2,1,4],[1,3,4],[3,0,4]]
    for p in ps: c.add(V*r+np.array(p),V.copy(),np.full((5,2),1.5),F,bone)
def cloths(c,t,J,z0=.93,z1=.5,w=.17,back=True,seed=1,r=.13,sides=False):
    g=np.random.default_rng(seed)
    for sgn in ([1,-1] if back else [1]):
        n,m=6,6;P=[];U=[]
        for i in range(m+1):
            for k in range(n+1):
                a=(k/n-.5);v=i/m;z=z0-(z0-z1)*v*(1 if i<m else .72+.5*g.random());P.append([a*w*2*(1+.25*v),z,sgn*(r*np.cos(a*1.9)+.03*v+.012*np.sin(a*17+i))]);U.append([k/n,1-v])
        P=np.array(P);T=[]
        for i in range(m):
            for k in range(n):
                q=i*(n+1)+k;f=[[q,q+n+1,q+1],[q+1,q+n+1,q+n+2]]
                T+=f+[x[::-1] for x in f] if 0 else ([x for x in f] if sgn>0 else [x[::-1] for x in f])
        wv=np.zeros((len(P),len(BN)));v=np.clip((z0-P[:,1])/(z0-z1),0,1)*.75;L=np.clip(.5+P[:,0]/w,0,1);wv[:,BN.index('hips')]=1-v;wv[:,BN.index('upperleg.l')]=v*L;wv[:,BN.index('upperleg.r')]=v*(1-L)
        N=np.tile([0,.1,float(sgn)],(len(P),1));N[:,0]=P[:,0]*4;N/=np.linalg.norm(N,axis=1,keepdims=True);Uv=AT.uv(t,U);T=np.array(T)
        c.add(P,N,Uv,T,wv);c.add(P-np.array([0,0,sgn*.004]),-N,Uv,T[:,::-1],wv)
SJ={'root':[0,0,0],'hips':[0,.93,0],'spine':[0,1.04,-.02],'chest':[0,1.2,-.01],'head':[0,1.56,.0]}
for s,x in (('l',1),('r',-1)): SJ.update({'upperarm.'+s:[.185*x,1.44,-.02],'lowerarm.'+s:[.46*x,1.44,-.02],'wrist.'+s:[.70*x,1.44,-.02],'upperleg.'+s:[.1*x,.93,0],'lowerleg.'+s:[.11*x,.5,.01],'foot.'+s:[.115*x,.075,-.02],'toes.'+s:[.12*x,.02,.09]})
SJ={k:np.array(v,float) for k,v in SJ.items()}
def skel(c,skull=True,ribs=True,eye=True):
    J=SJ
    if ribs: rigid(c,'bn_ribs','bone','chest',.44,np.array([[-1,0,0],[0,0,1],[0,1,0.]]),[0,1.29,.13],pre=lambda P:P*[1,1,1])
    d=np.load('b/bn_spine.npz');q=np.polyfit(d['P'][:,1],d['P'][:,0],6)
    rigid(c,'bn_spine','bone',two('spine','chest',lambda P:(P[:,1]-1.1)/.1),.375,np.array([[-1,0,0],[0,0,1],[0,1,0.]]),[0,1.30,.03],pre=lambda P:P-np.stack([np.polyval(q,P[:,1]),0*P[:,0],0*P[:,0]],1))
    rigid(c,'bn_pelvis','bone','hips',.36,euler(25,0,0),[.015,.93,.0])
    if skull: rigid(c,'bn_skull','skull','head',.44,np.eye(3),[0,1.555,.03])
    if eye: eyes(c,[[.047,1.69,.135],[-.047,1.69,.135]],np.array([.02,.017,.012]))
    f=lambda P:P-(P.max(0)+P.min(0))/2
    dL=np.load('b/bn_long.npz')['P'];dv=nz(np.linalg.svd(dL-dL.mean(0))[2][0]);AL=rotab(dv,np.array([1.,0,0]));AV=rotab(dv,np.array([0,0,1.]))
    for s,m in(('l',False),('r',True)):
        x=-1 if m else 1
        rigid(c,'bn_long','bone','upperarm.'+s,[.335]*3,AL,[.32*x,1.44,.02],mir=m,pre=f)
        rigid(c,'bn_long','bone','upperleg.'+s,[.53]*3,AV,[.108*x,.71,.0],mir=m,pre=f)
        # предплечье с кистью: ось от локтя (.2,-.65) к запястью (-.13,.12)
        a=np.array([.2,-.66,.03]);w=np.array([-.16,.12,.08]);A=rotab(nz(w-a),np.array([1.,0,0]));sc=.25/np.linalg.norm(w-a)
        rigid(c,'bn_arm','bone',two('lowerarm.'+s,'hand.'+s,lambda P:(np.abs(P[:,0])-.695)/.03),sc,A,[.455*x,1.44,.02],mir=m,pre=lambda P:P-a)
        k=np.array([.02,-.74,.08]);an=np.array([.06,.38,.1]);A=rotab(nz(an-k),np.array([0,0,-1.]));sc=.43/np.linalg.norm(an-k)
        R=euler(0,0,90 if 1 else 0)@A
        rigid(c,'bn_leg','bone',two('lowerleg.'+s,'foot.'+s,lambda P:(.1-P[:,1])/.03),sc,R,[.11*x,.5,0],mir=m,pre=lambda P:P-k)
    return J
CHARS={}
def reg(n,c,J): # ноги всем одной длины: одна таблица анимаций на всех
    y0=min(p[:,1].min() for p in c.P);k=.93/((J['upperleg.l'][1]+J['upperleg.r'][1])/2-y0);o=np.array([0,-y0,0])
    c.P=[(p+o)*k for p in c.P];CHARS[n]=(c,finish({b:(np.array(v,float)+o)*k if b!='root' else np.zeros(3) for b,v in J.items()}))
c=Char();reg('war',c,body(c,'warrior',{'*':'warrior'}))
c=Char();reg('ran',c,body(c,'ranger',{'MI_Regular_Male':'skin','*':'ranger'}))

c=Char();reg('brute',c,body(c,'horror',{'*':'horror'},ang=15))
c=Char();reg('flayed',c,body(c,'flayed',{'City_Man_Infected_Outfit1':'outfit','City_Infected_Man_Body1':'flayed'},ang=25))
def low(name,m,keep): # часть чужой модели: куски, привязанные к нужным костям/областям
    c=Char();J=body(c,name,m);P,N,U,T,W=c.out();q=keep(P,W);T=T[q[T].all(1)];u,i=np.unique(T,return_inverse=True);return P[u],N[u],U[u],i.reshape(-1,3),W[u],J
ix=BN.index
c=Char();J=skel(c);cloths(c,'rag',J);reg('sk_minion',c,J)
def hood(c,t=None,dy=-.03,s=1.0,dz=.0): # капюшон рейнджера
    P,N,U,T,W,J=low('ranger',{'MI_Ranger.001':'ranger'},lambda P,W:(P[:,1]>1.47)&(np.abs(P[:,0])<.19)&(W[:,ix('upperarm.l')]+W[:,ix('upperarm.r')]<.3));h=J['head'];P=(P-h)*s+SJ['head']+[0,dy,dz];W=np.zeros((len(P),len(BN)));k=np.clip((P[:,1]-1.5)/.08,0,1);W[:,ix('chest')]=1-k;W[:,ix('head')]=k;c.add(P,N,U,T,W)
def armor(c,arms=True,legs=True,torso=True): # доспех воина на скелет: переносим по костям
    A,Bn=finish(joints(np.load('b/warrior.npz'))),finish({k:v.copy() for k,v in SJ.items()})
    P,N,U,T,W,J=low('warrior',{'Character_Armor1':'warrior','Character_Armor2':'warrior','Character_Armor3':'warrior'},lambda P,W:np.ones(len(P),bool));m=W.argmax(1);ok=np.zeros(len(P),bool)
    for b in (['upperarm.l','upperarm.r','lowerarm.l','lowerarm.r'] if arms else [])+(['lowerleg.l','lowerleg.r'] if legs else [])+(['chest'] if torso else []): ok|=m==ix(b)
    X=np.zeros_like(P);Y=np.zeros_like(N)
    for b in BN:
        w=W[:,ix(b)]
        if w.max()<=0: continue
        M=Bn[b]@np.linalg.inv(A[b]);X+=w[:,None]*(P@M[:3,:3].T+M[:3,3]);Y+=w[:,None]*(N@M[:3,:3].T)
    T=T[ok[T].all(1)];u,i=np.unique(T,return_inverse=True);c.add(X[u],Y[u],U[u],i.reshape(-1,3),W[u])
c=Char();J=skel(c,ribs=True);armor(c);rigid(c,'helm','iron','head',[.088,.098,.1],np.eye(3),[0,1.725,.0]);cloths(c,'ragr',J,z1=.42,seed=3);reg('sk_warrior',c,J)
c=Char();J=skel(c);hood(c,s=1.06);cloths(c,'ragk',J,seed=5);reg('sk_rogue',c,J)
# бледный зомби: костей в исходнике нет, веса по близости к костям
c=Char();d=np.load('b/zombie.npz');P=g2(d['P']).astype(float);N=g2(d['N']);U=AT.uv('zombie',d['U']);J={k:v.copy() for k,v in SJ.items()};J['head'][1]=1.5
tip=P[P[:,0]>.62].mean(0);sh=np.array([.18,1.40,P[(P[:,0]>.15)&(P[:,0]<.21)&(P[:,1]>1.3)][:,2].mean()]);print('зомби кисть',tip,'плечо',sh)
for s,x in(('l',1),('r',-1)):
    v=(tip-sh);J['upperarm.'+s]=sh*[x,1,1];J['lowerarm.'+s]=(sh+v*.46)*[x,1,1];J['wrist.'+s]=(sh+v*.84)*[x,1,1]
    for b in('upperleg','lowerleg','foot','toes'):
        q=P[(P[:,0]*x>0)&(np.abs(P[:,1]-{'upperleg':.8,'lowerleg':.48,'foot':.1,'toes':.03}[b])<.06)];J[b+'.'+s]=np.array([np.median(q[:,0]),{'upperleg':.88,'lowerleg':.48,'foot':.08,'toes':.02}[b],np.median(q[:,2])+(.05 if b=='toes' else 0)])
seg={'hips':((0,.93,0),(0,.99,0),1.0),'spine':((0,1.02,0),(0,1.12,0),1.0),'chest':((0,1.2,0),(0,1.42,0),1.15),'head':((0,1.56,0),(0,1.68,0),1.3)}
for s in 'lr':
    for a,b,r in(('upperarm','lowerarm',.8),('lowerarm','wrist',.8),('upperleg','lowerleg',.9),('lowerleg','foot',.9),('foot','toes',1.)): seg[a+'.'+s]=(J[a+'.'+s],J[b+'.'+s],r)
    v=J['wrist.'+s]-J['lowerarm.'+s];seg['hand.'+s]=(J['wrist.'+s]+v*.1,J['wrist.'+s]+v*.5,.8)
W=np.zeros((len(P),len(BN)))
for b,(a,e,r) in seg.items(): a,e=np.array(a,float),np.array(e,float);t=np.clip(((P-a)@(e-a))/((e-a)@(e-a)),0,1);D=np.linalg.norm(P-(a+t[:,None]*(e-a)),axis=1)/r;W[:,ix(b)]=1/np.maximum(D,.01)**7
for b in BN:
    if b.endswith('.l'): W[P[:,0]<0,ix(b)]=0
    if b.endswith('.r'): W[P[:,0]>0,ix(b)]=0
W/=W.sum(1,keepdims=True);c.add(P,N,U,d['T'],W);cloths(c,'rag',J,z0=.95,z1=.62,seed=7,r=.12);reg('zombie',c,J)
# некромант: ряса + череп + капюшон
c=Char();d=np.load('b/monk.npz');J=body(c,'monk',{'Monk-Body':'monk'});rigid(c,'bn_skull','skull','head',.42,np.eye(3),J['head']+[0,-.03,.045]);h=J['head'];eyes(c,[h+[.045,.098,.147],h+[-.045,.098,.147]],np.array([.022,.017,.012]))
P,N,U,T,W,J2=low('ranger',{'MI_Ranger.001':'ranger'},lambda P,W:(P[:,1]>1.5)&(np.abs(P[:,0])<.17)&(W[:,ix('upperarm.l')]+W[:,ix('upperarm.r')]<.2));P=(P-J2['head'])*[1.12,1.05,1.12]+h+[0,-.01,.01];U=AT.uv('ragk',P[:,:2]*2.4,wrap=False)*0+AT.uv('ragk',np.stack([P[:,0]*1.6+.5,(P[:,1]-h[1])*1.6+.3],1));c.add(P,N,U,T,'head');reg('sk_mage',c,J)
c=Char();J=body(c,'monk',{'Monk-Body':'monk','Monk-Head':'monkh'});h=J['head'];P=(low('ranger',{'MI_Ranger.001':'ranger'},lambda P,W:(P[:,1]>1.5)&(np.abs(P[:,0])<.17)&(W[:,ix('upperarm.l')]+W[:,ix('upperarm.r')]<.2)));c.add((P[0]-P[5]['head'])*[1.14,1.05,1.22]+h+[0,-.005,.02],P[1],AT.uv('ragk',np.stack([(P[0]-P[5]['head'])[:,0]*1.6+.5,(P[0]-P[5]['head'])[:,1]*1.6+.3],1)),P[3],'head');reg('mag',c,J)
for k in ('mag','sk_mage'):
    c,B=CHARS[k];P=c.P[0];w=c.W[0];a=sum(w[:,ix(b)] for b in BN if 'arm' in b or 'hand' in b);q=(1-np.clip(a*1.6,0,1))[:,None]*np.clip((P[:,1:2]-.35)/.4,0,1)*np.clip((1.62-P[:,1:2])/.2,0,1);P=P*(1-q*np.array([.14,0,.1]));z=P[:,2:3];zm=.085+.06*np.clip((.95-P[:,1:2])/.5,0,1);P[:,2:3]=np.where(z>zm,z+(zm+(z-zm)*.22-z)*np.clip(q*1.5,0,1),z);c.P[0]=P;W=c.W[0];T0=c.T[0];_,iv=np.unique(np.round(P,4),axis=0,return_inverse=True);iv=iv.ravel();import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc;e=iv[T0];lab=cc(sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(iv.max()+1,)*2))[1][iv];tall=np.array([P[lab==l,1].max() for l in range(lab.max()+1)])[lab]>.5;print(k,'частей',lab.max()+1,(~tall).sum());r=(np.maximum(tall,np.clip((P[:,1]-.13)/.1,0,1))*np.clip((.93-P[:,1])/.12,0,1)*np.clip((.62-np.abs(P[:,0]))/.05,0,1))[:,None];LL=[ix(b+s) for s in('.l','.r') for b in('upperleg','lowerleg','foot')];w2=W.copy();w2[:,LL]=.42*W[:,LL]+.16*W[:,LL[3:]+LL[:3]];w2[:,ix('hips')]+=.42*W[:,LL].sum(1);c.W[0]=W*(1-r)+w2*r;T0=c.T[0];_,iv=np.unique(np.round(P,4),axis=0,return_inverse=True);iv=iv.ravel();fn=np.cross(P[T0[:,1]]-P[T0[:,0]],P[T0[:,2]]-P[T0[:,0]]);nn=np.zeros((iv.max()+1,3));[np.add.at(nn,iv[T0[:,i]],fn) for i in range(3)];nn=nn[iv];c.N[0]=nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-12)
# падший рыцарь: воин с глухим шлемом
c=Char();J=body(c,'warrior',{'*':'warrior'},drop=lambda P,W:(W[:,ix('head')]>.6)&(P[:,1]>1.6));h=J['head'];rigid(c,'bucket','bucket','head',[1.3,1.3,1.22],np.eye(3),h+[0,-1.67*1.3+.055,-.01]);eyes(c,[h+[.05,.125,.13],h+[-.05,.125,.13]],np.array([.028,.008,.01]));reg('knight',c,J)
def creep(): # груда сросшейся плоти
    d=np.load('b/creep.npz');P=g2(d['P'].astype(float));P=(P-[P[:,0].mean(),P[:,1].min(),P[:,2].mean()])*1.5;return P,g2(d['N'].astype(float)),AT.uv('creep',d['U'],wrap=True),d['T']
if __name__=='__main__':
    G=Glb();rn=[]
    for n,(c,B) in CHARS.items():
        P,N,U,T,W=c.out();ix=np.argsort(-W,axis=1)[:,:4];w=np.take_along_axis(W,ix,1);w/=np.maximum(w.sum(1,keepdims=True),1e-6)
        if (W.sum(1)<.5).any(): print('без весов',n,(W.sum(1)<.5).sum())
        ids={}
        for b in BN[::-1]:
            M=B[b] if PAR[b] is None else np.linalg.inv(B[PAR[b]])@B[b];t=M[:3,3]*K if PAR[b] else M[:3,3]
            ch=[ids[x] for x in BN if PAR[x]==b];k=dict(name=b,translation=np.round(t,5).tolist(),rotation=np.round(m2q(M[:3,:3]),6).tolist())
            if ch:k['children']=ch
            ids[b]=G.node(**k)
        ib=[]
        for b in BN: M=B[b].copy();M[:3,3]*=K;ib.append(np.linalg.inv(M).T)
        G.j['skins'].append(dict(joints=[ids[b] for b in BN],inverseBindMatrices=G.acc(np.array(ib,'<f4').reshape(-1,16),'MAT4',5126)))
        m=G.node(name=n+'_m',mesh=G.mesh(P*K,N,U,T,ix,w,A=bake_ao(P*K,N,T,ground=False,dist=.75)),skin=len(G.j['skins'])-1);rn.append(G.node(name='CHAR_'+n,children=[ids['root'],m]));print(n,'трис',len(T),'верш',len(P),'рост',round(float(P[:,1].max()),2),'таз',round(float(B['hips'][1,3]),2))
    G.j['scenes'][0]['nodes']=rn;G.save('b/chars.glb.gz');AT.im.save('b/atlas.png');AT.im.save('b/atlas.webp',quality=86,method=6);print('атлас',os.path.getsize('b/atlas.webp')//1024,'К')
