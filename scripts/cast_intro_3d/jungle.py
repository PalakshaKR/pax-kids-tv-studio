"""Bright storybook jungle clearing. Characters stand at the origin, camera looks along +Y."""
from px import *
G=dict(d='#1F7A3A',m='#36A046',l='#6CC644',t='#1D8A6A',y='#A6DA4A')
def leafmesh(name,L,W,col0,col1,m,curl=.35,fold=.18,n=9,wave=0,rib='#C8EE8A'):
    u=np.linspace(0,1,n); w=W*np.sin(np.pi*u**.78)**.9*.5; w[0]=W*.03; w[-1]=0; V=[];C=[]
    z=L*(.0*u-curl*u**2.0); y=L*(u-.18*curl*u**3)
    for sx in(-1,-.5,-.035,.035,.5,1):
        V.append(np.stack([w*sx if abs(sx)>.1 else np.full(n,sx*W*.55)*(1-u*.8),y,z+np.abs(sx)*w*fold*2+ (wave*W*np.sin(u*22+sx*2)*abs(sx) if wave else 0)+(.012*W if abs(sx)<.1 else 0)],1)); c=lin(col0)*(1-u[:,None])+lin(col1)*u[:,None]; C.append(c*(1.0 if abs(sx)>.1 else 1)+(lin(rib)-c)*(.65 if abs(sx)<.1 else 0))
    V=np.concatenate(V);C=np.concatenate(C); I=np.arange(6*n).reshape(6,n); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); return V,q,C
class Bag:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.n=0
    def add(s,V,F,Cc,M=None,tint=1):
        if M is not None: M=np.array(M); V=V@M[:3,:3].T+M[:3,3]
        s.v.append(V);s.f.append(F+s.n);s.c.append(np.clip(Cc*tint,0,1));s.n+=len(V)
    def ob(s,name,m): return mesh(name,np.concatenate(s.v),np.concatenate(s.f),[m],np.concatenate(s.c))
def Mx(loc,rz=0,rx=0,ry=0,s=1): return Matrix.Translation(loc)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y')@Matrix.Scale(s,4)
def leafmat(name,tr=.35):
    m=mat_vcol(name,.42,.4,0); nt=m.node_tree; b=nt.nodes['Principled BSDF']; o=nt.nodes['Material Output']; t=nt.nodes.new('ShaderNodeBsdfTranslucent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=tr
    a=[n for n in nt.nodes if n.type=='VERTEX_COLOR'][0]; nt.links.new(a.outputs[0],t.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(t.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); return m
def protos():
    rng=np.random.default_rng(5); LM=leafmat('Leaf'); VM=mat_vcol('Prop',.7,.2,.1); P={}
    def hide(o): 
        me=o.data; bpy.data.objects.remove(o); return me
    pal=[('d','m'),('m','l'),('t','m'),('m','y'),('d','l')]
    def cluster(name,N,L,W,spread,up,pals,flowers=0,curl=.35):
        b=Bag()
        for i in range(N):
            r=spread*math.sqrt(rng.random()); a=rng.random()*6.283; h=(1-(r/spread)**2)*up*rng.uniform(.25,1); p=pals[rng.integers(len(pals))]; k=rng.uniform(.75,1.2)
            V,F,C_=leafmesh('',L*k,W*k,G[p[0]],G[p[1]],None,curl*rng.uniform(.5,1.4)); b.add(V,F,C_,Mx((r*math.cos(a),r*math.sin(a),h),a-math.pi/2+rng.normal(0,.5),rng.uniform(.2,1.15)*(1-.4*r/spread)+.1,rng.normal(0,.3)),rng.uniform(.8,1.15))
        for i in range(flowers):
            r=spread*math.sqrt(rng.random())*.9; a=-rng.random()*3.14; h=(1-(r/spread)**2)*up+L*.35; flower(b,(r*math.cos(a),r*math.sin(a)-.03,h),rng.uniform(.8,1.2)*.040,rng,(-.9,0))
        P[name]=hide(b.ob(name,LM))
    def flower(b,loc,s,rng,tilt):
        col=[('#F06FB0','#FFD23E'),('#FFC22E','#E8802A'),('#B78AF0','#FFE066'),('#FF8A6A','#FFE066')][rng.integers(4)]; M0=Mx(loc,rng.normal(0,.4),tilt[0]+rng.normal(0,.25)+1.57-.5,0,s)
        for k in range(5):
            u=np.linspace(0,1,6); w=np.sin(np.pi*u**.7)**.7*.44; w[0]=.1; V=np.concatenate([np.stack([w*q,u*1.05,.25*u**2+abs(q)*.08],1) for q in(-1,0,1)]); I=np.arange(18).reshape(3,6); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); C_=np.tile(lin(col[0]),(18,1))*(.75+.35*np.tile(u,3))[:,None]; b.add(V,F,C_,M0@Matrix.Rotation(k*1.2566,4,'Z'))
        t=np.linspace(0,6.283,9)[:-1]; V=np.concatenate([np.stack([r*np.cos(t),r*np.sin(t),np.full(8,z)],1) for r,z in((.30,.05),(.26,.17),(.10,.24),(.001,.25))]); I=np.arange(32).reshape(4,8); F=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4); b.add(V,F,np.tile(lin(col[1]),(32,1)),M0)
    cluster('bushA',120,.24,.115,.42,.36,pal,7); cluster('bushB',120,.27,.13,.46,.42,[('t','m'),('d','m'),('d','t')],4); cluster('bushC',90,.20,.10,.32,.26,[('m','l'),('m','y'),('l','y')],6)
    b=Bag()                                                    # big broad-leaf plant
    for i in range(11): a=i*2.4; V,F,C_=leafmesh('',rng.uniform(.65,.95),rng.uniform(.26,.34),G['d'],G['l'],None,.55,.14,14,.02); b.add(V,F,C_,Mx((.04*math.cos(a),.04*math.sin(a),.05+.02*i),a,rng.uniform(.75,1.2)),rng.uniform(.8,1.1))
    P['broad']=hide(b.ob('broad',LM)); b=Bag()                 # fern
    for i in range(12):
        a=i*2.4; el=rng.uniform(.6,1.15); L=rng.uniform(.45,.62)
        for k in range(1,15):
            u=k/15; pos=Matrix.Rotation(a,4,'Z')@Vector((0,L*u*math.cos(el*(1-u*.7)),L*u*math.sin(el)-L*.5*u*u))
            for s in(-1,1): V,F,C_=leafmesh('',.17*math.sin(math.pi*min(1,u*.9+.12))+.02,.040,G['m'],G['l'],None,.3,.1,5); b.add(V,F,C_,Matrix.Translation(pos)@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-s*1.15,4,'Z')@Matrix.Rotation(-.1,4,'X'),rng.uniform(.9,1.1))
    P['fern']=hide(b.ob('fern',LM)); b=Bag()
    for i in range(22): V,F,C_=leafmesh('',rng.uniform(.05,.12),.011,G['m'],G['y'],None,.5,.1,5,rib=G['l']); b.add(V,F,C_,Mx((rng.normal(0,.022),rng.normal(0,.022),0),rng.random()*6.28,rng.uniform(.8,1.45)),rng.uniform(.85,1.15))
    P['grass']=hide(b.ob('grass',LM)); b=Bag(); flower(b,(0,0,.05),.030,rng,(-.5,0)); 
    for i in range(5): V,F,C_=leafmesh('',.07,.022,G['m'],G['l'],None,.4,.1,5); b.add(V,F,C_,Mx((0,0,0),i*1.25,.6))
    P['flowerA']=hide(b.ob('flowerA',LM)); b=Bag(); flower(b,(0,0,.05),.027,np.random.default_rng(11),(-.5,0)); P['flowerB']=hide(b.ob('flowerB',LM))
    # hanging canopy: leaves pointing down
    b=Bag()
    for i in range(46): p=pal[rng.integers(5)]; k=rng.uniform(.8,1.25); V,F,C_=leafmesh('',.42*k,.20*k,G[p[0]],G[p[1]],None,.25); b.add(V,F,C_,Mx((rng.normal(0,.5),rng.normal(0,.22),rng.normal(0,.16)),rng.random()*6.28,-rng.uniform(.6,1.4)),rng.uniform(.75,1.1))
    P['canopy']=hide(b.ob('canopy',LM)); b=Bag()                # vine
    pts=[]; 
    for i in range(40): u=i/39; pts.append((.06*math.sin(u*7),.03*math.cos(u*5),-1.25*u))
    o=tube('tmp',pts[::4],.009,VM,6,4); v=np.array([x.co for x in o.data.vertices]); f=np.array([[*p.vertices,p.vertices[-1]] if len(p.vertices)==3 else p.vertices for p in o.data.polygons]); hide(o)
    for i in range(1,40):
        V,F,C_=leafmesh('',.095,.055,G['m'],G['l'],None,.4,.12,6); b.add(V,F,C_,Mx(pts[i],i*2.4,-.5),rng.uniform(.85,1.15))
        if i%7==3: flower(b,(pts[i][0],pts[i][1]-.03,pts[i][2]),.034,rng,(-.6,0))
    P['vine']=hide(b.ob('vine',LM)); P['_vm']=VM; P['_lm']=LM; return P
def trunk(name,r,h,m,seed,col='#8A5A34',col2='#5E3A20',fade=None,fa=0):
    rng=np.random.default_rng(seed); n,k=56,40; a=np.linspace(0,2*np.pi,n,endpoint=False); z=np.linspace(0,1,k)**1.4*h; ph=rng.random(4)*6
    V=[];C_=[]
    for zz in z:
        fl=1+1.1*math.exp(-zz/.28); g=1+.16*np.exp(-zz/.5)*np.cos(5*a+ph[0])+.05*np.sin(9*a+ph[1]+zz*1.3)+.035*np.sin(17*a+ph[2]-zz*2.)
        rr=r*fl*g*(1-.10*zz/h); cx=.10*math.sin(zz*.8+ph[3]); V.append(np.stack([cx+rr*np.cos(a),rr*np.sin(a),np.full(n,zz-.05)],1)); t=np.clip((g-.93)/.14,0,1); c=lin(col2)*(1-t[:,None])+lin(col)*t[:,None]; moss=ss(.55,.05,np.full(n,zz)+.25*np.sin(a*3+ph[1]))*.75; c=c*(1-moss[:,None])+lin('#5DA83E')*moss[:,None]; C_.append(c)
    C_=np.concatenate(C_)
    if fade is not None: C_=C_*(1-fa)+lin(fade)*fa
    I=np.arange(n*k).reshape(k,n); F=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4); return mesh(name,np.concatenate(V),F,[m],C_)
def gh(x,y): return .035*np.sin(x*1.1+.5)*np.cos(y*.9)*ss(.6,2,np.hypot(x,y))+.10*ss(1.6,5,y)*(1+.4*np.sin(x*.9))+.10*ss(2.0,5,np.abs(x))
def build(seed=1,open_=1.0,path=False,log=None,trees=((-1.75,2.3,.17),(1.9,2.7,.19),(-.55,4.2,.16),(.95,4.8,.15),(-2.9,3.6,.2),(3.1,4.0,.22)),wide=1.0,front=True):
    rng=np.random.default_rng(seed); P=protos(); sc=bpy.context.scene; VM=P['_vm']
    def put(k,x,y,s=1,rz=None,z=None,rx=0,ry=0):
        o=bpy.data.objects.new(k,P[k]); o.location=(x,y,gh(x,y) if z is None else z); o.scale=(s*rng.uniform(.92,1.08),s*rng.uniform(.92,1.08),s*rng.uniform(.9,1.1)); o.rotation_euler=(rx,ry,rng.random()*6.28 if rz is None else rz); sc.collection.objects.link(o); o['y']=y; return o
    # ground
    n=170; X=np.linspace(-9,9,n); Y=np.concatenate([np.linspace(-6,3,120),np.linspace(3.1,16,50)]); GX,GY=np.meshgrid(X,Y,indexing='ij'); Z=gh(GX,GY); x,y=GX.ravel(),GY.ravel()
    c=lin('#63B53C')*(1+.10*np.sin(x*3.1+np.sin(y*2.3))+.08*np.sin(y*4.7+x*1.9))[:,None]; c=mixc(c,lin('#9AD84E'),ss(1.6,.2,np.hypot(x/1.5,y))*.45)
    if path: w=.42+.05*np.sin(y*3)-.02*y; q=ss(w+.06,w-.03,np.abs(x-.10*np.sin(y*.9)-.02)); c=mixc(c,lin('#E3BC84')*1,q*.95)
    c=mixc(c,lin('#BFE77A'),ss(4,11,y)*.8); I=np.arange(n*len(Y)).reshape(n,-1); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); g=mesh('Ground',np.stack([x,y,Z.ravel()],1),F,[mat_vcol('GroundM',.95,.05,.3)],c)
    # grass and little flowers
    for i in range(int(900*wide)):
        x=rng.normal(0,1.9)*wide; y=rng.uniform(-1.3,3.4)
        if path and abs(x-.1*math.sin(y*.9))<.46-.02*y: continue
        if math.hypot(x/1.2,y*1.6)<.30 and rng.random()<.7: continue
        put('grass',x,y,rng.uniform(.55,1.25)*(.55 if math.hypot(x,y)<.6 else 1))
    for i in range(int(46*wide)):
        x=rng.normal(0,1.6)*wide; y=rng.uniform(-.7,2.2)
        if abs(x)<.45 and y<.6: continue
        put('flowerA' if i%2 else 'flowerB',x,y,rng.uniform(.8,1.4))
    # bush wall behind and at the sides
    for i in range(int(17*wide)): x=(-1+2*i/(17*wide-1))*3.2*wide+rng.normal(0,.08); y=1.75+.35*rng.random()-.18*abs(x)+(.25 if abs(x)<.5 else 0); put(('bushA','bushB','bushC')[i%3],x,y,rng.uniform(.85,1.2))
    for i in range(12): put(('bushB','broad','fern')[i%3],rng.uniform(-3.8,3.8)*wide,rng.uniform(2.5,3.6),rng.uniform(1.,1.45))
    for s in(-1,1):
        put('fern',s*(1.15*open_+rng.uniform(0,.15)),.65,.85); put('broad',s*(1.75*open_+rng.uniform(0,.2)),1.0,.8); put('bushC',s*(1.55*open_),.35,.8)
    for i,(x,y,r) in enumerate(trees):
        o=trunk(f'Trunk{i}',r,5,VM,seed*10+i); o.location=(x,y,gh(x,y)); 
        for k in range(2): put('vine',x+rng.uniform(-.5,.5),y-.25-r,rng.uniform(.8,1.2),z=2.55+rng.uniform(-.1,.3))
    # misty far trees fade to light green
    for i in range(40): y=rng.uniform(6,13); x=rng.uniform(-7,7); f=np.clip((y-3.5)/9.5,0,1); o=trunk(f'Far{i}',rng.uniform(.13,.26),7,VM,100+i,'#8FA060','#6F8A50','#CDEB9A',.35+.55*f); o.location=(x,y,gh(x,y))
    for i in range(16): put('bushA',rng.uniform(-6,6),rng.uniform(5,8),rng.uniform(1.3,1.9))
    # canopy along the top
    for i in range(16): put('canopy',rng.uniform(-3.4,3.4)*wide,rng.uniform(1.2,3.6),rng.uniform(.8,1.2),z=rng.uniform(1.95,2.35))
    if log is not None:
        r=.085; L=.62; k=26; a=np.linspace(0,2*np.pi,k,endpoint=False); xs=np.linspace(-L/2,L/2,18); V=np.concatenate([np.stack([np.full(k,x),r*(1+.05*np.sin(7*a+x*3)+.03*np.sin(13*a))*np.cos(a),r*(1+.05*np.sin(7*a+x*3)+.03*np.sin(13*a))*np.sin(a)],1) for x in xs]); I=np.arange(18*k).reshape(18,k); F=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4)
        up=np.tile(np.sin(a),18); C_=lin('#8A5A34')*(1+.25*np.tile(np.sin(7*a),18))[:,None]; C_=mixc(C_,lin('#69B83E'),ss(.35,.62,up+.15*np.sin(V[:,0]*40))); lo=mesh('Log',V,F,[VM],C_); lo.location=(log[0],log[1],r*.9); lo.rotation_euler=(0,0,log[2])
        for s in(-1,1):
            q=[];cc=[]
            for rr,cl in((1.0,'#8A5A34'),(.92,'#E9C48A'),(.7,'#D9A866'),(.66,'#E9C48A'),(.42,'#D9A866'),(.38,'#E9C48A'),(.02,'#D9A866')): q.append(np.stack([np.full(k,s*(L/2+.004)),r*rr*np.cos(a),r*rr*np.sin(a)],1)); cc.append(np.tile(lin(cl),(k,1)))
            I=np.arange(7*k).reshape(7,k); F=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4); e=mesh('LogEnd',np.concatenate(q),F,[VM],np.concatenate(cc)); e.parent=lo
        for dx,s in((-.40,1),(-.47,.7)):
            st=tube('MStem',[(log[0]+dx,log[1]-.05,0),(log[0]+dx,log[1]-.05,.06*s)],.014*s,mat('MS','#F6EBD8',.6)); f_=lambda p,s=s:np.maximum(ell((log[0]+dx,log[1]-.05,.055*s),(.042*s,.042*s,.036*s))(p),.052*s-p[:,2]); f_.box=ell((log[0]+dx,log[1]-.05,.055*s),(.045*s,)*3).box; v,t,_=iso(f_,.003); q=(v-(log[0]+dx,log[1]-.05,.055*s))/s; d=np.min([np.linalg.norm(q-np.array(z),axis=1) for z in((0,-.036,.018),(-.026,-.02,.024),(.027,-.018,.024),(.006,-.008,.037),(-.036,.0,.010),(.038,.0,.010))],0); mesh('MCap',v,t,[mat_vcol('MC',.35,.4,0)],mixc(np.tile(lin('#E23A30'),(len(v),1)),lin('#FFF6EA'),ss(.0095,.0075,d)))
    # light
    sc.view_settings.view_transform='Khronos PBR Neutral'; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0]); e=rp.color_ramp.elements; e.new(.3); e[0].position=.0; e[0].color=(*lin('#F4FAC8'),1); e[1].position=.12; e[1].color=(*lin('#D2F0B4'),1); e[2].position=.32; e[2].color=(*lin('#AEE0BC'),1); bg.inputs[1].default_value=1.0
    def L(t,loc,e,col,at,**k):
        l=bpy.data.lights.new(t,t); l.energy=e; l.color=lin(col); [setattr(l,a,b) for a,b in k.items()]; o=bpy.data.objects.new(t,l); o.location=loc; look(o,at); sc.collection.objects.link(o); return o
    L('SUN',(-2.2,-2.6,5),2.9,'#FFF6E6',(0,.3,0),angle=.10); L('AREA',(2.6,3.2,3.0),110,'#FFF6C8',(0,0,.5),size=2.2); L('AREA',(1.8,-3.2,1.6),44,'#FFF6FA',(0,0,.5),size=2.5)
    P['put']=put; return P
