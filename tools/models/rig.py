import numpy as np,sys,re
from lib import *
K=1.25 # метр -> единица игры
kk=dict(np.load('b/kk.npz'));BN=['root','hips','spine','chest','upperarm.l','lowerarm.l','wrist.l','hand.l','handslot.l','upperarm.r','lowerarm.r','wrist.r','hand.r','handslot.r','head','upperleg.l','lowerleg.l','foot.l','toes.l','upperleg.r','lowerleg.r','foot.r','toes.r']
PAR=dict(root=None,hips='root',spine='hips',chest='spine',head='chest');
for s in 'lr': PAR.update({f'upperarm.{s}':'chest',f'lowerarm.{s}':f'upperarm.{s}',f'wrist.{s}':f'lowerarm.{s}',f'hand.{s}':f'wrist.{s}',f'handslot.{s}':f'hand.{s}',f'upperleg.{s}':'hips',f'lowerleg.{s}':f'upperleg.{s}',f'foot.{s}':f'lowerleg.{s}',f'toes.{s}':f'foot.{s}'})
CH={'upperarm':'lowerarm','lowerarm':'wrist','wrist':'wrist2','hand':'wrist2','handslot':'wrist2','upperleg':'lowerleg','lowerleg':'foot','foot':'toes','toes':'toes2'}
g2=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1) # blender -> gltf
# --- соответствие костей источников ---
def side(n):
    if re.search(r'(^Left|_L$|_l$|\.L$)',n): return 'l'
    if re.search(r'(^Right|_R$|_r$|\.R$)',n): return 'r'
    return ''
def kkmap(n):
    s=side(n);b=n.lower();b=re.sub(r'(^left|^right|[_.][lr]$)','',b)
    if re.search(r'thumb|index|middle|ring|pinky|finger|^hand',b): return 'hand.'+s
    if re.search(r'forearm|lowerarm',b): return 'lowerarm.'+s
    if re.search(r'^arm$|upper_?arm',b): return 'upperarm.'+s
    if re.search(r'shoulder|clavicle',b): return 'chest'
    if re.search(r'upleg|thigh',b): return 'upperleg.'+s
    if re.search(r'^leg$|calf|shin',b): return 'lowerleg.'+s
    if re.search(r'toe|ball',b): return 'toes.'+s
    if re.search(r'^foot',b): return 'foot.'+s
    if b in('head','headtop_end','hair','spine.006'): return 'head'
    if b in('neck','neck_01','spine.004','spine.005'): return 'chest'
    if b in('spine2','spine_03','spine_02','spine.002','spine.003') or (b=='spine1'): return 'chest'
    if b in('spine','spine_01','spine.001','tospine'): return 'spine'
    return 'hips'
def joints(d,extra={}):
    jp=dict(zip([str(x) for x in d['jn']],g2(d['jp'])));pick=lambda *r:next(jp[k] for q in r for k in jp if re.fullmatch(q,k));J={}
    J['root']=np.zeros(3);J['hips']=pick('Hips','pelvis','spine');J['chest']=pick('Spine1','spine_02','spine.002');J['spine']=pick('Spine','spine_01','spine.001');J['head']=pick('Head','spine.006')
    for s,L,l in(('l','Left','L'),('r','Right','R')):
        J['upperarm.'+s]=pick(L+'Arm','upperarm_'+s,'upper_arm.'+l,'Arm_'+l);J['lowerarm.'+s]=pick(L+'ForeArm','lowerarm_'+s,'forearm.'+l,'ForeArm_'+l);J['wrist.'+s]=pick(L+'Hand','hand_'+s,'Hand.'+l,'Hand_'+l)
        J['upperleg.'+s]=pick(L+'UpLeg','thigh_'+s,'thigh.'+l,'UpLeg_'+l);J['lowerleg.'+s]=pick(L+'Leg','calf_'+s,'shin.'+l,'Leg_'+l);J['foot.'+s]=pick(L+'Foot','foot_'+s,'foot.'+l,'Foot_'+l);J['toes.'+s]=pick(L+'ToeBase','ball_'+s,'toe.'+l,'ToeBase_'+l)
    return J
def finish(J): # позы костей в покое: направление конечности источника + ориентация KayKit
    for s in 'lr':
        d=nz(J['wrist.'+s]-J['lowerarm.'+s]);J['hand.'+s]=J['wrist.'+s]+d*.02;J['wrist2.'+s]=J['wrist.'+s]+d*.1;t=nz(J['toes.'+s]-J['foot.'+s]);J['toes2.'+s]=J['toes.'+s]+np.array([0,0,.1])
        J['hips']=(J['upperleg.l']+J['upperleg.r'])/2+np.array([0,.0,0])
    B={}
    for b in BN:
        q=b.split('.')[0];s=b[-2:] if '.' in b else '';R=kk[b][:3,:3].copy();R/=np.linalg.norm(R,axis=0)
        if q in CH:
            c=CH[q]+s;a=J[c]-J['wrist'+s if q in('hand','handslot') else b];kd={'wrist2':(np.array([1.,0,0]) if s=='.l' else np.array([-1.,0,0])),'toes2':np.array([0,0,1.])}.get(CH[q]);kd=kk[c][:3,3]-kk[b][:3,3] if kd is None else kd
            if q=='lowerarm' or q=='upperarm': kd=np.array([1.,0,0]) if s=='.l' else np.array([-1.,0,0]) # локоть KayKit чуть согнут: берём прямую
            A=rotab(kd,a);R=A@R
            if q=='handslot': J[b]=J['wrist'+s]+A@np.array([.085 if s=='.l' else -.085,-.028,.0])
        m=np.eye(4);m[:3,:3]=R;m[:3,3]=J[b];B[b]=m
    return B
def curl(d,P,N,ang=62,thumb=25): # пальцы в кулак; P,N в gltf-осях
    jn=[str(x) for x in d['jn']];jp=g2(d['jp']);jt=g2(d['jt']);bones=[str(x) for x in d['bones']];W=d['W'];P=P.copy();N=N.copy()
    f=[(n,i) for i,n in enumerate(jn) if re.search(r'(?i)thumb|index|middle|ring|pinky|finger',n) and side(n) and not re.search('_end|leaf|4$',n)]
    J=joints(d);tr={}
    for s in 'lr':
        A=rotab(np.array([1. if s=='l' else -1.,0,0]),J['wrist.'+s]-J['lowerarm.'+s]);ax=A@np.array([0,0,-1. if s=='l' else 1.]);ay=A@np.array([0,1.,0])
        ch={}
        for n,i in f:
            if side(n)!=s: continue
            m=re.match(r'(.*?)(\d)([^\d]*)$',n);ch.setdefault(m[1].lower()+m[3],[]).append((int(m[2]),n,i))
        for c,l in ch.items():
            l.sort();M=np.eye(4)
            for _,n,i in l:
                t='thumb' in n.lower();a=np.radians(thumb if t else ang);axis=ax if not t else nz(ax*.4+ay*(-1 if s=='l' else 1));k=axis;KX=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);R=np.eye(3)+np.sin(a)*KX+(1-np.cos(a))*KX@KX
                p=(M@np.append(jp[i],1))[:3];Q=np.eye(4);Q[:3,:3]=R;Q[:3,3]=p-R@p;M=Q@M;tr[n]=M.copy()
    if not tr: return P,N
    X=np.zeros_like(P);Y=np.zeros_like(N)
    for i,b in enumerate(bones):
        M=tr.get(b)
        if M is None and re.search(r'(?i)_end|leaf|4$',b): 
            q=[k for k in tr if k[:-3]==b[:-3]];M=None
        X+=W[:,i:i+1]*(P if M is None else P@M[:3,:3].T+M[:3,3]);Y+=W[:,i:i+1]*(N if M is None else N@M[:3,:3].T)
    return X,Y
