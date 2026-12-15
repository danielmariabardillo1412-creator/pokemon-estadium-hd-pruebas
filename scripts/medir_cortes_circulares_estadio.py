import bpy,sys,json,math,statistics
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
p=Path(sys.argv[-1]);s=bpy.context.scene;c=bpy.data.collections['02 Estadio central']
assert s.camera.name.startswith('Cotejo apertura')
vs=[]; fs=[]
for o in c.all_objects:
 if not o.name.startswith(('Fachada | panel modular','Fachada | hombro circular')):continue
 j=len(vs); vs.extend(o.matrix_world@v.co for v in o.data.vertices);fs.extend(tuple(j+k for k in f.vertices) for f in o.data.polygons)
tree=BVHTree.FromPolygons(vs,fs)
cx,cy=-.60,2.50
m=s.camera.matrix_world.inverted()
k=s.camera.data.ortho_scale/320
def zref(y):return ((120-y)*k-(m@Vector((cx,cy,0))).y)/m[1][2]
def xy(v):
 q=world_to_camera_view(s,s.camera,Vector(v));return [320*q.x,240*(1-q.y)]
def radii_at(z):
 rs=[]
 for i in range(32):
  a=.037+i*math.tau/32; d=Vector((math.cos(a),math.sin(a),0))
  v=tree.ray_cast(Vector((cx,cy,z))+15*d,-d,15)[0]
  if v is not None:rs.append(math.hypot(v.x-cx,v.y-cy))
 return rs
def circle(z,r):
 return [xy((cx+r*math.cos(a*math.tau/160),cy+r*math.sin(a*math.tau/160),z)) for a in range(161)]
ref=[(84,111.5,189.5),(88,108.5,190.5),(92,107.2,192.5),(96,106.5,193.5),(100,105.5,194.5),(104,105.5,194.5),(108,106.5,193.5),(112,108.5,191.5),(115,111.3,188.7)]
rows=[]
for y,l,r in ref:
 z=zref(y);R=(r-l)*k*.5; rads=radii_at(z); assert len(rads)>=28,(z,len(rads))
 measured=statistics.median(rads)
 rows.append(dict(y=y,x_izq=l,x_der=r,z=z,radio_referencia=R,diametro_px=r-l,circunferencia_estimada=math.tau*R,diametro_malla=2*measured,redondez=(max(rads)-min(rads))/measured,proyectado=circle(z,R)))
peak=max((statistics.median(radii_at(z/100)),z/100) for z in range(255,455))
# Position of the painted joint and where a 106.5 px frontal seam
# would appear after accounting for the visible front of the same ring.
def model_y(z):
 r=statistics.median(radii_at(z));return xy((cx,cy-r,z))[1]
target_line=106.5
fitted_z=min((abs(model_y(z/100)-target_line), z/100) for z in range(310,420))[1]
report=dict(cortes=rows,angulo_aproximado=8,frente_linea_referencia_px=target_line,frente_linea_modelo_px=model_y(3.48),cota_linea_para_referencia=fitted_z,cota_panza_malla=peak[1],diametro_panza_malla=2*peak[0],frente_panza_malla_px=model_y(peak[1]),fondo_asumido_circular=True)
report['diametro_en_junta']=2*statistics.median(radii_at(fitted_z))
# Reposition the seam independently of the shape, preserving the visual dome and each mesh.
adjusted=0
for material in bpy.data.materials:
 if ' · juntas del estadio' not in material.name:continue
 for node in material.node_tree.nodes:
  if node.type=='MATH' and node.operation=='SUBTRACT' and not node.inputs[1].is_linked and abs(node.inputs[1].default_value-3.48)<1e-4:
   node.inputs[1].default_value=fitted_z;adjusted+=1
  if node.type=='MAP_RANGE' and abs(node.inputs['From Max'].default_value-3.54)<1e-4:
   node.inputs['From Max'].default_value=fitted_z+.06
assert adjusted==4, adjusted
report['frente_linea_ajustada_px']=model_y(fitted_z)
(p/'Cortes_Circulares_QA.json').write_text(json.dumps(report,indent=2))
# Add a diagnostic section group, excluded from the final render.
gauges=bpy.data.collections.new('Medición · cortes horizontales de la referencia');s.collection.children.link(gauges);gauges.hide_render=True
for row in rows:
 z,R=row['z'],row['radio_referencia']
 mm=bpy.data.meshes.new('Corte de referencia');vv=[(cx+R*math.cos(i*math.tau/128),cy+R*math.sin(i*math.tau/128),z) for i in range(128)]
 mm.from_pydata(vv,[(i,(i+1)%128) for i in range(128)],[])
 o=bpy.data.objects.new('y%03d · diámetro %.1f px'%(row['y'],row['diametro_px']),mm);gauges.objects.link(o);o.hide_set(True);o.display_type='WIRE'
s['Cortes de calibración']='Ver colección Medición; diámetros de captura, fondo estimado a partir de planta circular.'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Con_Cortes_Editable.blend'),compress=True)
s.cycles.samples=16;s.render.filepath=str(p/'Cortes_Apertura.png');bpy.ops.render.render(write_still=True)
