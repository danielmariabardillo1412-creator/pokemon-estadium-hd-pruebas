import bpy, sys, math, json
from pathlib import Path
p=Path(sys.argv[-1]).resolve()
s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
old=bpy.data.objects['Cuerpo del laboratorio']
# La cara izquierda visible retrocede al pie. El lado oculto es su reflejo.
# Secciones (altura, semiancho, radio de esquina), en unidades del modelo.
# Contorno externo izquierdo digitalizado en la captura 320 x 240.
trace_px = [(30.6,115.0),(31.6,118.0),(33.0,121.0),(34.5,124.0)]
rise_px = trace_px[-1][1]-trace_px[0][1]
run_px = trace_px[-1][0]-trace_px[0][0]
projected_angle = math.degrees(math.atan2(run_px,rise_px))
# Desproyección aproximada con cámara ortográfica (azimut y elevación de cotejo).
# Se reparte el retroceso en ambos ejes: solo la proyección se conoce.
az,el=math.radians(37.5),math.radians(25.3)
setback=1.13*run_px*.145/(math.cos(az)+math.sin(az)*.34)
sections=[(.16,3.60-setback,.15),(.27,3.60-.97*setback,.16),(.46,3.60-.88*setback,.17),(.72,3.60-.75*setback,.18),(1.,3.60-.60*setback,.19),(1.30,3.60-.45*setback,.20),(1.62,3.60-.29*setback,.21),(1.94,3.60-.045*setback,.21),(2.19,3.60-.016*setback,.21),(2.31,3.60,.20)]

def profile(z):
 for a,b in zip(sections,sections[1:]):
  if z<=b[0]:
   t=max(0,(z-a[0])/(b[0]-a[0]))
   return (a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t)
 return sections[-1][1:]
def body(name,rings,material):
 v=[]
 for z,w,r in rings:
  depth=1.58-(3.60-w)*.34 if rings is sections else 1.39
  for cx,cy,start in [(w-r,depth-r,0),(-w+r,depth-r,90),(-w+r,-depth+r,180),(w-r,-depth+r,270)]:
   for j in range(9):
    a=math.radians(start+90*j/8)
    v.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
 n=36; faces=[tuple(range(n-1,-1,-1))]
 for k in range(len(rings)-1):
  for j in range(n):
   a=k*n+j;b=k*n+(j+1)%n;faces.append((a,b,b+n,a+n))
 faces.append(tuple(range(len(v)-n,len(v))))
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update()
 for f in me.polygons: f.use_smooth=len(f.vertices)==4 and (f.index-1)%9!=8
 o=bpy.data.objects.new(name,me);asset.objects.link(o);me.materials.append(material);return o
body('Cuerpo | costados curvos continuos',sections,old.data.materials[0])
bpy.data.objects.remove(old,do_unlink=True)
base=bpy.data.objects['Zócalo de hormigón']
body('Zócalo | sigue el pie de la pared',[(.025,sections[0][1]+.10,.20),(.06,sections[0][1]+.13,.21),(.15,sections[0][1]+.13,.21),(.202,sections[0][1]+.08,.19)],base.data.materials[0])
bpy.data.objects.remove(base,do_unlink=True)
for o in list(asset.objects):
 if o.name.startswith('Pilar blanco de esquina'):
  bpy.data.objects.remove(o,do_unlink=True)
 elif o.name.startswith(('Revestimiento frontal','Friso en sombra','Perfil horizontal claro')):
  if o.name.startswith('Revestimiento frontal'): o.location.y-=.036
  # Mantener fachada, marcos y acceso en el mismo plano frontal.
  if o.name.startswith('Revestimiento frontal'):
   for vv in o.data.vertices:
    if vv.co.y>0: vv.co.y+=.26
  for v in o.data.vertices:
   z=v.co.z+o.location.z
   w,r=profile(z)
   orig=o.dimensions.x/2
   limit=w-r*.36
   v.co.x*=min(orig,limit)/orig
 elif o.name.startswith(('Lateral visible | ventana','Lateral visible | vidrio')):
  w,_=profile(o.location.z)
  o.location.x=-w-(.040 if 'vidrio' in o.name else .015)
  dx=(profile(o.location.z+.04)[0]-profile(o.location.z-.04)[0])/.08
  o.rotation_euler.y=math.atan(dx)
# La cubierta y la composición original conservan posición y altura.
main=bpy.data.objects['Apertura | laboratorio aislado']
close=bpy.data.objects['Detalle exterior']
def elevation():
 d=bpy.data.cameras.new('Perfil lateral de control');d.type='ORTHO';d.ortho_scale=9.6
 o=bpy.data.objects.new(d.name,d);main.users_collection[0].objects.link(o)
 from mathutils import Vector
 o.location=(0,-16,2.52);o.rotation_euler=(Vector((0,0,2.52))-o.location).to_track_quat('-Z','Y').to_euler()
 return o
profile_cam=elevation()
s.camera=main
s.cycles.samples=16
s.render.filepath='//Laboratorio_V03_Apertura.png'
assert sections[-1][1]-sections[0][1]>.3
assert all(a[1]<=b[1] for a,b in zip(sections,sections[1:]))
(p/'Perfil_QA.json').write_text(json.dumps({'traza_px':trace_px,'angulo_proyectado_grados':projected_angle,'retroceso_lateral':setback,'secciones':sections,'derecha':'inferida por simetría','cubierta_modificada':False,'integrado_en_plaza':False},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V03.blend'),compress=True)
for prefix, cam in [('Apertura',main)]:
 s.camera=cam;s.render.filepath=str(p/f'Laboratorio_V03_{prefix}.png');bpy.ops.render.render(write_still=True)
