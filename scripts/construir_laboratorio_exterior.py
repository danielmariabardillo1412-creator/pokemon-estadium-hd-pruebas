import bpy,math,sys,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
p=Path(sys.argv[-1]);p.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
asset=bpy.data.collections.new('01 · Laboratorio exterior');s.collection.children.link(asset)
rig=bpy.data.collections.new('02 · Cámaras y luz de cotejo');s.collection.children.link(rig)
def move(o,c=asset):
 for col in list(o.users_collection):col.objects.unlink(o)
 c.objects.link(o);return o
def mat(n,col,rough=.52,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 return m
milk=mat('Cubierta esmaltada blanca',(.73,.82,.79),.47)
pale=mat('Revestimiento claro lateral',(.54,.67,.64),.59)
rim=mat('Perfil claro satinado',(.71,.81,.77),.44)
teal=mat('Fachada verde agua',(.20,.49,.46),.53)
shadow=mat('Perfil verde agua en sombra',(.092,.235,.226),.59)
panes=mat('Cristal ahumado azul verdoso',(.028,.115,.118),.26,.14)
frames=mat('Perfilería verde gris',(.135,.28,.265),.44,.27)
plinth=mat('Hormigón mineral claro',(.44,.49,.46),.70)
door=mat('Cristal oscuro del acceso',(.019,.063,.061),.31,.1)
roof_inner=mat('Superficie de mantenimiento',(.46,.59,.56),.62)
sphere=mat('Carcasa blanca de la esfera',(.86,.91,.89),.37)
seam=mat('Junta tenue de la esfera',(.49,.65,.62),.56)
def finish(o,n,m,b=0.):
 move(o);o.name=n;o.data.materials.append(m)
 if b:
  be=o.modifiers.new('Canto biselado', 'BEVEL');be.width=b;be.segments=3
  wn=o.modifiers.new('Normales del revestimiento','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
def box(n,x,y,z,w,d,h,m,b=.032):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2));o=bpy.context.object;o.dimensions=(w,d,h)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,n,m,b)
def cyl(n,x,y,z,r,h,m,b=.022):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=(x,y,z+h/2));o=bpy.context.object
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return finish(o,n,m,b)
# The rear and hidden side are simple continuations, not measured elevations.
box('Zócalo de hormigón',0,0,.025,7.36,3.32,.19,plinth,.055)
box('Cuerpo del laboratorio',0,.08,.19,7.12,3.05,2.13,pale,.063)
box('Revestimiento frontal verde agua',0,-1.47,.37,6.70,.21,1.77,teal,.021)
for x in (-3.50,3.50):box('Pilar blanco de esquina',x,-.025,.18,.18,3.17,2.12,rim,.026)
box('Friso en sombra',0,-1.56,1.99,6.96,.21,.23,shadow,.020)
box('Perfil horizontal claro',0,-1.63,1.84,7.02,.16,.075,rim,.012)
box('Losa de cubierta',0,0,2.19,7.30,3.34,.23,milk,.058)
box('Azotea llana',0,0,2.41,7.07,3.10,.035,roof_inner,.012)
# Perimeter continuous and bright; the roof is not a second storey.
for y in (-1.59,1.59):box('Pretil claro longitudinal',0,y,2.414,7.27,.15,.13,rim,.024)
for x in (-3.55,3.55):box('Pretil claro transversal',x,0,2.414,.16,3.04,.13,rim,.023)
box('Paso técnico claro a cubierta',.32,-.57,2.443,1.33,1.39,.039,rim,.011)
for x,w in [(-2.87,.36),(-2.18,.71),(-1.35,.61),(2.28,.25),(2.88,.28)]:
 box('Ventana frontal | marco',x,-1.59,.78,w+.09,.08,.25,frames,.014)
 box('Ventana frontal | vidrio',x,-1.638,.82,w,.025,.17,panes,.011)
# Entry volume to the right of centre, visible below a pale canopy.
box('Acceso | nicho oscuro',1.22,-1.635,.22,1.55,.14,1.0,door,.034)
for x in (.47,1.97):box('Acceso | jamba',x,-1.77,.16,.14,.28,1.05,rim,.017)
box('Acceso | montante central',1.21,-1.758,.22,.07,.07,.89,frames,.010)
box('Acceso | marquesina',1.15,-1.85,1.20,2.03,.73,.12,milk,.030)
box('Acceso | paso y umbral',1.15,-1.92,.025,2.17,.77,.13,plinth,.031)
box('Frente | hueco superior oscuro',1.14,-1.587,1.51,.35,.052,.25,panes,.012)
for y in (-1.07,-.46,.17,.80):
 box('Lateral visible | ventana',-3.588,y,.54,.060,.30,.275,frames,.015)
 box('Lateral visible | vidrio',-3.624,y,.57,.018,.23,.21,panes,.007)
# Only a small roof annex is visible by the sphere.
box('Anexo bajo de cubierta',1.95,.58,2.44,1.52,1.05,.26,teal,.05)
box('Remate claro del anexo',1.95,.58,2.70,1.60,1.08,.075,rim,.017)
box('Unidad pequeña de cubierta',2.52,1.04,2.77,.51,.36,.19,pale,.025)
sx,sy=.32,.63
cyl('Esfera | plinto circular',sx,sy,2.44,1.15,.12,shadow)
cyl('Esfera | apoyo verde agua',sx,sy,2.55,.94,.56,teal)
cyl('Esfera | apoyo claro',sx,sy,3.01,1.02,.13,rim)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=1.22,location=(sx,sy,4.03))
o=finish(bpy.context.object,'Esfera blanca superior',sphere)
for f in o.data.polygons:f.use_smooth=True
# Shallow circular panel seam near the lower part, not a contrasting band.
dz=-.56; sr=math.sqrt(1.22**2-dz*dz)
bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=8,location=(sx,sy,4.03+dz),major_radius=sr-.001,minor_radius=.018)
finish(bpy.context.object,'Esfera | junta de la carcasa',seam)
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.69,.78,.86,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.60
def light(n,pos,target,e,size):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='DISK';d.size=size;o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Luz de día suave',(-8,-9,12),(0,0,1.5),2060,7)
light('Relleno exterior',(7,-1,8),(0,0,2),920,6)
def camera(n,eye,target,scale):
 d=bpy.data.cameras.new(n);d.type='ORTHO';d.ortho_scale=scale;o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.film_transparent=True
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.exposure=.15
az=math.radians(37.5);el=math.radians(25.3)
eye=Vector((-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))
cam=camera('Apertura | laboratorio aislado',eye*26,(0,0,0),320*.145)
s.camera=cam
bpy.context.view_layer.update()
# Match the midpoint of the four observed corners, keeping angles and size fixed.
q=world_to_camera_view(s,cam,Vector((0,0,2.54)))
R=cam.matrix_world.to_quaternion()
cam.location+=R@Vector(((q.x-56.9/320)*cam.data.ortho_scale,(q.y-(1-109.7/240))*cam.data.ortho_scale*.75,0))
bpy.context.view_layer.update()
def xy(v):
 q=world_to_camera_view(s,cam,Vector(v));return [round(320*q.x,2),round(240*(1-q.y),2)]
corners=[(-3.635,1.665,2.54),(3.635,1.665,2.54),(3.635,-1.665,2.54),(-3.635,-1.665,2.54)]
data={'original_cubierta_px_aproximados':[[30.5,111.7],[70,100.3],[83.3,106.4],[44.2,120.4]],'proyeccion_cubierta_px':[xy(v) for v in corners],'centro_esfera_px':xy((sx,sy,4.03)),'fondo_reconstruido':True,'interior_no_disponible':True,'elementos_procedurales':len(asset.objects),'plaza_local_modificada':False}
assert len(asset.objects)>35 and len(bpy.data.images)<=2
(p/'Laboratorio_QA.json').write_text(json.dumps(data,indent=2))
detalle=camera('Detalle exterior',(-10,-13,9),(0,0,2.1),10.75)
s.render.filepath='//Laboratorio_Vista_Apertura.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_Editable.blend'),compress=True)
for path,camera_obj in [('Laboratorio_Apertura',cam),('Laboratorio_Detalle',detalle)]:
 s.camera=camera_obj;s.render.filepath=str(p/f'{path}.png');bpy.ops.render.render(write_still=True)
