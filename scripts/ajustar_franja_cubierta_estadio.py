import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]);c=bpy.data.collections['02 Estadio central']
posts=sorted((o for o in c.all_objects if o.name.startswith('Cámara de cubierta | parteluz')),key=lambda o:o.name)
assert len(posts)==18
ring=next(o for o in c.all_objects if o.name.startswith('Fachada | hombro circular'))
roof=[o for o in c.all_objects if o.name.startswith('Cubierta |') and o.type=='MESH']
def coords(obs):
 return {o.name:tuple(tuple(o.matrix_world@v.co) for v in o.data.vertices) for o in obs}
keep=coords(roof)
cx,cy=-.60,2.50
angles=[]
for ob in posts:
 m=ob.matrix_world.copy();inv=m.inverted_safe()
 angle=math.atan2(sum((m@v.co).y-cy for v in ob.data.vertices),sum((m@v.co).x-cx for v in ob.data.vertices))
 angles.append(angle%math.tau)
 for v in ob.data.vertices:
  q=m@v.co; rho=math.hypot(q.x-cx,q.y-cy);a=math.atan2(q.y-cy,q.x-cx)
  d=(a-angle+math.pi)%math.tau-math.pi
  # The top is seated under the edge and the foot remains embedded.
  a=angle+1.86*d
  q.x=cx+rho*math.cos(a);q.y=cy+rho*math.sin(a)
  if q.z>6.70:q.z+=.017*min((q.z-6.70)/.12,1.)
  v.co=inv@q
 ob.data.update()
def sm(t):
 t=max(0.,min(1.,t))
 return t*t*(3-2*t)
for v in ring.data.vertices:
 v.co.z-=.043*sm((v.co.z-6.38)/.19)
ring.data.update()
mat=posts[0].data.materials[0]
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(.42,.43,.37,1)
bs.inputs['Roughness'].default_value=.73
assert keep==coords(roof)
angles.sort()
sep=[(angles[(i+1)%18]-a)%math.tau for i,a in enumerate(angles)]
assert max(abs(x-math.tau/18) for x in sep)<.005
(p/'Franja_QA.json').write_text(json.dumps({'pilares':len(posts),'intervalo_grados':[math.degrees(min(sep)),math.degrees(max(sep))],'cubierta_intacta':len(keep),'labio_rebajado':.043},indent=2))
s=bpy.context.scene
s.render.film_transparent=True;s.cycles.samples=28;s.cycles.use_denoising=False
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.filepath='//Estadio_Frontal.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Franja_Editable.blend'),compress=True)
for nm in ['Inicio','Trasera']:
 if nm=='Trasera':
  cam=s.camera;cam.location.y=5.-cam.location.y;cam.rotation_euler=(Vector((-.60,2.50,3.8))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(p/f'Circular_{nm}.png')
 bpy.ops.render.render(write_still=True)
