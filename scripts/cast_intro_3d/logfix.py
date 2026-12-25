import sys; sys.argv=['x']; from scene import *
from px import *
sc=new_scene(); S=SHOT[3]; set_(3); camera(3,sc); setup(sc,100,16,True); L=.70; r0=.098; n=96; m=150; rng=np.random.default_rng(3)
a=np.linspace(0,2*np.pi,n,endpoint=False); x=np.linspace(-L/2,L/2,m); X,A=np.meshgrid(x,a,indexing='ij'); g=.045*np.sin(9*A+3*np.sin(X*7))+.03*np.sin(21*A+X*9+2*np.sin(X*23)); mo=ss(.30,.62,np.sin(A)+.16*np.sin(X*23+1)+.10*np.sin(X*51+A*3)); r=r0*(1+g*(1-mo)+.09*mo+.02*mo*np.sin(X*90)*np.sin(A*30)); e=1-.10*ss(L/2-.02,L/2,np.abs(X)); r=r*e
V=np.stack([X,r*np.cos(A),r*np.sin(A)],-1).reshape(-1,3); I=np.arange(n*m).reshape(m,n); F=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4)
c=mixc(np.tile(lin('#6A3F22'),(n*m,1)),lin('#A8713F'),np.clip(g.ravel()*9+.5,0,1)); c=mixc(c,lin('#6FBF3C'),mo.ravel()); c=c*(1+.10*np.sin(X.ravel()*70)*np.sin(A.ravel()*25)*mo.ravel())[:,None]
VM=mat_vcol('LogM',.8,.15,.1); P=mesh('NewLog',V,F,[VM],c); O=[P]
for s in(-1,1):
    k=40; rr=np.linspace(1,.01,k); q=np.concatenate([np.stack([np.full(n,s*(L/2+.006*math.sin(min(1,i/6)*1.57))),r[-1 if s>0 else 0]*u*np.cos(a),r[-1 if s>0 else 0]*u*np.sin(a)],1) for i,u in enumerate(rr)]); u=np.repeat(rr,n); ring=.5+.5*np.sin(u*34); cc=mixc(np.tile(lin('#F0CF98'),(len(u),1)),lin('#D29C5C'),ring*.8); cc=mixc(cc,lin('#6A3F22'),ss(.90,.95,u)); I=np.arange(n*k).reshape(k,n); O.append(mesh('End',q,np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4)[:,::s],[VM],cc))
lx,ly,rz=S['log']
for o in O: o.location=(lx,ly,r0*.93); o.rotation_euler=(0,0,rz+.03)
keep=set(o.name for o in O)|{o.name for o in sc.objects if o.type=='MESH' and (o.name.startswith(('grass','flower')) and -.2<o.location.y<.10 and abs(o.location.x-lx)<.5)}
for o in sc.objects:
    if o.type=='MESH': o.visible_camera=o.name in keep or o.name=='Ground'; o.is_holdout=o.name=='Ground'
bpy.data.objects['Log'].hide_render=True
for o in sc.objects:
    if o.name.startswith('LogEnd'): o.hide_render=True
sc.render.filepath='pl/mid3.png'; bpy.ops.render.render(write_still=True)
