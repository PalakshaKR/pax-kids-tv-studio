import sys,time; from quad import *
def studio(sc,H=700,W=700,smp=24):
    sc.render.engine='CYCLES'; sc.cycles.samples=smp; sc.cycles.use_denoising=True; sc.cycles.device='CPU'; sc.cycles.max_bounces=4; sc.render.resolution_x=W; sc.render.resolution_y=H
    sc.view_settings.view_transform='Khronos PBR Neutral'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.95,.97,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
    for loc,e,s in(((-1.8,-2.6,2.6),75,2),((2.4,-1.6,1.4),22,2),((.8,2.4,2.4),60,1.5)):
        l=bpy.data.lights.new('a','AREA'); l.energy=e*.8; l.size=s; o=bpy.data.objects.new('a',l); o.location=loc; look(o,(0,0,.3)); sc.collection.objects.link(o)
    mesh('floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],np.array([[0,1,2,3]]),[mat('fl','#F2F2F4',.9)])
    cd=bpy.data.cameras.new('c'); cd.lens=85; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; return cam
def shot(cam,out,ang,t,d,h=.10):
    a=math.radians(ang); t=Vector(t); cam.location=t+Vector((math.sin(a)*d,-math.cos(a)*d,h)); look(cam,t); bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    k=sys.argv[1]; sc=new_scene(); cam=studio(sc); t0=time.time(); A=build(k); print('built',time.time()-t0,sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'))
    z=1.35 if k=='dog' else 1; pose(A); face(A); t0=time.time(); shot(cam,f'/tmp/w/{k}_a.png',0,(0,0,.26*z),1.75*z); print('r',time.time()-t0)
    shot(cam,f'/tmp/w/{k}_b.png',50,(0,0,.26*z),1.75*z)
    pose(A,sit=1,head=(0,.0,.12),feet={'FL':(-.13*z,-.12*z,.25*z)},pawrot={'FL':Rx(math.radians(-85))}); shot(cam,f'/tmp/w/{k}_c.png',0,(0,0,.26*z),1.75*z)
    face(A,lid=1,happy=1); pose(A,sit=1); shot(cam,f'/tmp/w/{k}_d.png',35,(0,0,.26*z),1.75*z)
