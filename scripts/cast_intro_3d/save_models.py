"""Save the kitten, puppy and butterfly as reusable .blend files: python save_models.py <folder>"""
import sys; import quad; from quad import *; import bfly
from px import new_scene
out=sys.argv[1]
for n,k in(('Cat','cat'),('Dog','dog'),('Butterfly','bfly')):
    sc=new_scene(); quad_=build(k) if k!='bfly' else bfly.build(); c=bpy.data.collections.new('CHR_'+n); sc.collection.children.link(c)
    for o in list(sc.collection.objects): sc.collection.objects.unlink(o); c.objects.link(o)
    quad._m.clear()
    bpy.ops.wm.save_as_mainfile(filepath=f'{out}/CHR_{n}_v001.blend',compress=True); print('saved',n)
