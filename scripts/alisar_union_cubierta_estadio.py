import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[-1]);c=bpy.data.collections['02 Estadio central']
def matches(o):
 return o.name.startswith(('Fachada | collar mineral','Cornisa superior de caliza')) or (o.name.startswith('Fachada | panel modular') and o.name.endswith('-01'))
old=[o for o in c.all_objects if matches(o)]
parts=[o for o in old if o.name.startswith('Fachada | panel modular')]
assert len(parts)==16 and len(old)==18,(len(parts),len(old))
mats=[o.data.materials[0] for o in sorted(parts,key=lambda x:x.name)]
protected={o.name: (len(o.data.vertices),sum((o.matrix_world@v.co).length for v in o.data.vertices)) for o in c.all_objects if o.type=='MESH' and o not in old}
for o in old:bpy.data.objects.remove(o,do_unlink=True)
# Start tucked under the very top of the original wall. The slope where they
# meet follows the sampled shoulder, instead of adding a protruding ring.
z0,z1=5.978,6.580
r0,r1=5.530,4.647
s0,s1=-.995,-1.47
h=z1-z0
def profile(t):
 return (2*t**3-3*t*t+1)*r0+(t**3-2*t*t+t)*h*s0+(-2*t**3+3*t*t)*r1+(t**3-t*t)*h*s1
steps=24;n=224
rows=[(z0+h*j/steps,profile(j/steps)) for j in range(steps+1)]
rows.extend([(z1+.010,4.632),(z1+.010,4.557),(z0,5.451)])
vs=[(-.60+r*math.cos(-1.5*math.pi+math.tau*i/n),2.50+r*math.sin(-1.5*math.pi+math.tau*i/n),z) for z,r in rows for i in range(n)]
fs=[(j*n+i,j*n+(i+1)%n,k*n+(i+1)%n,k*n+i) for j in range(len(rows)) for k in [(j+1)%len(rows)] for i in range(n)]
mesh=bpy.data.meshes.new('Hombro circular continuo');mesh.from_pydata(vs,[],fs);mesh.update()
o=bpy.data.objects.new('Fachada | hombro circular continuo bajo el tejado',mesh);c.objects.link(o)
for m in mats:mesh.materials.append(m)
for f in mesh.polygons:
 f.use_smooth=f.index//n<=steps
 f.material_index=(f.index%n)//14
bpy.context.view_layer.update()
for name,(count,d) in protected.items():
 ob=bpy.data.objects[name]
 assert count==len(ob.data.vertices) and abs(d-sum((ob.matrix_world@v.co).length for v in ob.data.vertices))<1e-8,name
tree=BVHTree.FromPolygons([Vector(v) for v in vs],fs)
def radial(angle,z):
 d=Vector((math.cos(angle),math.sin(angle),0))
 q=tree.ray_cast(Vector((-.60,2.50,z))+12*d,-d,15)[0]
 assert q is not None
 return math.hypot(q.x+.60,q.y-2.50)
sections=[[round(z,3),[round(radial(.009+i*math.tau/8,z),5) for i in range(8)]] for z in [6.,6.11,6.23,6.35,6.46,6.565]]
assert all(max(a)-min(a)<.001 for z,a in sections)
assert all(a[0]>b[0] for (_,a),(_,b) in zip(sections,sections[1:]))
(p/'Union_QA.json').write_text(json.dumps({'piezas_intactas':len(protected),'secciones':sections,'plaza_modificada':False},indent=2))
s=bpy.context.scene
s.render.film_transparent=True;s.cycles.samples=24;s.cycles.use_denoising=False
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.filepath='//Estadio_Frontal.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Union_Editable.blend'),compress=True)
for nm in ['Inicio','Trasera']:
 if nm=='Trasera':
  cam=s.camera;cam.location.y=5.-cam.location.y;cam.rotation_euler=(Vector((-.60,2.50,3.8))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(p/f'Circular_{nm}.png')
 bpy.ops.render.render(write_still=True)
