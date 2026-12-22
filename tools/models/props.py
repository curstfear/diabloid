import sys,os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from rig import *;import chars as C,pyfqmr,glob
I=C.I;AC=C.AT;AE=Atlas(2048);rng=np.random.default_rng(11)
A_=lambda *a,**k:rmap(*a,**k)
def ph(k,n,size,suf='',**g):
    d=f'a/{n}/1k/textures/{n}{suf}' if os.path.exists(f'a/{n}/1k/textures') else f'a/{n}/1k/{n}{suf}'
    im=I(d+'_diff_1k.jpg');arm=d+'_arm_1k.jpg' if os.path.exists(d+'_arm_1k.jpg') else d+'_ao_1k.jpg'
    if os.path.exists(arm): im=mul(im,Image.open(arm).split()[0],.8)
    n=d+'_nor_gl_1k.jpg';im=grade(im,**g);AE.add(k,im,size,nr=I(n) if os.path.exists(n) else None,rm=C.arm(arm,.08) if arm.endswith('arm_1k.jpg') else rmap(im,.86,.3))
D3='a/3d-dungeon-torture-devices/torture_devices_1/torture_devices_1/textures/torture_devices_1_001_'
ph('wall','stone_brick_wall_001',512,sat=.35,gam=.95,gain=1.5,tint=(.95,1,1.05));ph('statue','gothic_statue',512,sat=.35,gain=.9);ph('door','large_castle_door',256,sat=.7,gain=.8)
q=grade(I(D3+'d.png'),sat=.8,gain=1.1);AE.add('tort',q,512,nr=I(D3+'n.png'),rm=rmap(q,.9,.2,.16,.55))
ph('rock','rock_pitted_mossy',256,sat=.35,gain=.75);ph('bark','tree_bark_03',256,sat=.3,gain=.62);ph('chest','treasure_chest',256,sat=.8,gain=.85);ph('barrel','wine_barrel_01',256,sat=.6,gain=.75);ph('crate','wooden_crate_01',256,sat=.55,gain=.7)
ph('stump','tree_stump_01',256,sat=.4,gain=.7);ph('rocks','rock_moss_set_02',256,sat=.4,gain=.75);ph('boulder','boulder_01',256,sat=.2,gain=.75);ph('pit','stone_fire_pit',256,sat=.4,gain=.6)
for i in ('01','02','03'): ph('cn'+i,'brass_candleholders',128,'_'+i,sat=.6,gain=.8)
ph('cnc','brass_candleholders',64,'_candles',sat=.7,gain=.9);ph('chand','lantern_chandelier_01',128,sat=.5,gain=.8);ph('lant','wooden_lantern_01',256,sat=.6,gain=.75)
q='a/bloody-altar/bloody_altar/bloody_altar/textures/altar_1_001_';AE.add('altar',grade(I(q+'d.png'),sat=1,gain=1.05),256,nr=I(q+'n.png'),rm=.55)
q='a/coffin-0/coffin_001/coffin_001/textures/coffin_';AE.add('coffin',grade(I(q+'001_d.png'),sat=.8,gain=1.3),256,nr=I(q+'1_001_n.png'))
q=C.iron((.26,.25,.25));AE.add('iron',q,128,rm=rmap(q,.82,.2,.4,.5));AE.add('red',C.cloth([.33,.035,.03],.6),256,rm=.97);q=grade(C.iron((.8,.55,.2)),sat=1.2);AE.add('gold',q,64,rm=enc(np.full((8,8),.35),np.ones((8,8))));AE.add('blood',C.cloth([.2,.012,.01],1),64);AE.add('hay',C.cloth([.3,.24,.14],.6),64)
# мясной атлас (общий с персонажами)
G3='a/3d-dungeon-debris-gibs/gibs_1/gibs_1/textures/gibs_001_';S3='a/spiked-head-and-skull/spiked_gib_001/spiked_gib_001/textures/spiked_gib_1_001_'
C.tex('gibs',G3+'d.png',512,G3+'n.png',rm=C.RM(.4,.3),sat=.85,gam=1.7,gain=.95,tint=(.95,.82,.74));C.tex('spike',S3+'d.png',256,S3+'n.png',rm=C.RM(.55,.3),sat=.8,gam=1.5,gain=.9,tint=(.95,.85,.78))
for k,n,s,u in (('estoc','antique_estoc','',256),('shield','kite_shield','_body',256),('shieldt','kite_shield','_clamps_trim',128),('dagger','ornate_medieval_dagger','',256),('hammer','ornate_war_hammer','',256),('axe','wooden_axe_02','',256)):
    d=f'a/{n}/1k/textures/{n}{s}';C.tex(k,d+'_diff_1k.jpg',u,d+'_nor_gl_1k.jpg',rm=C.arm(d+'_arm_1k.jpg',.05),sat=.75,gain=.95)
C.tex('gsword',C.W0.replace('Warrior_Albedo','Sword_Albedo'),256,rm=C.RM(.8,.2,.35,.4),sat=.6,gain=.75);C.tex('staff','a/magic-staff-set/magicstaffset/StaffGemRedD.png',128,sat=.8,gain=.8);C.tex('xw','b/xw.png',128,sat=.5,gain=.5);C.tex('xd','b/xd.png',128,sat=.5,gain=.6)
# ---------- геометрия ----------
class M:
    def __init__(s,at=AE): s.L=[];s.at=at
    def add(s,P,N,U,T): s.L.append((np.asarray(P,float),np.asarray(N,float),np.asarray(U,float),np.asarray(T,int)));return s
    def get(s):
        o=0;R=[[],[],[],[]]
        for P,N,U,T in s.L: R[0].append(P);R[1].append(N);R[2].append(U);R[3].append(T+o);o+=len(P)
        return [np.concatenate(x) for x in R]
    def tf(s,R=np.eye(3),t=(0,0,0),k=1): s.L=[(P@(R.T)*k+np.array(t),N@R.T,U,T) for P,N,U,T in s.L];return s
    def join(s,o): s.L+=o.L;return s
def nrm(P,T): 
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for i in range(3): np.add.at(n,T[:,i],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
Rg=lambda x,y,z:euler(x,y,z) # градусы, оси gltf
def src(name,keys,at=AE,size=None,ax=1,R=np.eye(3),pre=None,anchor='b',drop=()): # модель -> нужный размер, низ в нуле
    d=np.load(f'b/{name}.npz');P=g2(d['P'].astype(float))@R.T;N=g2(d['N'].astype(float))@R.T;mats=[str(m) for m in d['mats']];U=np.zeros((len(P),2));keep=np.ones(len(P),bool)
    for i,m in enumerate(mats):
        k=keys if isinstance(keys,str) else next((v for q,v in keys.items() if q in m),keys.get('*'));q=d['M']==i
        if k is None: keep&=~q;continue
        U[q]=at.uv(k,d['U'][q],wrap=True)
    T=d['T'];T=T[keep[T].all(1)];u,i=np.unique(T,return_inverse=True);P,N,U,T=P[u],N[u],U[u],i.reshape(-1,3)
    if size: P=P*(size/np.ptp(P[:,ax]))
    c=(P.max(0)+P.min(0))/2
    if anchor=='b': P=P-[c[0],P[:,1].min(),c[2]]
    elif anchor=='c': P=P-c
    return M(at).add(P,N,U,T)
def box(w,h,d,key='wall',t=(0,0,0),R=np.eye(3),ch=0.06,tile=4.0,at=AE,taper=1.0): # короб со снятой фаской сверху
    m=M(at)
    for ax,sg in ((0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)):
        a,b=[(1,2),(2,0),(0,1)][ax];sz=[w,h,d];na,nb=max(1,int(np.ceil(sz[a]/3.9))),max(1,int(np.ceil(sz[b]/3.9)))
        for i in range(na):
            for j in range(nb):
                la,lb=sz[a]/na,sz[b]/nb;q=np.zeros((4,3));q[:,ax]=sg*sz[ax]/2;q[:,a]=-sz[a]/2+i*la+np.array([0,la,la,0]);q[:,b]=-sz[b]/2+j*lb+np.array([0,0,lb,lb])
                k=q[:,1]>0;q[k,0]*=taper;q[k,2]*=taper;o=rng.random(2)*np.maximum(0,1-np.array([la,lb])/tile)
                uu=np.stack([o[0]+np.array([0,la,la,0])/tile,o[1]+np.array([0,0,lb,lb])/tile],1);uu=uu[:,::-1] if ax in(0,) or (ax==1) else uu
                n=np.zeros((4,3));n[:,ax]=sg;m.add(q,n,at.uv(key,uu),[[0,1,2],[0,2,3]] if sg>0 else [[0,2,1],[0,3,2]])
    return m.tf(R,t)
def lathe(prof,n,key='wall',tile=4.0,at=AE,rot=0,flat=True):
    m=M(at)
    for i in range(n):
        a0,a1=(i+rot)/n*2*np.pi,(i+1+rot)/n*2*np.pi;o=rng.random()*.6
        for (r0,y0),(r1,y1) in zip(prof,prof[1:]):
            q=np.array([[r0*np.sin(a0),y0,r0*np.cos(a0)],[r0*np.sin(a1),y0,r0*np.cos(a1)],[r1*np.sin(a1),y1,r1*np.cos(a1)],[r1*np.sin(a0),y1,r1*np.cos(a0)]]);f=np.cross(q[1]-q[0]+q[2]-q[3],q[3]-q[0]+q[2]-q[1]);f/=np.linalg.norm(f)+1e-9
            n_=np.tile(f,(4,1))
            if not flat: n_=np.array([[np.sin(a),f[1],np.cos(a)] for a in (a0,a1,a1,a0)])
            w=2*max(r0,r1)*np.sin(np.pi/n);L=np.hypot(y1-y0,r1-r0);v0=(y0/tile)%1;v0=min(v0,1-L/tile) if L<tile else 0;m.add(q,n_,at.uv(key,np.array([[o,v0],[o+w/tile,v0],[o+w/tile,v0+L/tile],[o,v0+L/tile]])),[[0,1,2],[0,2,3]])
    return m
def tube(pts,rs,n=5,key='bark',tile=1.6,at=AE):
    pts=np.array(pts,float);m=len(pts);P=[];N=[];U=[];T=[];L=0
    for i in range(m):
        d=nz(pts[min(i+1,m-1)]-pts[max(i-1,0)]);x=nz(np.cross(d,[.31,.12,.94]));y=np.cross(d,x);L+=0 if i==0 else np.linalg.norm(pts[i]-pts[i-1])
        for k in range(n+1): a=k/n*2*np.pi;v=x*np.cos(a)+y*np.sin(a);P.append(pts[i]+v*rs[i]);N.append(v);U.append([k/n,L/tile])
    U=np.array(U);U[:,1]=1-np.abs((U[:,1]%2)-1)
    for i in range(m-1):
        for k in range(n): a=i*(n+1)+k;b=a+n+1;T+=[[a,b,a+1],[a+1,b,b+1]]
    P=np.array(P);T=np.array(T);N=np.array(N);f=np.cross(P[T[0,1]]-P[T[0,0]],P[T[0,2]]-P[T[0,0]]);T=T[:,::-1] if f@N[T[0,0]]<0 else T
    return M(at).add(P,N,at.uv(key,U),T)
disp=np.asarray(Image.open(glob.glob('a/stone_brick_wall_001/1k/*disp*')[0]).convert('L').resize((256,256)),float)/255;disp=(disp-disp.mean())/disp.std()
def dsp(x,y): return np.clip(disp[(255-(y/4%1)*255).astype(int),((x+2)/4%1*255).astype(int)],-2,2)
arch=lambda x,y,w=1.0,y0=2.0:(np.abs(x)<w)&((y<y0)|(((x+w)**2+(y-y0)**2<4*w*w)&((x-w)**2+(y-y0)**2<4*w*w)))
def wall(top=lambda x:4+0*x,niche=False,n=26,tris=300,H=4.0,both=True):
    m=M()
    for sg in ([1,-1] if both else [1]):
        nx,ny=n,int(n*H/4)+2;X,Y=np.meshgrid(np.linspace(-2,2,nx+1),np.linspace(0,1,ny+1));t=top(X[0])[None];y=Y*t;x=X
        z=.40+.045*dsp(x,y);z=z+.12*(y<.5)+.06*((y>=.5)&(y<.62))
        if niche and sg>0:
            i=arch(x,y);r=arch(x,y,1.22)&~i;z=np.where(r,z+.12,z);z=np.where(i&(y>.35),-.12,z)
        if H==4.0 and not niche: z=z+.09*(y>3.55)
        P=np.stack([x.ravel(),y.ravel(),z.ravel()],1);T=[]
        for j in range(ny):
            for i in range(nx): a=j*(nx+1)+i;b=a+nx+1;T+=[[a,a+1,b],[a+1,b+1,b]]
        s=pyfqmr.Simplify();s.setMesh(P,np.array(T));s.simplify_mesh(target_count=tris,aggressiveness=5,preserve_border=True,verbose=False);P,T,_=s.getMesh();P=np.array(P);T=np.array(T)
        N=nrm(P,T);U=np.stack([(P[:,0]+2)/4,P[:,1]/4],1);
        if sg<0: P=P*[-1,1,-1];N=N*[-1,1,-1]
        m.add(P,N,AE.uv('wall',U),T)
    xs=np.linspace(-2,2,n+1);t=top(xs);cum=np.r_[0,np.cumsum(np.hypot(np.diff(xs),np.diff(t)))];cum/=max(4,cum[-1]);P=[];N=[];U=[];T=[]
    for i,(x,h) in enumerate(zip(xs,t)): 
        for zz in (-.56,.56): P.append([x,h-.01,zz]);N.append([0,1,0]);U.append([cum[i],.55+zz*.25])
    for i in range(n): a=2*i;T+=[[a,a+1,a+2],[a+2,a+1,a+3]]
    return m.add(P,N,AE.uv('wall',np.array(U)),T)
def jag(seed,amp,base=4.0): # рваный верх, на краях целый
    g=np.random.default_rng(seed);k=g.random(7)
    k=np.r_[k[:1]*0,k[1:-1],0]
    def f(x): e=(x+2)/4*8;y=np.interp(e*6/8,np.arange(7),k);q=np.round(y*amp/.34)*.34 if amp>.5 else y*amp;return base-(.55*q+.45*y*amp)
    return f
PR={};GO={}
ST=lambda h:src('p_gothic_statue','statue',size=h)
PR['wall']=wall(jag(1,.22),tris=300);PR['wall_cracked']=wall(jag(4,1.1),tris=330).join(src('p_rock_moss_set_02','rocks',size=2.6,ax=0).tf(t=(.2,0,.9)));PR['wall_broken']=wall(jag(7,1.7),tris=330)
PR['wall_low']=wall(jag(3,.3,.95),n=16,tris=70,H=1.0)
PR['wall_arched']=wall(jag(2,.12),True,34,tris=560).join(box(1.7,.5,.8,t=(0,.45,.2))).join(ST(2.1).tf(t=(0,.68,.12)))
PR['wall_gated']=wall(jag(5,.12),True,34,tris=560).join(src('p_large_castle_door','door',size=3.35).tf(t=(0,.02,.02)))
PP=[(.8,0),(.8,.4),(.66,.52),(.52,.62),(.5,3.2),(.62,3.4),(.62,3.55),(.8,3.7),(.8,4.0),(0,4.02)];PR['pillar']=lathe(PP,8,rot=.5)
PR['pillar_low']=lathe([(.8,0),(.8,.4),(.68,.52),(.66,1.05),(.3,1.18),(0,1.12)],8,rot=.5)
PR['pillar_decorated']=lathe([(.95,0),(.95,.3),(.78,.42),(.78,1.05),(.92,1.15),(.92,1.3),(0,1.31)],8,rot=.5).join(ST(2.7).tf(t=(0,1.28,0)))
PR['column']=lathe([(.42,0),(.42,.16),(.33,.24),(.3,1.12),(.4,1.24),(.42,1.4),(0,1.4)],8,rot=.5)
PR['barrel_large']=src('p_wine_barrel_01','barrel',size=1.75);PR['barrel_small']=src('p_wine_barrel_01','barrel',size=1.15);PR['box_large']=src('p_wooden_crate_01','crate',size=1.7,ax=0);PR['box_small']=src('p_wooden_crate_01','crate',size=1.2,ax=0)
PR['crates_stacked']=src('p_wooden_crate_01','crate',size=1.8,ax=0).join(src('p_wooden_crate_01','crate',size=1.45,ax=0,R=Rg(0,38,0)).tf(t=(.1,.73,.05))).join(src('p_wine_barrel_01','barrel',size=1.0).tf(t=(-.2,0,.95)))
PR['chest']=src('p_treasure_chest','chest',size=1.7,ax=0);PR['chest_gold']=src('p_treasure_chest','chest',size=2.0,ax=0)
def lat(prof,key,**k): return lathe(prof,k.pop('n',6),key,**k)
PR['torch_mounted']=tube([[0,-.35,.0],[0,-.3,.22],[0,-.05,.34],[0,.42,.42]],[.035,.04,.05,.06],5,'bark').join(lat([(.07,.3),(.17,.46),(.15,.66),(.1,.62)],'iron',tile=1).tf(t=(0,0,.42))).join(box(.18,.42,.06,'iron',t=(0,-.25,.03),tile=1))
def cnd(m,size): 
    d=np.load('b/p_brass_candleholders.npz');mats=[str(x) for x in d['mats']];P=g2(d['P'].astype(float));i={'01':0,'02':1,'03':2}[m];xs=[(-.5,-.36),(-.2,.17),(.2,.7)][i];T=d['T'];T=T[((P[T][:,:,0]>xs[0])&(P[T][:,:,0]<xs[1])).all(1)];U=np.zeros((len(P),2));keep=np.ones(len(P),bool)
    for j,mm in enumerate(mats):
        q=d['M']==j
        if 'flame' in mm: keep&=~q;continue
        U[q]=AE.uv('cnc' if 'candles' in mm else 'cn'+mm[-2:],d['U'][q],True)
    T=T[keep[T].all(1)];u,i=np.unique(T,return_inverse=True);P=P[u];P=P-[(P[:,0].max()+P[:,0].min())/2,P[:,1].min(),(P[:,2].max()+P[:,2].min())/2];P*=size/P[:,1].max();return M().add(P,g2(d['N'].astype(float))[u],U[u],i.reshape(-1,3))
PR['candle_triple']=cnd('03',1.35);PR['candle_lit']=cnd('02',.8)
def slab(out,d,key='rock',tile=2.2,rot=np.eye(3)): # выдавленный контур (x,y) против часовой
    out=np.array(out,float);n=len(out);m=M();c=out.mean(0);uv=lambda p:AE.uv(key,np.clip((p-out.min(0))/tile+.04,0,1))
    for s in (1,-1):
        P=np.concatenate([np.c_[out,np.full(n,s*d/2)],[[c[0],c[1],s*d/2]]]);T=[[i,(i+1)%n,n] for i in range(n)];T=np.array(T);T=T if s>0 else T[:,::-1];m.add(P,np.tile([0,0,float(s)],(n+1,1)),uv(np.vstack([out,c])),T)
    for i in range(n):
        a,b=out[i],out[(i+1)%n];e=nz(b-a);nn=np.array([e[1],-e[0],0]);P=np.array([[*a,d/2],[*a,-d/2],[*b,-d/2],[*b,d/2]]);m.add(P,np.tile(nn,(4,1)),AE.uv(key,np.array([[0,.1],[d/tile,.1],[d/tile,.1+np.linalg.norm(b-a)/tile],[0,.1+np.linalg.norm(b-a)/tile]]).clip(0,1)),[[0,1,2],[0,2,3]])
    return m.tf(rot)
def garch(w,h,k=5): a=np.linspace(0,1,k);y=h-w*1.5;R=[[w*np.cos(t*np.pi/3)*2-w,y+2*w*np.sin(t*np.pi/3)*.87] for t in a];return [[-w,0],[w,0]]+R+[[-x,y] for x,y in R[::-1][1:]]
cross=lambda s=1:[[x*s,y*s] for x,y in [(-.16,0),(.16,0),(.13,.95),(.52,.9),(.55,1.24),(.13,1.2),(.17,1.75),(-.17,1.75),(-.13,1.2),(-.55,1.24),(-.52,.9),(-.13,.95)]]
plinth=lambda w,d,h=.28:box(w,h,d,'rock',t=(0,h/2,0),tile=2.4,taper=.92)
PR['h_grave_A']=plinth(1.7,.75).join(slab(garch(.62,1.9),.26).tf(t=(0,.22,0)));PR['h_grave_B']=plinth(1.3,.8,.4).join(slab(cross(1.05),.24).tf(t=(0,.36,0)));PR['h_gravestone']=slab(garch(.55,1.45),.22,rot=Rg(-6,0,5))
PR['h_gravemarker_A']=slab([(-.42,0),(.42,0),(.45,.7),(.3,.95),(-.1,1.0),(-.4,.8)],.2,rot=Rg(8,0,-9));PR['h_gravemarker_B']=slab(cross(.72),.12,'bark',rot=Rg(-8,10,9))
PR['h_grave_A_destroyed']=plinth(1.7,.75).join(slab([(-.62,0),(.62,0),(.6,.5),(.2,.8),(-.1,.62),(-.55,1.0)],.26).tf(t=(0,.22,0))).join(slab([(-.5,0),(.4,.1),(.5,.6),(0,.95),(-.45,.6)],.24,rot=Rg(-80,25,0)).tf(t=(.5,.14,.6)))
PR['h_plaque']=box(1.6,.3,2.2,'rock',t=(0,.15,0),tile=2.6,taper=.94).join(box(1.3,.14,1.9,'rock',t=(.06,.36,.03),R=Rg(0,4,0),tile=2.6,taper=.95))
PR['h_coffin']=src('coffin1','coffin',size=2.7,ax=0,R=Rg(0,90,0));PR['h_coffin_open']=src('coffin','coffin',size=2.7,ax=0,R=np.eye(3)).tf(Rg(0,90,0))
bar=lambda x,h=2.0,lean=0:tube([[x,0,0],[x+lean,h,0]],[.032,.03],4,'iron',tile=1).join(lat([(.0,0),(.075,.08),(0,.36)],'iron',n=4,tile=1).tf(t=(x+lean,h-.06,0)))
def fence(br=False):
    m=box(.42,2.0,.42,'rock',t=(-2,1.0,0),tile=2.4,taper=.9).join(lat([(.36,2.0),(.36,2.12),(0,2.5)],'rock',n=4,rot=.5).tf(t=(-2,0,0)))
    for i,x in enumerate(np.linspace(-1.62,1.62,9)):
        if br and i in(3,4): continue
        m.join(bar(x,1.85+.1*(i%2),(.35 if i==2 else -.3 if i==5 else 0) if br else 0))
    for y in (.35,1.6): m.join(box(3.9 if not br else 1.4,.07,.05,'iron',t=((0 if not br else -1.2),y,0),tile=4))
    if br: m.join(box(1.6,.07,.05,'iron',t=(1.1,1.55,0),tile=4)).join(box(1.6,.07,.05,'iron',t=(1.15,.3,.1),R=Rg(0,0,-6),tile=4))
    return m
PR['h_fence']=fence();PR['h_fence_broken']=fence(True);PR['h_fence_pillar']=box(.5,2.1,.5,'rock',t=(0,1.05,0),tile=2.4,taper=.9).join(lat([(.42,2.1),(.42,2.22),(0,2.6)],'rock',n=4,rot=.5))
def tree(seed,h,r,lv=3,spread=.75):
    g=np.random.default_rng(seed);m=M()
    def br(p,d,L,r,l):
        n=4 if l==lv else 3;pts=[p];rs=[r]
        for i in range(n): d=nz(d+g.normal(0,.24,3)+np.array([0,.10 if l<lv else .16,0]));pts.append(pts[-1]+d*L/n);rs.append(r*(1-.62*(i+1)/n))
        m.join(tube(pts,rs,{3:7,2:5,1:4,0:3}[min(3,l+3-lv)],'bark'))
        if l>0:
            for k in range(3 if l==lv else 2):
                j=g.integers(max(1,n-2),n+1);a=g.random()*6.28+k*2.1;q=nz(d*.55+np.array([np.cos(a),.35,np.sin(a)])*spread);br(pts[j],q,L*(.62+.2*g.random()),rs[j]*.85,l-1)
    br(np.array([0,-.3,0]),np.array([.12*(seed%3-1),1.,.05]),h*.5,r,lv)
    for k in range(4): a=k*1.57+g.random();m.join(tube([[0,.5,0],[np.cos(a)*r*1.5,.16,np.sin(a)*r*1.5],[np.cos(a)*r*3.6,-.12,np.sin(a)*r*3.6]],[r*.6,r*.42,.03],4,'bark'))
    return m
PR['h_tree_dead_large']=tree(3,5.4,.36);PR['h_tree_dead_medium']=tree(8,4.2,.27);PR['h_tree_dead_small']=tree(5,2.9,.2,2);PR['h_tree_pine_orange_large']=tree(12,7.2,.44,3,.6);PR['h_tree_pine_orange_medium']=tree(21,5.6,.34,3,.9)
PR['stump']=src('p_tree_stump_01','stump',size=2.2,ax=0);PR['boulder']=src('p_boulder_01','boulder',size=1.7,ax=0);PR['rubble']=src('p_rock_moss_set_02','rocks',size=2.6,ax=0);PR['floor_tile_small_weeds_A']=src('p_rock_moss_set_02','rocks',size=1.5,ax=0).tf(t=(0,-.05,0))
PR['pit']=src('p_stone_fire_pit','pit',size=2.6,ax=0)
PR['h_crypt']=box(5.2,4.0,7.0,t=(0,2.0,0)).join(box(5.8,.6,7.6,t=(0,.3,0),taper=.97)).join(box(5.9,.45,7.7,t=(0,4.1,0)))
for sx in (-1,1):
    for sz in (-1,1): PR['h_crypt'].join(box(.9,4.1,.9,t=(sx*2.6,2.05,sz*3.5),taper=.92)).join(lat([(.5,0),(.5,.25),(0,1.5)],'rock',n=4,rot=.5).tf(t=(sx*2.6,4.3,sz*3.5)))
PR['h_crypt'].join(slab([(-2.75,0),(2.75,0),(0,2.5)],7.2,tile=6).tf(t=(0,4.3,0))).join(src('p_large_castle_door','door',size=3.1).tf(t=(0,.3,3.56))).join(slab(cross(.9),.2).tf(t=(0,6.6,3.3))).join(src('p_large_castle_door','door',size=3.1,R=Rg(0,180,0)).tf(t=(0,.3,-3.56)))
PR['h_shrine']=lathe([(.6,0),(.6,.25),(.42,.4),(.34,1.8),(.55,2.05),(.6,2.3),(.42,2.3),(.36,2.18),(0,2.15)],8,rot=.5)
PR['h_shrine_candles']=lathe([(.62,0),(.62,.2),(.5,.3),(.5,.52),(0,.53)],8,'rock',tile=2.4).join(ST(1.35).tf(t=(0,.5,0))).join(cnd('01',.35).tf(t=(.48,.2,.42))).join(cnd('01',.3).tf(t=(-.5,.2,.4)))
PR['h_plaque_candles']=src('altar','altar',size=.95).tf(Rg(0,90,0)).join(cnd('02',.55).tf(t=(-.75,.95,0))).join(cnd('02',.55).tf(t=(.78,.95,-.05)))
PR['h_lantern_standing']=src('p_wooden_lantern_01',{'glass':None,'*':'lant'},size=.95);PR['h_post_lantern']=tube([[0,-.2,0],[.03,1.6,0],[0,3.1,.02]],[.12,.1,.08],6,'bark').join(tube([[0,2.75,-.1],[0,2.95,.55],[0,2.85,1.2]],[.06,.05,.045],5,'bark')).join(src('p_wooden_lantern_01',{'glass':None,'*':'lant'},size=.8).tf(t=(0,1.98,1.15))).join(tube([[0,2.86,1.15],[0,2.7,1.15]],[.015,.015],3,'iron'))
PR['chandelier']=src('p_lantern_chandelier_01',{'glass':None,'lamp':None,'*':'chand'},size=1.6)
def cloth(w,h,key='red',seed=1,torn=.5):
    g=np.random.default_rng(seed);n,k=8,9;P=[];U=[]
    for i in range(k+1):
        for j in range(n+1): v=i/k;x=j/n-.5;y=3.75-h*v-(torn*g.random() if i==k else 0);P.append([x*w*(1-.12*v),y,.08+.07*np.sin(j*1.6+seed)*v+.03*v]);U.append([j/n,1-v])
    P=np.array(P);T=[]
    for i in range(k):
        for j in range(n):
            if i>=k-2 and g.random()<.22: continue
            a=i*(n+1)+j;b=a+n+1;T+=[[a,b,a+1],[a+1,b,b+1]]
    T=np.array(T);return M().add(P,nrm(P,T),AE.uv(key,np.array(U)),T).join(tube([[-w/2-.12,3.78,.08],[w/2+.12,3.78,.08]],[.035,.035],4,'iron'))
PR['banner_red']=cloth(1.5,2.9,seed=1);PR['banner_thin_red']=cloth(.9,3.0,seed=2,torn=.9);PR['banner_patternA_red']=cloth(1.7,2.4,seed=5,torn=.8)
chain=lambda x,y0,y1,z,x1=None:tube([[x,y0,z],[x if x1 is None else x1,y1,z]],[.03,.03],3,'iron',tile=.3)
PR['chains']=chain(-.35,3.7,1.9,.12).join(chain(.4,3.7,1.4,.12)).join(chain(.05,3.7,2.6,.1))
tk=dict(anchor='b');W=lambda n,h,ax=1,**k:src('d%d'%n,'tort',size=h,ax=ax,**k)
PR['t_chair']=W(2,2.2);PR['t_guillotine']=W(3,4.0);PR['t_rack']=W(4,1.7);PR['t_gallows']=W(5,4.0);PR['t_spikechair']=W(6,2.5);PR['t_maiden']=W(7,2.7);PR['t_cross']=W(8,1.0);PR['t_cage']=W(11,2.5);PR['t_stocks']=W(12,1.75);PR['t_gibbet']=W(13,2.2);PR['t_crane']=W(15,4.3)
PR['trunk_medium_A']=W(12,1.75);PR['keg']=W(11,2.0);PR['table_long_broken']=W(8,1.05);PR['table_medium_broken']=W(4,1.5)
def coins():
    m=M();g=np.random.default_rng(3);m.join(lat([(.62,0),(.4,.16),(.15,.27),(0,.3)],'gold',n=9,tile=1))
    for i in range(16): a=g.random()*6.3;r=.75*g.random()**.5;m.join(lat([(.075,0),(.075,.025),(0,.026)],'gold',n=5,tile=1).tf(Rg(g.normal(0,18),0,g.normal(0,18)),(np.cos(a)*r,max(0,.27-r*.45),np.sin(a)*r)))
    return m
PR['coin_stack_medium']=coins()
# ---------- мясо ----------
import anims as AN
try: 
    import ual;AN.CL.update({k:S.clip(c,*r) for k,(S,c,*r) in ual.PICK(ual.Src('moor/animations/UAL1.glb'),ual.Src('moor/animations/UAL2.glb')).items()})
except Exception as e: print('ual',e)
def pose(ch,clip=None,at=1.0,rots=None,noeyes=True,smooth=None):
    c,B=C.CHARS[ch];P,N,U,T,Wt=c.out();WM={}
    for b in BN:
        L=(np.linalg.inv(B[PAR[b]])@B[b]) if PAR[b] else np.eye(4);L=L.copy()
        if clip and b in AN.CL[clip]: t,v=AN.CL[clip][b];L[:3,:3]=q2m(AN.interp(np.array([t[-1]*at]),t,v,True)[0])
        if clip and b=='hips': t,v=AN.CL[clip]['@'];L[:3,3]=AN.interp(np.array([t[-1]*at]),t,v)[0]/K
        W0=(WM[PAR[b]] if PAR[b] else np.eye(4))@L
        if rots and b in rots: R=np.eye(4);R[:3,:3]=Rg(*rots[b]);p=W0[:3,3].copy();W0[:3,:3]=R[:3,:3]@W0[:3,:3]
        WM[b]=W0
    X=np.zeros_like(P);Y=np.zeros_like(N)
    for i,b in enumerate(BN):
        m=WM[b]@np.linalg.inv(B[b]);X+=Wt[:,i:i+1]*(P@m[:3,:3].T+m[:3,3]);Y+=Wt[:,i:i+1]*(N@m[:3,:3].T)
    ok=(U<=1).all(1);T=T[ok[T].all(1)];u,i=np.unique(T,return_inverse=True);return X[u]*K,Y[u],U[u],i.reshape(-1,3)
def dec(X,tris): # упрощение с сохранением развёртки: через Blender
    P,N,U,T=X;import subprocess;np.savez('b/_in.npz',P=P,U=U,T=T,n=tris);subprocess.run(['python3','dec.py','b/_in.npz','b/_out.npz'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);d=np.load('b/_out.npz');return M(AC).add(d['P'],d['N'],d['U'],d['T'])
def floor(X): P=X[0]; P=P-[P[:,0].mean(),0,P[:,2].mean()];return P,X[1],X[2],X[3]
L=lambda n,k,size,ax=0,**kw:src(n,k,at=AC,size=size,ax=ax,**kw)
GO['c_corpse_A']=dec(floor(pose('flayed','Death_A',1)),900);GO['c_corpse_B']=dec(floor(pose('ran','Death01',1)),1000);GO['c_corpse_C']=dec(floor(pose('sk_minion','Death_B',1)),900);GO['c_corpse_D']=dec(floor(pose('zombie','Death01',1)),800);GO['c_corpse_K']=dec(floor(pose('war','Death_B',1)),1000)
def hang(ch,tris): # вниз головой
    X=pose(ch,rots={'upperarm.l':(0,0,78),'upperarm.r':(0,0,-70),'lowerarm.l':(0,0,82),'lowerarm.r':(0,0,-80),'hand.l':(0,0,85),'hand.r':(0,0,-85),'head':(-25,0,8)});P=X[0]*[1,-1,-1];return dec((P-[0,P[:,1].max(),0],X[1]*[1,-1,-1],X[2],X[3]),tris)
GO['c_hang']=hang('flayed',900);GO['c_hang2']=hang('zombie',800)
GO['c_flesh']=dec((lambda P,N,U,T:(P,N,U,T))(*C.creep()),1700)
GO['c_heart']=L('g1','gibs',.42);GO['c_guts']=L('g2','gibs',.62);GO['c_hand']=L('g3','gibs',.42);GO['c_arm']=L('g4','gibs',.95);GO['c_leg']=L('g5','gibs',1.2);GO['c_head']=L('g6','gibs',.5)
GO['c_pile']=M(AC)
for i in range(11):
    n,s=[('g4',.95),('g5',1.25),('g6',.5),('g1',.45),('g2',.7),('g4',.9),('g5',1.2),('g6',.52),('g3',.45),('g2',.65),('g5',1.2)][i];a=i*2.4;r=.62*(i/11)**.5;GO['c_pile'].join(L(n,'gibs',s,anchor='c').tf(Rg(rng.integers(-40,40),rng.integers(0,360),rng.integers(-30,30)),(np.cos(a)*r,.34-r*.36+.05,np.sin(a)*r)))
GO['c_spikehead']=L('s4','spike',3.1,1);GO['c_spikeheads']=L('s5','spike',3.3,1);GO['c_spikeskulls']=L('s3','spike',2.9,1);GO['c_spikeskull']=L('s2','spike',2.9,1)
sk=lambda s,**k:L('bn_skull','skull',s,1,**k);GO['h_skull']=sk(.5).tf(Rg(-14,0,0),(0,.02,0));GO['h_bone_A']=L('bn_long','bone',.72,anchor='c');GO['h_bone_B']=L('bn_leg','bone',.95,2,anchor='c');GO['h_bone_C']=L('bn_arm','bone',.85,2,anchor='c');GO['h_ribcage']=L('bn_ribs','bone',.95,2,anchor='c')
def skulls(n,R,s=.42,h=.3,seed=2):
    g=np.random.default_rng(seed);m=M(AC)
    for i in range(n): a=i*2.4;r=R*(i/n)**.5;m.join(sk(s*g.uniform(.9,1.1),anchor='c').tf(Rg(g.integers(-30,20),g.integers(-70,70)+45,g.integers(-25,25)),(np.cos(a)*r,s*.45+h*(1-r/R),np.sin(a)*r)))
    return m
GO['c_skulls']=skulls(7,.75);GO['h_skull_candle']=skulls(4,.4,seed=4)
# ---------- оружие: рукоять в нуле, клинок вверх (+Y), лезвие по -X ----------
def wep(n,keys,length,grip,R=np.eye(3)): m=src(n,keys,at=AC,size=length,ax=1,R=R,anchor=None);P=m.L[0][0];return m.tf(t=(-(P[:,0].max()+P[:,0].min())/2 if 0 else 0,-P[:,1].min()-grip,0))
Y90=Rg(0,90,0);Yn=Rg(0,-90,0)
GO['w_axe_1handed']=wep('p_wooden_axe_02','axe',1.35,.3,Yn);GO['w_axe_2handed']=wep('p_wooden_axe_02','axe',2.0,.62,Yn);GO['w_hammer_2handed']=wep('p_ornate_war_hammer','hammer',1.95,.6);GO['w_Skeleton_Axe']=wep('p_wooden_axe_02','axe',1.6,.4,Yn)
GO['w_sword_1handed']=wep('p_antique_estoc','estoc',1.65,.2);GO['w_Skeleton_Blade']=wep('p_ornate_medieval_dagger','dagger',1.25,.3);GO['w_dagger']=wep('p_ornate_medieval_dagger','dagger',.85,.2);GO['w_sword_2handed']=wep('p_gsword','gsword',2.35,.42,Rg(0,0,180))
GO['w_staff']=wep('p_staff','staff',2.35,1.0);GO['w_Skeleton_Staff']=tube([[0,-1.0,0],[.02,0,.02],[0,1.05,0]],[.035,.045,.05],5,'iron',at=AC).join(sk(.34).tf(t=(0,1.0,.0))).join(L('bn_long','bone',.5,anchor='c').tf(t=(0,.98,-.02)))
def shield(h): m=src('p_kite_shield',{'clamps':'shieldt','*':'shield'},at=AC,size=h,ax=1,anchor='c');return m
GO['w_shield_spikes']=shield(1.25).tf(t=(0,0,.12));GO['w_Skeleton_Shield_Large_A']=shield(1.45).tf(t=(0,0,.12));GO['w_shield_round']=shield(1.15).tf(t=(0,0,.12))
def xb(s):
    d=np.load('b/p_xbow.npz');P=d['P'];w=[np.ptp(P[np.abs(P[:,1]-y)<.08][:,0]) for y in (P[:,1].min()+.08,P[:,1].max()-.08)];R=np.eye(3) if w[0]>w[1] else Rg(0,180,0);m=src('p_xbow',{'metal':'xd','top':'xd','string':'xd','*':'xw'},at=AC,size=s,ax=2,R=R,anchor='c');P=m.L[0][0];return m.tf(t=(0,.02,-P[:,2].min()-.3))
GO['w_crossbow_1handed']=xb(1.0);GO['w_Skeleton_Crossbow']=xb(1.15);GO['w_crossbow_2handed']=xb(1.4)
if __name__=='__main__':
    for f,D in (('props',PR),('gore',GO)):
        G=Glb();t=0;L_=[]
        for n,m in D.items():
            P,N,U,T=m.get();P=P.astype('<f4');key=np.concatenate([np.round(P,3),np.round(N,1),np.round(U,4)],1);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();T=inv[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
            i=G.node(name='P_'+n,mesh=G.mesh(P[ix],N[ix],U[ix],T,A=bake_ao(P[ix],N[ix],T,ground=not n.startswith('w_') and abs(P[:,1].min())<.15,dist=.5 if n.startswith('w_') else 1.6)));G.j['scenes'][0]['nodes'].append(i);t+=len(T);L_.append(f'{n}:{len(T)}')
        G.save(f'b/{f}.glb.gz');print(' '.join(L_))
    AE.im.save('b/env.png');AE.im.save('b/env.webp',quality=84,method=6);AE.nr.resize((1024,1024),Image.LANCZOS).save('b/env_n.webp',quality=84,method=6);AC.nr.resize((1024,1024),Image.LANCZOS).save('b/atlas_n.webp',quality=84,method=6);AC.im.save('b/atlas.png');AC.im.save('b/atlas.webp',quality=86,method=6)
    print([(f,os.path.getsize('b/'+f)//1024) for f in ('env.webp','env_n.webp','atlas.webp','atlas_n.webp')],'занято',AE.g.mean().round(2),AC.g.mean().round(2))
