import bpy,math,sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]);s=bpy.context.scene
c=bpy.data.collections['02 Estadio central']
def pts(pred):
 return [o.matrix_world@v.co for o in c.all_objects if o.type=='MESH' and pred(o.name) for v in o.data.vertices]
roof=pts(lambda n:n.startswith('Cubierta |'))
deck=pts(lambda n:n.startswith('Plataforma anclada'))
front_eave=[v for v in roof if v.z<6.88 and abs(v.x+.6)<.15 and v.y<2.]
face=pts(lambda n:n.startswith('Fachada | panel modular'))
xmin,xmax=min(v.x for v in face),max(v.x for v in face)
k=90/(xmax-xmin)
old=s.camera
s.render.film_transparent=True;s.cycles.samples=28;s.cycles.use_denoising=False
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
def configure(deg):
 a=math.radians(deg); q=lambda v: -v.z*math.cos(a)-v.y*math.sin(a)
 points=[min(q(v) for v in roof),sum(q(v) for v in front_eave)/len(front_eave),max(q(v) for v in deck)]
 target=[61,80,130]; y0=sum(t-k*r for t,r in zip(target,points))/3
 cam=old.copy();cam.data=old.data.copy();s.collection.objects.link(cam);cam.name='Cotejo apertura · '+str(deg)+'°';s.camera=cam
 cam.rotation_euler=(math.pi/2-a,0,0)
 cam.data.type='ORTHO';cam.data.ortho_scale=320/k;cam.data.shift_x=cam.data.shift_y=0
 u=Vector((0,math.sin(a),math.cos(a)));w=Vector((0,-math.cos(a),math.sin(a)))
 cam.location=Vector((-.60+10/k,0,0))+(y0-120)/k*u+65*w
 return q,y0
def capture(n):
 s.render.filepath=str(p/f'{n}.png');bpy.ops.render.render(write_still=True)
capture('Antes22')
q,y0=configure(8)
capture('MismaMalla8')
s.render.filepath='//Estadio_Apertura_Cotejo.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Camara_Cotejo.blend'),compress=True)
