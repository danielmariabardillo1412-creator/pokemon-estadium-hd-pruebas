import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:]
p=Path(args[0]);s=bpy.context.scene
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.film_transparent=True
s.cycles.samples=24
s.cycles.use_denoising=False
col=bpy.data.collections['02 Estadio central']
dg=bpy.context.evaluated_depsgraph_get()
def get_vertices(prefixes):
 coords=[]
 for o in col.all_objects:
  if not o.name.startswith(prefixes):continue
  ev=o.evaluated_get(dg);mesh=ev.to_mesh()
  coords+= [tuple(ev.matrix_world@v.co) for v in mesh.vertices]
  ev.to_mesh_clear()
 return coords
body=get_vertices(('Fachada | panel modular',))
roof=get_vertices(('Cubierta | paño','Cubierta | cierre central'))
base=get_vertices(('Plataforma anclada',))
name=get_vertices(('Nombre | ',))
left=min(x for x,y,z in body);right=max(x for x,y,z in body)
unit=90/(right-left)
body_mid=(left+right)/2
# Camera register compares image-space landmarks. It is not a survey of the source map.
targets={'ápice':61.,'alero':79.,'pie':125.,'anillo':130.}
weights={'ápice':1.4,'alero':1.3,'pie':.72,'anillo':.42}
def solve(theta,k):
 c,q=math.cos(theta),math.sin(theta)
 z0=lambda a:min(y*q+z*c for x,y,z in a)
 z1=lambda a:max(y*q+z*c for x,y,z in a)
 proj={'ápice':z1(roof),'alero':z0(roof),'pie':z0(body),'anillo':z0(base)}
 zShift=sum((targets[n]+proj[n]*k)*weights[n] for n in targets)/sum(weights.values())
 pos={n:zShift-proj[n]*k for n in targets}
 score=sum(weights[n]*(pos[n]-targets[n])**2 for n in targets)+.02*(math.degrees(theta)-8.5)**2
 return score,zShift,pos
phi=math.radians(float(args[1])) if len(args)>1 else min((math.radians(.25*i) for i in range(13,89)),key=lambda a:solve(a,unit)[0])
if not math.radians(1)<phi<math.radians(80):raise ValueError('Inclinación de cotejo no válida')
score,cy,ys=solve(phi,unit)
dc=bpy.data.cameras.new('Cotejo a escala de la captura')
cam=bpy.data.objects.new('Cotejo a escala de la captura',dc);s.collection.objects.link(cam)
dc.type='ORTHO';dc.ortho_scale=320/unit
aim=Vector((body_mid,2.50,4.0))
cam.location=aim+70*Vector((0,-math.cos(phi),math.sin(phi)))
cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
s.camera=cam;bpy.context.view_layer.update()
rv=world_to_camera_view(s,cam,Vector((body_mid,0,0)))
dc.shift_x=rv.x-150/320
dc.shift_y=(rv.y-(1-cy/240))*240/320
bpy.context.view_layer.update()
def bbox(points):
 proj=[world_to_camera_view(s,cam,Vector(v)) for v in points]
 return [min(v.x for v in proj)*320,(1-max(v.y for v in proj))*240,max(v.x for v in proj)*320,(1-min(v.y for v in proj))*240]
audit={'piloto_encuadre_solo':True,'grados_inclinacion_estimados':round(math.degrees(phi),2),'escala_unidades_blender':round(dc.ortho_scale,5),'centros_guia_en_captura':{'laboratorio_x':56,'estadio_x':150,'game_boy_x':255},'objetivos_y':targets,'proyectados_y':{n:round(y,2) for n,y in ys.items()},'cajas':{k:[round(y,2) for y in bbox(v)] for k,v in {'cuerpo':body,'cúpula':roof,'rótulo':name,'basamento':base}.items()},'ancho_cuerpo_relativo_laboratorio_gb':round(90/(255-56),4),'plaza_local_editada':False,'emplazamiento_3D_validado':False}
assert abs(audit['cajas']['cuerpo'][2]-audit['cajas']['cuerpo'][0]-90)<.05
assert abs((audit['cajas']['cuerpo'][2]+audit['cajas']['cuerpo'][0])*.5-150)<.05
print('CALIBRACION',json.dumps(audit,ensure_ascii=False),flush=True)
(p/'Estadio_Encuadre_QA.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False))
s.render.filepath=str(p/'Estadio_Lamina_Frontal.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Editable_Con_Camara_Cotejo.blend'),compress=True)
