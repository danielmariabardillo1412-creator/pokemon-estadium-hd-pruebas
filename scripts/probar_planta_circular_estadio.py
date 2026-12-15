import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[-1]);s=bpy.context.scene
c=bpy.data.collections['02 Estadio central']
assert s.camera
bpy.context.view_layer.update()
basecam=s.camera
s.render.film_transparent=True
s.cycles.samples=24
s.cycles.use_denoising=False
def capture(n,cam=None):
 s.camera=cam or basecam
 s.render.filepath=str(p/f'{n}.png')
 bpy.ops.render.render(write_still=True)
camd=bpy.data.cameras.new('Planta cenital · cotejo')
cam=bpy.data.objects.new(camd.name,camd);s.collection.objects.link(cam);cam.location=(-.60,3.55,32.)
cam.rotation_euler=(0.,0.,0.)
camd.type='ORTHO';camd.ortho_scale=31.
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
capture('Ovalado_Inicio')
capture('Ovalado_Cenital',cam)
def rays():
 vv=[];ff=[]
 for o in c.all_objects:
  if not o.name.startswith('Fachada | panel modular'):continue
  j=len(vv);vv.extend(o.matrix_world@v.co for v in o.data.vertices)
  ff.extend(tuple(j+k for k in f.vertices) for f in o.data.polygons)
 tree=BVHTree.FromPolygons(vv,ff)
 out=[]
 for z in [1.50,1.8,2.1,2.4,2.7,3.0,3.35,3.7,4.05,4.4,4.75,5.1,5.45,5.8,6.1]:
  xf=tree.ray_cast(Vector((13.,2.57,z)),Vector((-1,0,0)),25.)[0]
  yf=tree.ray_cast(Vector((-.38,-16.,z)),Vector((0,1,0)),35.)[0]
  yb=tree.ray_cast(Vector((-.82,20.,z)),Vector((0,-1,0)),35.)[0]
  if all(v is not None for v in (xf,yf,yb)):
   out.append([z,round(xf.x+.6,4),round(2.5-yf.y,4),round(yb.y-2.5,4)])
 return out
def widths():
 return {o.name:(min((o.matrix_world@v.co).x for v in o.data.vertices),max((o.matrix_world@v.co).x for v in o.data.vertices)) for o in c.all_objects if o.type=='MESH' and o.name.startswith('Fachada | panel modular')}
a=rays()
a_widths=widths()
def smooth(t):
 t=max(0.,min(1.,t))
 return t*t*t*(10.+t*(-15.+6.*t))
def circular(v):
 # Match the depth to the width on the body. Under the roof a smaller scale
 # removes the existing difference between the two canopy radii.
 k=6.91/4.82
 k=k+(4.65/3.43-k)*smooth((v.z-6.02)/.77)
 v.y=2.50+(v.y-2.50)*k
 return v
for o in c.all_objects:
 if o.type=='MESH':
  if o.data.users>1:o.data=o.data.copy()
  M=o.matrix_world.copy();I=M.inverted_safe()
  for v in o.data.vertices:v.co=I@circular(M@v.co)
  o.data.update()
 elif o.type=='CURVE':
  if o.data.users>1:o.data=o.data.copy()
  M=o.matrix_world.copy();I=M.inverted_safe()
  for spline in o.data.splines:
   for q in spline.points:q.co=(*(I@circular(M@q.co.to_3d())),q.co.w)
   for q in spline.bezier_points:
    q.co=I@circular(M@q.co)
    q.handle_left=I@circular(M@q.handle_left)
    q.handle_right=I@circular(M@q.handle_right)
 elif o.type=='LIGHT':
  m=o.matrix_world.copy();m.translation=circular(m.translation);o.matrix_world=m
bpy.context.view_layer.update()
b=rays()
assert len(a)==len(b)>=12
def err(rows):
 return max(abs(rx-(rf+rb)/2)/rx for z,rx,rf,rb in rows if z<=5.80)
assert err(b)<.013,(err(a),err(b))
assert all(abs(q-r)<.00001 for k,u in a_widths.items() for q,r in zip(u,widths()[k]))
report={'antes':a,'circular':b,'diferencia_maxima_radios_antes':err(a),'diferencia_maxima_radios_circular':err(b),'plaza_local_editada':False,'comparacion_a_camara_fija':True,'radio_real_oculto_en_referencia':True}
(p/'Planta_Circular_QA.json').write_text(json.dumps(report,indent=2))
print('Control circular',report,flush=True)
capture('Circular_Inicio')
capture('Circular_Cenital',cam)
s.camera=basecam;s.render.filepath='//Estadio_Prueba_Circular.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Prueba_Circular_Editable.blend'),compress=True)
