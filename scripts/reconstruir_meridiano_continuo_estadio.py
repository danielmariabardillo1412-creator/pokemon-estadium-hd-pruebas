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
lo=.36;hi=6.565
# Constrained smooth fit to the measured section radii. Its second
# derivative is negative over the visible wall; no flat or inverse curves.
coeff=(6.838114820861346,-.07226253344012364,-1.542432207589844,1.0642305047964087,.5864070310837656,-.9077777725484276,-.513319069927127,.03802802760439872)
def target(z):
 t=(z-3.15)/3
 return sum(a*t**i for i,a in enumerate(coeff))
def curvature(z):
 t=(z-3.15)/3
 return sum(i*(i-1)*a*t**(i-2)/9 for i,a in enumerate(coeff) if i>=2)
assert max(curvature(.45+i*.05) for i in range(120))<-.10
# Samples of the previous outer skin, not the stand, used to retain the
# thickness of the geometry and the recess in the doorway.
step=.012
old=[(lo+n*step,median(tree,lo+n*step)) for n in range(math.ceil((hi-lo)/step)+1)]
old=[(z,r) for z,r in old if r is not None]
oz=[z for z,r in old]
def previous(z):
 i=min(len(old)-2,max(0,bisect.bisect_right(oz,z)-1))
 a,r=old[i];b,q=old[i+1]
 return r+(q-r)*max(0.,min(1.,(z-a)/(b-a)))
def delt(z):
 if not lo<z<hi:return 0.
 return (target(z)-previous(z))*smooth((z-lo)/.30)*(1.-smooth((z-6.32)/(hi-6.32)))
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
# Surface QA using actual triangles at intermediate elevations.
def stats(tree):
 zz=[1.20+i*.18 for i in range(27)]
 rr=[median(tree,z) for z in zz]
 accel=[(h-2*g+f)/(.18**2) for f,g,h in zip(rr,rr[1:],rr[2:])]
 return dict(muestras=list(zip(zz,rr)),giros_contrarios=sum(v>.025 for v in accel),tramos_casi_planos=sum(abs(v)<.09 for v in accel),curvatura_medida=accel)
A,B=stats(tree),stats(new)
assert B['giros_contrarios']<=1,(A,B)
assert B['tramos_casi_planos']<A['tramos_casi_planos'],(A,B)
assert mae('diametro_nuevo')<.15
assert changed>15000
(p/'Curva_Continua_QA.json').write_text(json.dumps({'cortes':result,'antes':A,'ajustado':B,'error_medio_diametro_ajustado':mae('diametro_nuevo'),'cubierta_y_vestibulo_sin_editar':True},indent=2))
s.render.filepath='//Estadio_Curvatura_Continua.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Curva_Continua.blend'),compress=True)
s.cycles.samples=16
s.render.filepath=str(p/'Curva_Inicio.png');bpy.ops.render.render(write_still=True)
cam=s.camera; a=math.radians(65);t=Vector((cx,cy,3.8))
cam.location=t+Vector((math.sin(a)*58,-math.cos(a)*58,13))
cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(p/'Curva_Lateral.png');bpy.ops.render.render(write_still=True)
