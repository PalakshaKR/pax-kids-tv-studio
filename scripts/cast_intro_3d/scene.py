"""3D cast intro: shot set-ups, poses and layered rendering.
python scene.py <plates|char|wipe|title> <shot> [first last step pct samples outdir]"""
import sys,os,time,random; from look import *; import jungle,bfly,quad
CUT=[0,45,89,134,178,221,288]; rad=math.radians
R3=lambda a,x:Matrix.Rotation(rad(a),4,x)
#            cam distance, height, target z, seed, options
SHOT=[dict(D=3.8,h=.62,tz=.69,tx=0,seed=1,bush=(.0,.42,1.0)),dict(D=3.55,h=.62,tz=.66,tx=0,seed=2,path=True),dict(D=2.3,h=.36,tz=.375,tx=0,seed=3,bush=(-.62,.18,.62)),
      dict(D=2.7,h=.42,tz=.44,tx=0,seed=4,log=(-.34,.10,.06)),dict(D=1.9,h=.60,tz=.60,tx=0,seed=5),dict(D=4.45,h=.72,tz=.80,tx=0,seed=6)]
def cl(x): return max(0.,min(1.,x))
def sm(x): x=cl(x); return x*x*(3-2*x)
def seg(t,a,b): return cl((t-a)/(b-a))
def back(x,k=1.7): x=cl(x)-1; return x*x*((k+1)*x+k)+1
def mix(a,b,t): return a+(b-a)*t
def arc(t,a,b,h): u=seg(t,a,b); return 4*h*u*(1-u)
def kick(t,a,d,amp): u=(t-a)/d; return amp*math.sin(u*math.pi*2.2)*math.exp(-u*2.6) if u>0 else 0
def blink(t,*at): return max([0]+[1-abs(t-a)/2.2 for a in at if abs(t-a)<2.2])

# ---------- the kids: rotations about each bone's head, given in the character's own axes
def load(n):
    with bpy.data.libraries.load(os.path.join(HERE,f'CHR_{n}_v002.blend')) as (a,b): b.collections=[f'CHR_{n}']
    bpy.context.scene.collection.children.link(b.collections[0]); return bpy.data.objects[f'RIG_{n}']
HERE=os.path.dirname(os.path.abspath(__file__))
def kid(rig,at=(0,0,0),yaw=0,r={},crouch=0,sq=1,scale=1,blink_=0,mouth=0,roll=0):
    M={}; c=rad(crouch); drop=.195*(1-math.cos(c)); q=dict(r)
    def add(b,m): q[b]=m@q[b] if b in q else m
    if crouch:
        for s in'LR': add('thigh.'+s,R3(-crouch,'X')); add('shin.'+s,R3(2*crouch,'X')); add('foot.'+s,R3(-crouch,'X'))
        add('spine',R3(crouch*.35,'X')); add('head',R3(-crouch*.3,'X'))
    root=Matrix.Translation(Vector(at)-Vector((0,0,drop*scale)))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(roll,4,'Y')@Matrix.Diagonal((scale*sq**-.5,scale*sq**-.5,scale*sq,1)); D={}
    for b in rig.data.bones:
        d=D[b.parent.name] if b.parent else root
        if b.name in q: d=d@quad.about(b.head_local,q[b.name])
        D[b.name]=d
    setbones(rig,D); rig['blink']=float(blink_); rig['mouth']=type(rig['mouth'])(mouth); rig.update_tag()
def wave(t,s='R',amt=1,sp=.62):
    """Raised arm plus waving forearm; s = the character's own side."""
    k=1 if s=='R' else -1; w=math.sin(t*sp); return {'upper_arm.'+s:R3(14*amt,'X')@R3(k*74*amt,'Y'),'fore_arm.'+s:R3(k*(35+14*w)*amt,'Y'),'hand.'+s:R3(k*(6+15*math.sin(t*sp-.6))*amt,'Y')}
def run(rig,*a,**k): kid(rig,*a,**k)

def paxy(rig,t,mode=0):
    if mode==0:
        up=seg(t,4,17); x=mix(.0,0,up); y=mix(.55,-.05,sm(up)); z=mix(-.62,0,sm(seg(t,4,9)))+arc(t,4.5,17,.30); air=sm(seg(t,5,8))*(1-sm(seg(t,14,17))); land=max(0,1-abs(t-18.5)/2.5); st=sm(seg(t,20,25)); r={}
        for s,k in(('R',1),('L',-1)): r['upper_arm.'+s]=R3(k*(74*air-10*land),'Y')@R3(12*air,'X'); r['fore_arm.'+s]=R3(k*22*air,'Y'); r['thigh.'+s]=R3(-(42 if k>0 else 18)*air,'X'); r['shin.'+s]=R3((58 if k>0 else 66)*air,'X'); r['foot.'+s]=R3(18*air,'X')
        if st>0: r.update({b:Matrix().lerp(m,st) for b,m in wave(t,'R').items()}); r['upper_arm.L']=R3(-12*st,'Y')
        r['head']=R3(-8*air,'X')@R3(st*(5+3*math.sin(t*.31)),'Y')@R3(st*-4,'Z'); r['spine']=R3(st*3*math.sin(t*.31+.6),'Y')
        kid(rig,(x,y,z),0,r,30*land,1-.10*land+.06*air,1,max(blink(t,33),sm(seg(t,6,8))*0),0)
    else: group_kid(rig,t,-.46,-.02,'R',0,0)
def prag(rig,t,mode=0):
    if mode==0:
        x=mix(-1.75,0,seg(t,-1,15)); h=arc(t,-1,7,.15)+arc(t,7,15,.17); g=1-sm(seg(t,14,16)); ph=(t+1)/8*math.pi; run_=sm(seg(15-t,0,2))
        spin=sm(seg(t,15.5,27)); yaw=rad(62)*(1-sm(seg(t,13,16)))+2*math.pi*spin; tw=math.sin(math.pi*seg(t,15,28)); st=sm(seg(t,27,32)); a=math.cos(ph); r={}
        for s,k in(('R',1),('L',-1)):
            q=a*k; r['thigh.'+s]=R3((-46*max(0,q)+26*max(0,-q))*run_-(4+(26 if k<0 else 0))*tw,'X'); r['shin.'+s]=R3((62*max(0,q)+20)*run_+(46 if k<0 else 0)*tw,'X'); r['foot.'+s]=R3(14*run_,'X')
            r['upper_arm.'+s]=R3((42*q)*run_,'X')@R3(k*(26*run_+40*tw),'Y'); r['fore_arm.'+s]=R3(-28*run_,'X')@R3(k*12*tw,'Y')
        if st>0: r.update({b:Matrix().lerp(m,st) for b,m in wave(t,'R').items()}); r['upper_arm.L']=R3(-24*st,'Y'); r['thigh.L']=R3(-13*st,'Y'); r['foot.L']=R3(-16*st,'X')
        sw=26*tw+kick(t,27,12,16); r['hair.L']=R3(-sw,'Y'); r['hair.R']=R3(sw,'Y'); r['hair.back']=R3(8*run_+10*tw,'X'); r['head']=R3(-7*run_-4*tw,'X')@R3(st*(-5+3*math.sin(t*.3)),'Y'); r['spine']=R3(st*(-3+2*math.sin(t*.3+.5)),'Y')
        land=max(0,1-abs(t-7)/2)+max(0,1-abs(t-15)/2.2)+.5*max(0,1-abs(t-28)/2); kid(rig,(x,-.02,h+.05*tw),yaw,r,20*min(1,land),1-.05*min(1,land),1,blink(t,37),0)
    else: group_kid(rig,t,.24,-.02,'R',2,1)
def hop(t): return arc(t,26,38,.16),max(0,1-abs(t-25)/2.5)+max(0,1-abs(t-39.5)/2.8),sm(seg(t,26,29))*(1-sm(seg(t,35,38)))
def group_kid(rig,t,x,y,s,dl,girl):
    e=back(seg(t,dl*.5,7+dl*.6)); t2=t-dl*.4; h,land,air=hop(t2); r=dict(wave(t+dl*3,s)); o='L' if s=='R' else 'R'; k=1 if o=='R' else -1; sw=math.sin(t*.26+dl)
    r['upper_arm.'+o]=R3(k*(14+64*air),'Y'); r['fore_arm.'+o]=R3(k*20*air,'Y')
    for q in'LR': r['thigh.'+q]=R3(-30*air,'X'); r['shin.'+q]=R3(56*air,'X'); r['foot.'+q]=R3(12*air,'X')
    r['head']=R3(-6*air,'X')@R3((-4 if girl else 4)+3*sw,'Y')@R3(8 if not girl else -5,'Z'); r['spine']=R3(2.5*sw,'Y')
    if girl: r['hair.L']=R3(-6*sw-22*air,'Y'); r['hair.R']=R3(-6*sw+22*air,'Y')
    kid(rig,(x,y,h+arc(t,dl-3,dl+6,.13)),rad(5 if not girl else -4),r,24*min(1,land),1-.07*min(1,land)+.04*air,1,blink(t,20+dl*2,52+dl),0)

def cat(A,t,mode=0):
    if mode==0:
        u=seg(t,4,17); air=sm(seg(t,4,7))*(1-sm(seg(t,14,17))); x=mix(-1.02,0,u); z=mix(-.28,0,sm(seg(t,2,8)))+arc(t,4,17,.22); land=max(0,1-abs(t-18)/3); s=sm(seg(t,20,26)); w=sm(seg(t,26,31)); yaw=rad(62)*(1-sm(seg(t,17,23)))
        pit=rad(26)*math.cos(u*math.pi)*air-rad(12)*land; pr=A['pr'][2]; F={}
        if air>0 or t<4:
            for l,(fy,fz) in dict(FL=(-.17,.10),FR=(-.19,.125),BL=(.22,.07),BR=(.24,.045)).items(): b=A['B'][l+'lo'][1]; v=Vector(b).lerp(Vector((b[0],fy,fz)),max(air,1 if t<4 else 0)); F[l]=tuple(v)
        if land>0 and s<.3: F['FL']=(-.056,-.125,pr);F['FR']=(.056,-.13,pr)
        if w>0: base=Vector((-.043,-.075,pr)); F['FL']=tuple(base.lerp(Vector((-.150+.030*math.sin(t*.62),-.125,.285+.012*math.cos(t*.62))),w))
        q=.5+.5*math.sin(t*.31); pose=dict(at=(x,-.02,z),yaw=yaw,pitch=pit,sit=s,squash=1-.16*land+.05*air+kick(t,24,9,.05),lift=-.035*land*(1-s),head=(-yaw*.72*(1-s)-.05*w,rad(-10*air+6*land),rad(w*(9+4*math.sin(t*.31)))),feet=F,tail=(.5*math.sin(t*.33),-.25*air+.10*math.sin(t*.27)),ears=(.05*math.sin(t*.9)*w+.12*land,-.18*air),pawrot={'FL':Matrix.Identity(4).lerp(R3(20*math.sin(t*.62),'Y')@R3(-84,'X'),w)}); quad.pose(A,**pose); b=blink(t,35); quad.face(A,0,.0,b,0,1)
    else: group_pet(A,t,-1.13,-.12,3,rad(12))
def dog(A,t,mode=0):
    if mode==0:
        k=1.32; pr=A['pr'][2]; x=np.interp(t,[-1,8,20,24],[-1.72,-.80,.10,.12]); g=1-sm(seg(t,7,9)); air=sm(seg(t,8,11))*(1-sm(seg(t,17,20))); land=max(0,1-abs(t-21)/3); s=sm(seg(t,22,28)); w=sm(seg(t,28,33)); yaw=rad(66)*(1-sm(seg(t,20,26))); ph=t*2*math.pi/8
        z=.045*max(0,math.sin(ph))*g+arc(t,8,20,.23); u=seg(t,8,20); F={}
        for l in LEGS:
            b=Vector(A['B'][l+'lo'][1]); p=ph+(0 if l[0]=='F' else 2.3)+(.5 if l[1]=='R' else 0); a=b+Vector((0,-.13*math.cos(p),max(0,math.sin(p))*.085)); c=Vector((b.x,-.25-(.03 if l[1]=='R' else 0),.15)) if l[0]=='F' else Vector((b.x,.31,.10+(.03 if l[1]=='R' else 0)))
            q=b.lerp(a,g).lerp(c,air)
            if (g>0 or air>0) and s<.02: F[l]=tuple(q)
        if land>0 and s<.3: F['FL']=(-.076,-.17,pr);F['FR']=(.076,-.175,pr)
        if w>0: F['FL']=tuple(Vector((-.060,-.099,pr)).lerp(Vector((-.205+.038*math.sin(t*.62),-.165,.340+.016*math.cos(t*.62))),w))
        bk=max(0,1-abs(t-15.5)/2.5)+max(0,1-abs(t-22)/2.5)
        fl=.55*air+.32*g*math.sin(ph-1)+.18*math.sin(t*.62-.8)*w+kick(t,20,12,.5); quad.pose(A,at=(x,-.02,z),yaw=yaw,pitch=rad(20)*math.cos(u*math.pi)*air+rad(6)*math.sin(ph)*g-rad(10)*land,sit=s,squash=1-.14*land+.04*air+kick(t,26,9,.04),lift=-.03*land*(1-s),head=(-yaw*.62*(1-s),rad(-8*air+5*land-7*bk),rad(w*(-8+4*math.sin(t*.31)))),feet=F,tail=(.75*math.sin(t*1.25),.05),ears=(fl,-.35*air),pawrot={'FL':Matrix.Identity(4).lerp(R3(18*math.sin(t*.62),'Y')@R3(-84,'X'),w)}); quad.face(A,0,0,blink(t,37),0,1)
    else: group_pet(A,t,.97,-.12,4,rad(-14))
def group_pet(A,t,x,y,dl,yaw):
    d=A['kind']=='dog'; e=back(seg(t,dl*.5,7+dl*.6)); h,land,air=hop(t-dl*.4); h*=.9; k=1.32 if d else 1; z0=.245*k if d else .245; pr=A['pr'][2]; S=math.sin(t*.62+dl)
    F={'FL':(-.150*k+.030*S,-.127*k,.285+.012*math.cos(t*.62+dl))} if not d else {'FL':(-.205+.038*S,-.165,.340)}
    quad.pose(A,at=(x,y,h+arc(t,dl-3,dl+5,.10)),yaw=yaw,sit=1,squash=1-.10*min(1,land)+.05*air,head=(-yaw*.5,rad(-7*air),rad((8 if not d else -7)+3*math.sin(t*.27+dl))),feet=F,tail=((.8*math.sin(t*1.25) if d else .5*math.sin(t*.33)),.0),ears=((.6*air+.15*S+kick(t,40,12,.4)) if d else .05*S,-.2*air),pawrot={'FL':R3(18*S,'Y')@R3(-84,'X')}); quad.face(A,0,0,blink(t,24+dl*2,48+dl*2),0,1)
def bf(A,t,mode=0):
    fl=.30+.42*math.sin(t*2*math.pi/6.)
    if mode==0:
        u=sm(seg(t,-2,18)); a=(1-u)*4.6; x=.62*(1-u)*math.cos(a)+.0; y=.35*(1-u)*math.sin(a); z=mix(.98,.36,u)+.018*math.sin(t*2*math.pi/6+2)*1.2; w=sm(seg(t,17,22)); face_=1
        bfly.pose(A,at=(x,y-.05,z),yaw=(1-u)*2.2*math.sin(a+.6),roll=rad(-14)*(1-u)*math.cos(a)+rad(9)*w+.05*math.sin(t*.3),pitch=.05,flap=fl,head=(0,0,rad(5*w+3*math.sin(t*.3))),armL=w*(2.0+.32*math.sin(t*.62)),armR=.25*w+.1*math.sin(t*.4),legs=.18*math.sin(t*.5),ant=.14*math.sin(t*.55),scale=1.22)
    else:
        e=sm(seg(t,2,15)); h,_,_=hop(t); bfly.pose(A,at=(mix(1.9,.78,e),-.05,mix(1.35,.80,e)+.035*math.sin(t*.42)+h*.3),yaw=rad(-14),roll=rad(8)+.05*math.sin(t*.3),flap=fl,armL=2.0+.32*math.sin(t*.62),armR=.2,legs=.18*math.sin(t*.5),ant=.14*math.sin(t*.55),scale=1.12)
    quad.face(A,0,0,blink(t,33),0,1)

def camera(sh,sc,dof=True):
    S=SHOT[sh]; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=50; cam.location=(S['tx'],-S['D'],S['h']); look(cam,(S['tx'],0,S['tz'])); cam.data.dof.use_dof=dof; cam.data.dof.focus_distance=S['D']; cam.data.dof.aperture_fstop=1.5*S['D']/3; return cam
def setup(sc,pct,smp,transparent):
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=smp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4
    r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,pct; r.film_transparent=transparent; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA' if transparent else 'RGB'; r.image_settings.compression=15
    r.threads_mode='FIXED'; r.threads=int(os.environ.get('TH','4'))
def hull(P):
    # extreme points in many directions are enough to bound the picture area
    a=np.random.default_rng(0).normal(size=(160,3)); return P[np.unique(np.argmax(P@a.T,axis=0))]
def border(sc,sh):
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in sc.objects:
        if o.type!='MESH' or o.name=='Ground': continue
        e=o.evaluated_get(dg); me=e.data; n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)[::max(1,n//6000)]; M=np.array(e.matrix_world); v=v@M[:3,:3].T+M[:3,3]; v=v[v[:,2]>-.02]
        if len(v): P+=[v,np.stack([v[:,0]+v[:,2]*.47,v[:,1]+v[:,2]*.62,v[:,2]*0],1)]
    r=sc.render; r.use_border=False
    if not P: return
    P=np.concatenate(P); q=np.array([wc(sc,sc.camera,Vector(p))[:2] for p in hull(P)]); lo=np.clip(q.min(0)-.022,0,1); hi=np.clip(q.max(0)+.022,0,1)
    if (hi-lo).min()<=.002: lo,hi=np.array([0,0]),np.array([.02,.02])
    r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_min_y=lo; r.border_max_x,r.border_max_y=hi
def set_(sh):
    S=SHOT[sh]; return jungle.build(S['seed'],path=S.get('path',False),log=S.get('log'))
def main():
    mode=sys.argv[1]; sh=int(sys.argv[2]); a=sys.argv[3:]; sc=new_scene(); S=SHOT[sh]
    if mode=='plates':
        pct,smp,out=int(a[0]),min(14,int(a[1])),a[2]; which=a[3].split(',') if len(a)>3 else ['bg','mid','fg']; P=set_(sh); cam=camera(sh,sc); put=P['put']; k=S['D']/3.55; rng=random.Random(sh); mid=[];fg=[]
        if 'bush' in S:
            x,y,s=S['bush']; mid.append(put('bushA',x,y,s)); mid.append(put('bushC',x+.32*s,y-.05,s*.85)); mid.append(put('bushC',x-.34*s,y-.04,s*.85)); mid.append(put('bushB',x,y+.1,s*.9))
        for s in(-1,1):   # soft leaves framing the lower corners, close to the lens
            for q in range(3): fg.append(put('broad' if q else 'fern',s*(.86+.10*q)*k,-S['D']*(.50+.03*q),.42*k,rz=rng.random()*6,z=S['h']-.60*k-.02*q))
        for o in sc.objects:
            if o.name.startswith('grass') and o.location.y<-.30*k: fg.append(o)
        for w in which:
            L={'bg':None,'mid':mid,'fg':fg}[w]
            if L==[]: continue
            setup(sc,pct,smp,w!='bg'); st=set(o.name for o in mid+fg) if L is None else set(o.name for o in L)
            for o in sc.objects:
                if o.type!='MESH': continue
                i=o.name in st; o.hide_render=False; o.visible_camera=not i if L is None else (i or o.name=='Ground'); o.is_holdout=bool(L is not None and o.name=='Ground')
                if L is None and i: o.hide_render=True
            sc.render.filepath=f'{out}/{w}{sh}.png'; t0=time.time(); bpy.ops.render.render(write_still=True); print('TIME',w,sh,time.time()-t0,flush=True)
    elif mode=='char':
        f0,f1,step,pct,smp,out=int(a[0]),int(a[1]),int(a[2]),int(a[3]),int(a[4]),a[5]; set_(sh); keep=('Ground',)
        for o in list(sc.objects):
            if o.type=='MESH' and o.name not in keep: bpy.data.objects.remove(o)
        g=bpy.data.objects['Ground']; g.is_shadow_catcher=True; g.data.materials[0]=mat('Bounce','#D6D0C2',.95,.05); e=sc.world.node_tree.nodes['Color Ramp'].color_ramp.elements; e[0].color=(*lin('#F3EEE2'),1); e[1].color=(*lin('#F1F5F6'),1); e[2].color=(*lin('#EAF3F6'),1)
        for m in bpy.data.materials: pass
        camera(sh,sc,False); setup(sc,pct,smp,True); act=[]; NOSSS=1
        if sh in(0,5): p=load('Paxy'); act.append(lambda t,m:paxy(p,t,m))
        if sh in(1,5): q=load('Prag'); act.append(lambda t,m:prag(q,t,m))
        if sh in(2,5): c=build('cat'); act.append(lambda t,m:cat(c,t,m))
        if sh in(3,5): d=build('dog'); act.append(lambda t,m:dog(d,t,m))
        if sh in(4,5): b=bfly.build(); act.append(lambda t,m:bf(b,t,m))
        sc.cycles.max_bounces=2; sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=1; sc.cycles.adaptive_threshold=.06; sc.cycles.adaptive_min_samples=8; sc.cycles.denoising_quality='BALANCED'
        for m in bpy.data.materials:
            b_=m.node_tree and m.node_tree.nodes.get('Principled BSDF')
            if b_: b_.inputs['Subsurface Weight'].default_value=0
        for f in range(f0,f1+1,step):
            fn=f'{out}/c_{f:04d}.png'
            if os.path.exists(fn): continue
            for x in act: x(f-CUT[sh],1 if sh==5 else 0)
            border(sc,sh); sc.render.filepath=fn; t0=time.time(); bpy.ops.render.render(write_still=True); print('TIME',f,round(time.time()-t0,1),flush=True)
if __name__=='__main__' and sys.argv[1]=='title':
    from fontTools.ttLib import TTFont
    names=[('PAXY','#FFC51F'),('PRAG','#FF7CC4'),('KITTY','#7CC4FF'),('PUPPY','#FFA54A'),('BUTTERFLY','#8EDB45')]; i=int(sys.argv[2]); word,col=names[i]; out=sys.argv[3]; sc=new_scene()
    tf=TTFont('Titan.ttf'); cm=tf.getBestCmap(); hm=tf['hmtx']; U=tf['head'].unitsPerEm; F=bpy.data.fonts.load(os.path.join(HERE,'Titan.ttf')); adv=[hm[cm[ord(c)]][0]/U*1.06 for c in word]; X=np.cumsum([0]+adv); W=X[-1]
    front=mat('F',col,.28,.5,coat=.5); side=mat('S',col,.4); navy=mat('N','#1B1F6B',.4,.4); wh=mat('Wh','#FFFFFF',.4); L=[]
    for k,c in enumerate(word):
        e=bpy.data.objects.new('e',None); sc.collection.objects.link(e); cx=X[k]+adv[k]/2-W/2; e['x']=cx; L.append(e)
        for off,ex,y,m in((0,.075,0,front),(.045,.07,.05,navy),(.075,.05,.10,wh)):
            t=bpy.data.curves.new('t','FONT'); t.body=c; t.font=F; t.align_x='CENTER'; t.align_y='CENTER'; t.extrude=ex; t.bevel_depth=.022 if off==0 else .01; t.bevel_resolution=3; t.offset=off-(.018 if off==0 else 0); t.materials.append(m); o=bpy.data.objects.new('t',t); o.parent=e; o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); sc.collection.objects.link(o)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=W+.6; cam.location=(.0,-6,.9); look(cam,(0,0,0)); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.lights.new('s','SUN'); l.energy=2.4; l.angle=.15; o=bpy.data.objects.new('s',l); o.rotation_euler=(rad(48),rad(-14),rad(-20)); sc.collection.objects.link(o)
    setup(sc,100,16,True); sc.view_settings.view_transform='Khronos PBR Neutral'; sc.render.resolution_x=int((W+.6)*250); sc.render.resolution_y=int(1.5*250)
    for f in range(0,10+2*len(word)):
        for k,e in enumerate(L):
            p=back(seg(f,k*1.0,k*1.0+7),2.4); e.scale=(max(p,.001),)*3; e.location=(e['x'],0,.05*math.sin(k*1.9)+(1-min(p,1))*-.2); e.rotation_euler=(0,rad(5*math.sin(k*2.3))+(1-p)*.6,0)
        sc.render.filepath=f'{out}/n{i}_{f:02d}.png'; bpy.ops.render.render(write_still=True)
elif __name__=='__main__' and sys.argv[1]=='wipe':
    out=sys.argv[3]; sc=new_scene(); rng=np.random.default_rng(9); LM=mat_vcol('Leaf',.42,.4,0); G=jungle.G; pal=[('d','m'),('m','l'),('t','m'),('m','y'),('d','l')]; pr=[]
    for p in pal: V,Fc,C=jungle.leafmesh('',.80,.40,G[p[0]],G[p[1]],None,.25,.16,14,.01); o=mesh('l',V,Fc,[LM],C); pr.append(o.data); bpy.data.objects.remove(o)
    root=bpy.data.objects.new('r',None); sc.collection.objects.link(root)
    for y,(nx,ny) in((0,(9,6)),(.35,(9,6)),(.7,(10,7))):
        for a in range(nx):
            for b in range(ny):
                o=bpy.data.objects.new('l',pr[rng.integers(5)]); o.parent=root; o.location=((a-(nx-1)/2)*.29+rng.normal(0,.05),y+rng.normal(0,.08),(b-(ny-1)/2)*.27+rng.normal(0,.05)); o.rotation_euler=(rad(90)+rng.normal(0,.25),rng.normal(0,.2)+rng.uniform(-1.1,1.1)-1.4,rng.normal(0,.25)); s=rng.uniform(.8,1.15); o.scale=(s,s,s); sc.collection.objects.link(o)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=1.92; cam.location=(0,-6,0); look(cam,(0,0,0)); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.95,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    l=bpy.data.lights.new('s','SUN'); l.energy=3; l.angle=.1; o=bpy.data.objects.new('s',l); o.rotation_euler=(rad(50),rad(-25),0); sc.collection.objects.link(o); setup(sc,60,8,True); sc.view_settings.view_transform='Khronos PBR Neutral'
    for f in range(12):
        u=(f-5.5)/5.5; root.location=(2.45*(.62*u+.38*u**3),0,0); root.rotation_euler=(0,.10*u,0); sc.render.filepath=f'{out}/w_{f:02d}.png'; bpy.ops.render.render(write_still=True)
elif __name__=='__main__': main()
