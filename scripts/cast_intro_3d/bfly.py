"""Butterfly from the approved 3D sheet. Facing -Y, feet near z=0."""
from px import *
def poly_sd(P):
    P=np.array(P,float); Q=np.roll(P,-1,0)
    def f(p):
        d=np.full(len(p),9.); ins=np.zeros(len(p),bool)
        for a,b in zip(P,Q):
            e=b-a; w=p-a; u=np.clip((w@e)/(e@e),0,1); d=np.minimum(d,np.linalg.norm(w-u[:,None]*e,axis=1))
            c=((a[1]>p[:,1])!=(b[1]>p[:,1])); ins^=c&(p[:,0]<(b[0]-a[0])*(p[:,1]-a[1])/((b[1]-a[1]) or 1e-9)+a[0])
        return np.where(ins,-d,d)
    return f
def smooth(P,n=60):
    from scipy.interpolate import CubicSpline
    P=np.array(P+[P[0]],float); t=np.arange(len(P)); return CubicSpline(t,P,bc_type='periodic')(np.linspace(0,len(P)-1,n,endpoint=False))
def X(x,y): return ((x-247)*.001,(450-y)*.001)
UP=[(222,300),(150,303),(98,285),(75,245),(50,205),(41,160),(56,124),(95,114),(140,128),(180,160),(215,215)]
LO=[(222,306),(150,310),(105,325),(86,360),(92,400),(125,424),(165,416),(195,385),(220,345)]
def build():
    T='CHR_Butterfly'; st=np.array
    B={'root':((0,.1,.1),(0,.05,.1),None),'body':((0,0,.10),(0,0,.16),'root'),'head':((0,0,.155),(0,0,.225),'body'),'antL':((-.012,0,.29),(-.055,0,.37),'head'),'antR':((.012,0,.29),(.055,0,.37),'head'),
       'armL':((-.030,-.012,.140),(-.066,-.030,.112),'body'),'armR':((.030,-.012,.140),(.066,-.030,.112),'body'),'wuL':((-.018,.036,.150),(-.1,.036,.2),'body'),'wuR':((.018,.036,.150),(.1,.036,.2),'body'),'wlL':((-.018,.036,.140),(-.08,.036,.09),'body'),'wlR':((.018,.036,.140),(.08,.036,.09),'body'),'legs':((0,0,.052),(0,0,.02),'body')}
    arm=armature(T+'_Rig',B); bn=list(B); ix={b:i for i,b in enumerate(bn)}
    def w1(b): return lambda p:np.eye(len(bn))[np.full(len(p),ix[b])]
    P=Part(); Y=lin('#FBBE12'); O=lin('#EE8A1C')
    H=st([0,-.012,.223]); hf=union([ell(H,(.080,.072,.068)),ell(H+(0,-.004,-.020),(.083,.072,.054))],[.03])
    def ph(p,n):
        x,y,z=(p-H).T; c=np.tile(Y,(len(p),1)); bl=ss(1.12,.86,np.hypot((np.abs(x)-.054)/.0155,(z+.034)/.0145))*(y<0); return mixc(c,lin('#F28A78'),bl*.9)
    surface(P,hf,.0028,ph,w1('head'))
    bd=union([ell((0,0,.098),(.0375,.034,.052)),ell((0,0,.135),(.030,.027,.026))],[.02]); g0=bd
    def bd(p): return g0(p)+.0011*np.cos((p[:,2]-.05)*2*np.pi/.0165)
    bd.box=g0.box
    def pb(p,n): u=(p[:,2]+.012*(p[:,0]/.035)**2-.05)/.033; s=ss(.22,.30,np.abs((u%1)-.5)); return mixc(np.tile(lin('#F6B321'),(len(p),1)),lin('#E8862A'),(1-s)*(p[:,2]<.142))
    surface(P,bd,.0022,pb,w1('body'))
    for s in(-1,1): surface(P,union([cone((s*.013,0,.058),(s*.015,-.002,.036),.009,.0115),ell((s*.0155,-.004,.026),(.0125,.013,.0195))],[.008]),.0022,lambda p,n:np.tile(lin('#F8BE22'),(len(p),1)),w1('legs'))
    for s,n_ in((-1,'armL'),(1,'armR')):
        a,b=st(B[n_][0]),st(B[n_][1]); d=(b-a)/np.linalg.norm(b-a); sd=st([d[2]*s,0,-d[0]*s]); hd=b+d*.004
        fs=[cone(a,b,.0105,.0100),ell(hd,(.0135,.012,.0135))]+[cone(hd,hd+(d*math.cos(q)+sd*math.sin(q))*.0195,.0056,.0052) for q in(-1.15,-.42,.25,.85)]
        surface(P,union(fs,[.008,.003,.003,.003,.003]),.0017,lambda p,n:np.tile(lin('#F9BE20'),(len(p),1)),w1(n_))
    def spots(L,p,sg):
        m=np.zeros(len(p))
        for x,y,rx,ry,a in L:
            c=X(x,y); q=p-st(c); ca,sa=math.cos(a),math.sin(a); u=(q[:,0]*ca+q[:,1]*sa)/(rx*.001); v=(-q[:,0]*sa+q[:,1]*ca)/(ry*.001); m=np.maximum(m,ss(1.05,.95,np.hypot(u,v)))
        return m
    SU=[(76,162,15,17,0),(76,205,9,10,0),(140,218,30,60,.62),(152,274,56,29,-.33)]; SL=[(120,392,14,13,0),(115,361,8,8,0),(170,350,48,21,.62),(196,372,20,33,-.35)]
    for s in(-1,1):
        for nm,out,sp in(('wu',UP,SU),('wl',LO,SL)):
            sd2=poly_sd(smooth([X(*q) for q in out])); r=.0085
            def f(p,sd2=sd2,sp=sp,s=s):
                q=np.stack([-np.abs(p[:,0]),p[:,2]],1); d=sd2(q); hh=.0085+.0045*ss(0,-.03,d)+.0016*spots(sp,q,s); a=np.maximum(d+r,0); b=np.maximum(np.abs(p[:,1]-.040)-hh+r,0); return np.hypot(a,b)-r+np.minimum(np.maximum(d+r,np.abs(p[:,1]-.040)-hh+r),0)
            q=st([X(*z) for z in out]); lo,hi=q.min(0),q.max(0); f.box=((st([lo[0]-.01,.018,lo[1]-.01]),st([hi[0]+.004,.062,hi[1]+.01])) if s<0 else (st([-hi[0]-.004,.018,lo[1]-.01]),st([-lo[0]+.01,.062,hi[1]+.01])))
            def pw(p,n,sp=sp,sd2=sd2,s=s):
                q=np.stack([-np.abs(p[:,0]),p[:,2]],1); d=sd2(q); c=mixc(np.tile(lin('#F0601C'),(len(p),1)),lin('#E2401C'),ss(-.018,.0,d)*.8); return mixc(c,lin('#FDBE18'),spots(sp,q,s))
            surface(P,f,.0022,pw,w1(nm+('L' if s<0 else 'R')))
    finish(P,T+'_Body',mat_vcol(T+'_Skin',.38,.35,.0,.15),arm,bn)
    br=mat(T+'_Ant','#7A421C',.45); gd=mat(T+'_Ball','#F9B51C',.25,.5,coat=.3)
    for s,b in((-1,'antL'),(1,'antR')):
        rigid(tube(f'{T}_Ant{b}',[(s*.012,-.004,.283),(s*.018,-.004,.325),(s*.036,-.004,.360),(s*.056,-.004,.371)],[.0052,.0048,.0044,.0044],br),arm,b); rigid(ball(f'{T}_AB{b}',(s*.063,-.004,.373),(.0205,)*3,gd),arm,b)
    em=[]
    def on(x,z):
        p=st([[x,-1.,H[2]+z]])
        for _ in range(80): p[:,1]+=np.maximum(hf(p),-.01)*.8
        return p[0]
    for s in(-1,1):
        p=on(s*.0395,.0); yaw=math.atan2(s*.0395,.060)*.8; R=np.array(Matrix.Rotation(yaw,3,'Z')); m=eye_mat(f'{T}_Eye{s}','#1A0F0C','#5A2E1C','#0E0807',lid='#FBC51F',line='#4A260E',ir=.86,pr=.60,liner=1.2,sgn=s); o=ball(f'{T}_Eye{s}',p+(0,.004,0),(.0190,.0090,.0250),m,R,48,True); rigid(o,arm,'head'); em.append(m)
        rigid(tube(f'{T}_Brow{s}',[on(s*.030,.036)-(0,.001,0),on(s*.038,.0405)-(0,.001,0),on(s*.047,.037)-(0,.001,0)],[.0011,.0021,.0011],br),arm,'head')
    def mo(s_,o): x=.0185*s_*(1 if o else .75); t=-.0275+.006*np.abs(s_)**1.8; return x,t+H[2],t-(.0215*(1-np.abs(s_)**2.6)**.62 if o else .0017*(1-s_**4)+.0003)+H[2]
    def to(s_,o): x=.0115*s_; b=-.0275-.0205*(1-np.abs(s_*.5)**2.6)**.62+.0015; return x,b+.0095*np.sqrt(np.clip(1-s_**2,0,1))*o+.0004+H[2],b+H[2]
    a=patch(T+'_Mouth',hf,mo,mat(T+'_MI','#7A2412',.5),.0010); b=patch(T+'_Tongue',hf,to,mat(T+'_To','#F4785E',.4),.0018)
    for o in(a,b): o.vertex_groups.new(name='head').add(range(len(o.data.vertices)),1,'REPLACE'); attach(o,arm)
    return dict(arm=arm,eyes=em,mouth=a,tongue=b,B=B,kind='bfly')
def Tr(v): return Matrix.Translation(Vector(v))
def ab(p,R): return Tr(p)@R@Tr(-Vector(p))
def pose(A,at=(0,0,0),yaw=0,roll=0,pitch=0,flap=0,head=(0,0,0),armL=0,armR=0,legs=0,ant=0,scale=1):
    """flap: radians the wings fold back (0 = flat). armL/armR: raise angle."""
    B=A['B']; M={}; Rm=lambda a,x:Matrix.Rotation(a,4,x); root=Tr(at)@Matrix.Scale(scale,4)@ab((0,0,.13),Rm(yaw,'Z')@Rm(roll,'Y')@Rm(pitch,'X')); M['root']=M['body']=root
    M['head']=root@ab(B['head'][0],Rm(head[0],'Z')@Rm(head[1],'X')@Rm(head[2],'Y')); M['legs']=root@ab(B['legs'][0],Rm(legs,'X'))
    for s,q in((-1,'L'),(1,'R')):
        M['wu'+q]=root@ab(B['wu'+q][0],Rm(s*flap,'Z')); M['wl'+q]=root@ab(B['wl'+q][0],Rm(s*flap*.8,'Z')); M['ant'+q]=M['head']@ab(B['ant'+q][0],Rm(ant*(1 if s>0 else .7),'Y')); r=armL if s<0 else armR; M['arm'+q]=root@ab(B['arm'+q][0],Rm(-s*r,'Y'))
    setbones(A['arm'],M)
