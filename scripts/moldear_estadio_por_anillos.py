import bpy,sys,json,math,statistics,bisect
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[-1]); ref=Path(sys.argv[-2])
s=bpy.context.scene;c=bpy.data.collections['02 Estadio central']
assert s.camera.name.startswith('Cotejo apertura')
cx,cy=-.60,2.50
wall=[o for o in c.all_objects if o.name.startswith(('Fachada | panel modular','Fachada | hombro circular'))]
def bvh():
 vs=[]; fs=[]
 for o in wall:
  j=len(vs); vs.extend(o.matrix_world@v.co for v in o.data.vertices);fs.extend(tuple(j+k for k in f.vertices) for f in o.data.polygons)
 return BVHTree.FromPolygons(vs,fs)
def radial(tree,z,a):
 d=Vector((math.cos(a),math.sin(a),0)); v=tree.ray_cast(Vector((cx,cy,z))+15*d,-d,15)[0]
 return math.hypot(v.x-cx,v.y-cy) if v is not None else None
def median(tree,z):
 rs=[radial(tree,z,i*math.tau/24+.044) for i in range(24)]
 vals=[a for a in rs if a is not None]
 return statistics.median(vals) if len(vals)>=12 else None
tree=bvh()
def smooth(t):
 t=max(0.,min(1.,t))
 return t*t*(3-2*t)
cuts=json.loads(ref.read_text())['cortes']
anchors=[(float(r['z']),float(r['radio_referencia'])) for r in reversed(cuts)]
lo=.444;hi=6.37
anchors=[(lo,median(tree,lo))]+anchors+[(hi,median(tree,hi))]
zz=[z for z,r in anchors]
slopes=[]
for i in range(len(anchors)-1):
 a,r=anchors[i]; b,q=anchors[i+1];slopes.append((q-r)/(b-a))
tang=[slopes[0]]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(slopes,slopes[1:])]+[slopes[-1]]
def target(z):
 i=min(len(anchors)-2,max(0,bisect.bisect_right(zz,z)-1))
 a,q=anchors[i];b,r=anchors[i+1];h=b-a;t=(z-a)/h
 return (2*t**3-3*t*t+1)*q+(t**3-2*t*t+t)*h*tang[i]+(-2*t**3+3*t*t)*r+(t**3-t*t)*h*tang[i+1]
# Samples of the previous outer skin, not the stand, used to retain the
# thickness of the geometry and the recess in the doorway.
step=.018
old=[(lo+n*step,median(tree,lo+n*step)) for n in range(math.ceil((hi-lo)/step)+1)]
old=[(z,r) for z,r in old if r is not None]
oz=[z for z,r in old]
def previous(z):
 i=min(len(old)-2,max(0,bisect.bisect_right(oz,z)-1))
 a,r=old[i];b,q=old[i+1]
 return r+(q-r)*max(0.,min(1.,(z-a)/(b-a)))
def delt(z):
 if not lo<z<hi:return 0.
 return (target(z)-previous(z))*smooth((z-lo)/.42)*(1.-smooth((z-5.92)/(hi-5.92)))
changed=0
for o in c.all_objects:
 if o.type!='MESH' or (o not in wall and not o.name.startswith(('Nombre | ','Fachada |','Ventilación |'))):continue
 M=o.matrix_world.copy();I=M.inverted()
 for v in o.data.vertices:
  q=M@v.co;dx=q.x-cx;dy=q.y-cy;r=math.hypot(dx,dy)
  if r<.2:continue
  delta=delt(q.z)
  if dy<0:
   keep=(1.-smooth((abs(dx)-1.78)/.54))*(1.-smooth((q.z-1.42)/.39))
   delta*=1.-keep
  if delta==0:continue
  if not o.name.startswith('Nombre | '):q.x+=delta*dx/r
  q.y+=delta*dy/r
  v.co=I@q;changed+=1
 o.data.update()
bpy.context.view_layer.update()
new=bvh()
result=[]
for r in cuts:
 z,rx=r['z'],r['radio_referencia']
 a=median(tree,z);b=median(new,z)
 vals=[radial(new,z,i*math.tau/32+.044) for i in range(32)];vs=[v for i,v in enumerate(vals) if v is not None and not(z<1.82 and math.sin(i*math.tau/32+.044)<-.94)]
 result.append(dict(y=r['y'],cota=z,objetivo=2*rx,diametro_previo=2*a,diametro_nuevo=2*b,diferencia_radial_relativa=(max(vs)-min(vs))/b))
mae=lambda key:statistics.mean(abs(a[key]-a['objetivo']) for a in result)
assert mae('diametro_nuevo')<mae('diametro_previo')*.45,(mae('diametro_previo'),mae('diametro_nuevo'))
assert changed>15000
(p/'Moldeado_QA.json').write_text(json.dumps({'cortes':result,'error_medio_diametro_antes':mae('diametro_previo'),'error_medio_diametro_ahora':mae('diametro_nuevo'),'vertices_ajustados':changed,'cubierta_y_vestibulo_sin_editar':True},indent=2))
s.render.filepath='//Estadio_Moldeado.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Moldeado_Editable.blend'),compress=True)
s.cycles.samples=20
for view in ['Inicio','Lateral']:
 if view=='Lateral':
  a=math.radians(79); t=Vector((cx,cy,3.8));o=s.camera
  o.location=t+Vector((math.sin(a)*58,-math.cos(a)*58,14));o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(p/f'Moldeado_{view}.png');bpy.ops.render.render(write_still=True)
