import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
cam=bpy.data.objects['Apertura | laboratorio aislado']; detail=bpy.data.objects['Detalle exterior']
def object_center(name):
 o=bpy.data.objects[name]
 vv=[o.matrix_world@v.co for v in o.data.vertices]
 return Vector(tuple((min(v[i] for v in vv)+max(v[i] for v in vv))*.5 for i in range(3)))
points={'Marquesina':('Acceso | marquesina corta',(70.0,120.8)),'Hueco superior':('Frente | fondo del hueco superior',(66.5,118.4))}
obs=lambda v:tuple(round(q,2) for q in (320*world_to_camera_view(s,cam,v).x,240*(1-world_to_camera_view(s,cam,v).y)))
before={name:obs(object_center(obj)) for name,(obj,_) in points.items()}
def deform(o,fn):
 m=o.matrix_world.copy(); inv=m.inverted()
 for v in o.data.vertices:v.co=inv@fn(m@v.co)
 o.data.update()
def move_upper(v):
 # El corte y su vidrio comparten exactamente la misma deformación local.
 x,y,z=v
 if abs(x-.93)<.45 and 1.47-1e-4<=z<=1.84+1e-4:
  dx=-.205;dz=-.14
  return Vector((x+dx,y,z+dz))
 return v
factor=.76
def lower_entry(v):
 z=.205+(v.z-.205)*factor
 return Vector((v.x-.25,v.y,z))
for o in asset.objects:
 if o.name.startswith('Acceso |') and 'umbral' not in o.name:
  deform(o,lower_entry)
for name in ['Revestimiento frontal verde agua','Frente | fondo del hueco superior']:
 o=bpy.data.objects[name]
 if name=='Revestimiento frontal verde agua':
  def change(v):
   # Mantener el acceso recortado y el vano superior alineados con sus piezas.
   if abs(v.x-1.28)<.656 and .2249<=v.z<=1.2251:
    return lower_entry(v)
   return move_upper(v)
  deform(o,change)
 else: deform(o,move_upper)
after={name:obs(object_center(obj)) for name,(obj,_) in points.items()}
errors={n:[math.dist(before[n],ref),math.dist(after[n],ref)] for n,(obj,ref) in points.items()}
(p/'Acceso_QA.json').write_text(json.dumps({'referencia_px_estimada':{n:t[1] for n,t in points.items()},'antes':before,'ahora':after,'error_px':errors},indent=2))
s.camera=cam;s.cycles.samples=24;s.render.filepath='//Laboratorio_V09_Apertura.png'
bpy.ops.object.select_all(action='DESELECT')
for o in asset.objects:
 if o.type=='MESH':o.select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects['Cuerpo | costados curvos continuos']
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V09.blend'),compress=True)
for path,c in [('Apertura',cam),('Detalle',detail)]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V09_{path}.png');bpy.ops.render.render(write_still=True)
