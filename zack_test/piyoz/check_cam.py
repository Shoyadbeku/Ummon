"""Kamera biror ob'ekt ichiga kirib qolgan kadrlarni topish (qora/bir xil rangli kadr).

ZACK_ASSETS=/assets python3 check_cam.py SHOT  ->  RESULT shot [(kadr, [ob'ektlar]), ...]
Eslatma: ray_cast hide_render ni hisobga olmaydi.
"""
import sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import shots as S
shot=int(sys.argv[1]); a,b=S.SHOTS[shot]
sc=S.build(shot); bad=[]
for f in range(a,b+1):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    p=sc.camera.matrix_world.translation.copy(); n=0; names=set()
    for d in [Vector((0,0,1)),Vector((0,0,-1)),Vector((1,0,0)),Vector((-1,0,0)),Vector((0,1,0)),Vector((0,-1,0))]:
        hit,loc,nn,i,ob,m=sc.ray_cast(dg,p,d)
        if hit and nn.dot(d)>0 and ob.name!="Dome" and not ob.name.startswith(("Ceiling","Wall","Floor")):
            n+=1; names.add(ob.name)
    if n>=3: bad.append((f,sorted(names)))
print("RESULT",shot,bad,flush=True)
