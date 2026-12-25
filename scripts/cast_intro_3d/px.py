"""Pax Kids TV cast-intro helpers: smooth-blended (SDF) shapes, mesh fur, eye shader, weighted meshes. Blender 5.3."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes

def lin(h):
    h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mixc(c,col,m): return c*(1-m[:,None])+np.asarray(col)*m[:,None]
def rot(rx=0,ry=0,rz=0):
    return np.array(Matrix.Rotation(rz,3,'Z')@Matrix.Rotation(ry,3,'Y')@Matrix.Rotation(rx,3,'X'))

# ---- signed distance shapes
def ell(c,r,R=None):
    c=np.array(c,float); r=np.array(r,float)
    def f(p):
        q=p-c
        if R is not None: q=q@R
        k0=np.linalg.norm(q/r,axis=1); k1=np.linalg.norm(q/(r*r),axis=1)
        return np.where(k0<1e-6,-r.min(),k0*(k0-1)/np.maximum(k1,1e-9))
    f.box=(c-r.max(),c+r.max()); return f
def cone(a,b,ra,rb,flat=None):
    """Tapered capsule; flat=(axis unit vector, factor) squashes the section along that axis."""
    a=np.array(a,float); b=np.array(b,float)
    def f(p):
        d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); q=p-(a+t[:,None]*d); r=ra+(rb-ra)*t
        if flat is not None:
            ax,fa=flat; s=q@ax; q=q+np.outer(s*(1/fa-1),ax)
        l=np.linalg.norm(q,axis=1); return (l-r)*(1 if flat is None else flat[1])
    m=max(ra,rb); f.box=(np.minimum(a,b)-m,np.maximum(a,b)+m); return f
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def union(fs,ks):
    def f(p):
        d=fs[0](p)
        for g,k in zip(fs[1:],ks): d=smin(d,g(p),k)
        return d
    f.box=(np.min([g.box[0] for g in fs],0),np.max([g.box[1] for g in fs],0)); return f
def cut(f0,g,k):
    def f(p): return -smin(-f0(p),g(p),k)
    f.box=f0.box; return f
def iso(f,h):
    lo=f.box[0]-3*h; hi=f.box[1]+3*h; n=np.ceil((hi-lo)/h).astype(int)
    ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    v,t,_,_=marching_cubes(f(G).reshape(n),0,spacing=(h,)*3); v=v+lo
    e=h*.5; g=np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],1); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9
    a=v[t]; fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    if (fn*g[t[:,0]]).sum()<0: t=t[:,::-1]
    return v,t,g
def snap(f,p,it=6):
    """Move points onto the surface along the gradient."""
    p=p.copy()
    for _ in range(it):
        d=f(p); e=.002; g=np.stack([f(p+np.eye(3)[i]*e)-f(p-np.eye(3)[i]*e) for i in range(3)],1)/(2*e); p-=g*(d/np.maximum((g*g).sum(1),.1))[:,None]
    return p

# ---- a part collects surface plus fur, with colour and bone weights per vertex
class Part:
    def __init__(s): s.v=[];s.t=[];s.c=[];s.n=0;s.w=[]
    def add(s,v,t,c,w):
        s.v.append(v);s.t.append(t+s.n);s.c.append(c);s.w.append(w);s.n+=len(v)
def surface(P,f,h,paint,weight):
    v,t,n=iso(f,h); P.add(v,t,paint(v,n),weight(v)); return v,t,n
def fur(P,v,t,n,paint,weight,flow,N,length,width,lift=.3,rng=None,mask=None,var=.09,f=None):
    """N leaf-shaped tufts lying along flow(p,n). length/width may be functions of p."""
    a=v[t]; ar=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); i=rng.choice(len(t),N,p=ar/ar.sum())
    r=rng.random((N,2)); r=np.where(r.sum(1)[:,None]>1,1-r,r); b=np.c_[1-r.sum(1),r]
    p=(a[i]*b[:,:,None]).sum(1); m=(n[t[i]]*b[:,:,None]).sum(1); m/=np.linalg.norm(m,axis=1)[:,None]
    if mask is not None: k=mask(p)>rng.random(N); p,m=p[k],m[k]
    N=len(p); d=flow(p,m); d=d+rng.normal(0,.16,(N,3)); d-=m*(d*m).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9
    s=np.cross(m,d); L=(length(p) if callable(length) else np.full(N,length))*rng.uniform(.75,1.25,N); W=(width(p) if callable(width) else np.full(N,width))*rng.uniform(.8,1.2,N)
    L=L[:,None];W=W[:,None]; q=p-m*.0015
    A=q+s*W*.5;B=q-s*W*.5; mi=q+d*L*.5+m*L*lift*.62; C=mi+s*W*.5;D=mi-s*W*.5; T=q+d*L+m*L*lift*.55
    K=q+d*L*.5+m*(L*lift*.62+W*.18); K0=q+m*W*.18
    V=np.concatenate([A,B,C,D,T,K,K0]); o=np.arange(N)
    tr=np.concatenate([np.stack(x,1) for x in[(o,o+6*N,o+5*N),(o,o+5*N,o+2*N),(o+6*N,o+N,o+3*N),(o+6*N,o+3*N,o+5*N),(o+2*N,o+5*N,o+4*N),(o+5*N,o+3*N,o+4*N)]])
    col=paint(p,m)*(1+rng.normal(0,var,N))[:,None]; tip=np.clip(col*1.10+.008,0,1); col=np.clip(col,0,1)
    P.add(V,tr,np.concatenate([col*.94,col*.94,col,col,tip,col,col*.94]),np.tile(weight(p),(7,1)))
def mesh(name,v,t,mats=(),c=None,smooth=True):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32); t=np.asarray(t,np.int32); k=t.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel())
    me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,k,dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    if c is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel())
    for m in mats: me.materials.append(m)
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
def finish(P,name,mat,arm,bones):
    v=np.concatenate(P.v);w=np.concatenate(P.w); ob=mesh(name,v,np.concatenate(P.t),[mat],np.concatenate(P.c))
    for j,b in enumerate(bones):
        g=ob.vertex_groups.new(name=b); q=np.round(w[:,j]*20).astype(int)
        for lv in range(1,21):
            idx=np.nonzero(q==lv)[0]
            if len(idx): g.add(idx.tolist(),lv/20,'REPLACE')
    attach(ob,arm); return ob
def attach(ob,arm):
    ob.parent=arm; m=ob.modifiers.new('Armature','ARMATURE'); m.object=arm; return ob
def rigid(ob,arm,bone):
    """Weight a whole object to one bone (its transform is applied first)."""
    bpy.context.view_layer.update(); ob.data.transform(ob.matrix_world); ob.matrix_world=Matrix()
    ob.vertex_groups.new(name=bone).add(range(len(ob.data.vertices)),1,'REPLACE'); return attach(ob,arm)
def armature(name,bones):
    """bones: name -> (head, tail, parent)"""
    ar=bpy.data.armatures.new(name); ob=bpy.data.objects.new(name,ar); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob; bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t,p) in bones.items():
        b=ar.edit_bones.new(n); b.head=h; b.tail=t
        if p: b.parent=ar.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return ob

# ---- materials
def mat(name,col,rough=.6,spec=.3,sheen=0,emit=0,metal=0,coat=0,sss=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*lin(col),1); I['Roughness'].default_value=rough; I['Specular IOR Level'].default_value=spec
    I['Metallic'].default_value=metal; I['Coat Weight'].default_value=coat; I['Sheen Weight'].default_value=sheen
    if emit: I['Emission Color'].default_value=(*lin(col),1); I['Emission Strength'].default_value=emit
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.02,.008,.005); I['Subsurface Scale'].default_value=.6
    return m
def mat_vcol(name,rough=.8,spec=.15,sheen=.2,coat=0):
    m=mat(name,'#ffffff',rough,spec,sheen,coat=coat); nt=m.node_tree; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'
    nt.links.new(a.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); return m
class N:
    """Tiny node-math wrapper so shaders read like formulas."""
    def __init__(s,nt,k): s.nt,s.k=nt,k
    def op(s,o,b=None,c=None):
        n=s.nt.nodes.new('ShaderNodeMath'); n.operation=o
        for i,x in enumerate((s,b,c)):
            if x is None: continue
            if isinstance(x,N): s.nt.links.new(x.k,n.inputs[i])
            else: n.inputs[i].default_value=x
        return N(s.nt,n.outputs[0])
    def __add__(s,b): return s.op('ADD',b)
    def __sub__(s,b): return s.op('SUBTRACT',b)
    def __mul__(s,b): return s.op('MULTIPLY',b)
    def __truediv__(s,b): return s.op('DIVIDE',b)
    def step(s,a,b):
        n=s.nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; s.nt.links.new(s.k,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return N(s.nt,n.outputs[0])
def eye_mat(name,iris='#C97A12',iris_lo='#F2A81E',rim='#5A2E08',lid='#7E86A2',line='#17120F',ir=.62,pr=.42,white='#FFFFFF',liner=.90,sgn=1):
    """Whole eye drawn in the shader on a unit-sphere object: gaze, iris, pupil, highlights, eyelid.
    Values set per frame: Gx, Gz (gaze), Lid (0 open .. 1 closed), Happy (closed line curves up)."""
    m=mat(name,'#ffffff',.16,.5,coat=.4); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeAttribute'); tc.attribute_name='eye'; sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Vector'],sp.inputs[0])
    x,z=N(nt,sp.outputs[0]),N(nt,sp.outputs[2])
    V={}
    for k,d in(('Gx',0),('Gz',0),('Lid',0),('Happy',0)):
        n=nt.nodes.new('ShaderNodeValue'); n.name=k; n.outputs[0].default_value=d; V[k]=N(nt,n.outputs[0])
    def rad(cx,cz,sx=1,sz=1):
        a=(x-cx)*(1/sx); c=(z-cz)*(1/sz); return (a*a+c*c).op('SQRT')
    def mix(c0,c1,f):
        n=nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; nt.links.new(f.k,n.inputs[0])
        for i,c in((6,c0),(7,c1)):
            if isinstance(c,str): n.inputs[i].default_value=(*lin(c),1)
            else: nt.links.new(c,n.inputs[i])
        return n.outputs[2]
    r=rad(V['Gx'],V['Gz'],1,1.08)
    c=mix(iris_lo,iris,(z-V['Gz']).step(-ir*.8,ir*.35)); c=mix(c,rim,r.step(ir*.86,ir*.97)); c=mix(c,'#0B0908',(r.step(pr,pr+.05)*-1)+1)
    c=mix(c,white,r.step(ir,ir+.045))
    e=rad(0,0); up=z.step(-.25,.35); c=mix(c,line,e.step(liner-.02,liner+.03)*up)
    h1=(rad(V['Gx']+.17,V['Gz']+.30).step(.15,.19)*-1)+1; h2=(rad(V['Gx']-.2,V['Gz']-.30).step(.055,.085)*-1)+1; hi=h1.op('MAXIMUM',h2)
    c=mix(c,'#FFFFFF',hi)
    # eyelid edge height goes from the top to a curve near the bottom of the eye
    curve=(x*x)*(V['Happy']*-1.1+.55)-.42+V['Happy']*.55
    edge=(V['Lid']*-1+1)*1.25+V['Lid']*curve
    d=z-edge; lidm=d.step(-.02,.03); on=V['Lid'].step(.01,.05)
    # when closed the part below the line is lid coloured too
    closed=V['Lid'].step(.8,1); cover=(lidm.op('MAXIMUM',closed))*on
    c=mix(c,lid,cover); ln=((d.op('ABSOLUTE').step(.085,.125))*-1+1)*on; c=mix(c,line,ln*((e.step(.93,.99)*-1)+1))
    nt.links.new(c,b.inputs['Base Color'])
    em=(hi*((cover*-1)+1)); nt.links.new(em.k,b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1,1,1,1)
    ro=cover*.6+.16; nt.links.new(ro.k,b.inputs['Roughness']); nt.links.new(((cover*-1)+1).k,b.inputs['Coat Weight'])
    return m
def eyeset(m,gx=0,gz=0,lid=0,happy=0):
    for k,v in(('Gx',gx),('Gz',gz),('Lid',lid),('Happy',happy)): m.node_tree.nodes[k].outputs[0].default_value=v
def ball(name,c,r,m,R=None,seg=48,eye=False):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    v=np.array([x.co for x in me.vertices])
    if eye: a=me.attributes.new('eye','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v.astype(np.float32).ravel())
    v=v*np.array(r)
    if R is not None: v=v@np.asarray(R).T
    me.vertices.foreach_set('co',(v+np.array(c)).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(m)
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
def tube(name,pts,rad,m,n=10,sub=8):
    """Smooth tube through points; rad = number or list."""
    from scipy.interpolate import CubicSpline
    p=np.array(pts,float); k=np.arange(len(p)); u=np.linspace(0,len(p)-1,(len(p)-1)*sub+1); q=CubicSpline(k,p)(u) if len(p)>2 else p[0]+(p[1]-p[0])*u[:,None]
    r=np.interp(u,k,rad if hasattr(rad,'__len__') else [rad]*len(p)); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]
    up=np.array([0,0,1.]) if abs(d[0][2])<.9 else np.array([0,1.,0]); s=np.cross(d,up); s/=np.linalg.norm(s,axis=1)[:,None]+1e-9; o=np.cross(s,d)
    a=np.linspace(0,2*np.pi,n,endpoint=False); v=(q[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*s[:,None]+np.sin(a)[None,:,None]*o[:,None])).reshape(-1,3)
    M=len(q); v=np.concatenate([v,q[:1]-d[:1]*r[0]*.6,q[-1:]+d[-1:]*r[-1]*.6]); t=[]
    for i in range(M-1):
        for j in range(n): A=i*n+j;B=i*n+(j+1)%n; t+=[(A,B,B+n),(A,B+n,A+n)]
    for j in range(n): t+=[((j+1)%n,j,M*n),((M-1)*n+j,(M-1)*n+(j+1)%n,M*n+1)]
    return mesh(name,v,np.array(t),[m])
def patch(name,f,outline,m,off=.0015,rows=14,y0=-1.,arm=None,bone=None,inner=None):
    """Decal on the surface f. outline(s,o)->(x,ztop,zbot) for s in -1..1, o openness. Shape key 'open'."""
    s=np.linspace(-1,1,41); u=np.linspace(0,1,rows); res=[]
    for o in(0,1):
        x,zt,zb=outline(s,o); X=np.repeat(x[:,None],rows,1); Z=zt[:,None]*(1-u)+zb[:,None]*u
        p=np.stack([X.ravel(),np.full(X.size,y0),Z.ravel()],1)
        for _ in range(60): p[:,1]+=np.maximum(f(p),-.01)*.8
        res.append(p-np.array([0,off,0]))
    I=np.arange(41*rows).reshape(41,rows); a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]; q=np.stack([a,d,c,b],-1).reshape(-1,4)
    ob=mesh(name,res[1],q,[m]); ob.shape_key_add(name='Basis'); k=ob.shape_key_add(name='closed'); k.data.foreach_set('co',res[0].astype(np.float32).ravel()); return ob

def look(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def new_scene():
    bpy.ops.wm.read_homefile(use_empty=True); return bpy.context.scene
def setbones(arm,M):
    """M: bone -> armature-space matrix of the bone's movement (rest -> posed). Missing bones follow the parent."""
    D={}
    for b in arm.data.bones:   # parents come first
        par=b.parent; pd=D[par.name] if par else Matrix(); d=M.get(b.name,pd); D[b.name]=d; R=b.matrix_local
        arm.pose.bones[b.name].matrix_basis=R.inverted()@pd.inverted()@d@R
