import bpy,sys,math,json
from mathutils import Vector
from pathlib import Path
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
details=bpy.data.collections.new('01d | Juntas, herrajes y acabados');asset.children.link(details)
ms=bpy.data.materials
def material(n,base,rough,metal):
 m=ms.new(n);m.diffuse_color=(*base,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*base,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 return m
joint=material('Junta elástica verde gris',(.118,.283,.265),.71,0)
joinlight=material('Canto de chapa pintada',(.29,.50,.475),.54,.12)
steel=material('Acero satinado de las fijaciones',(.24,.28,.28),.38,.73)
rubber=material('Goma oscura en apoyos',(.071,.098,.095),.83,0)
matte=material('Baldosa exterior antideslizante',(.33,.365,.346),.81,0)
rail=material('Aluminio cepillado de la entrada',(.43,.49,.48),.43,.59)
seal=material('Junta de silicona clara',(.46,.51,.49),.72,0)
def finish(o,n,m,b):
 for c in list(o.users_collection):c.objects.unlink(o)
 details.objects.link(o);o.name=n
 if m:o.data.materials.append(m)
 if b:
  be=o.modifiers.new('Bisel real','BEVEL');be.width=b;be.segments=2
  wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
def box(n,x,y,z,w,d,h,m,b=.004):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h*.5))
 o=bpy.context.object;o.dimensions=(w,d,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,n,m,b)
def bolt(n,pos,axis,r,depth=.016):
 bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=depth,location=pos)
 o=finish(bpy.context.object,n,steel,.003)
 o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return o
# Piel de chapa: tres juntas de uniones que no cruzan los vanos.
for x,h in [(-2.31,1.37),(-.49,1.38),(2.21,1.35)]:
 box('Fachada | junta fina sellada',x,-1.613,.45,.014,.006,h,joint,.002)
 box('Fachada | canto junto a junta',x+.014,-1.615,.46,.010,.008,h-.02,joinlight,.002)
# Guardapolvo detrás de la marquesina y pletinas discretas.
box('Acceso | junta de la marquesina al muro',1.03,-1.532,1.045,2.14,.043,.045,seal,.008)
for x in (.46,1.60):
 box('Acceso | perfil metálico interior',x,-1.717,.263,.034,.022,.49,rail,.006)
for x in (.962,1.100):
 # Tiradores bajos en el encuentro de las dos hojas.
 for z in (.47,.61):box('Acceso | apoyo del tirador',x,-1.683,z,.024,.044,.019,steel,.004)
 box('Acceso | tirador tubular',x,-1.710,.456,.025,.023,.174,rail,.007)
for x in (.80,1.25):
 box('Acceso | chapa de protección inferior',x,-1.667,.25,.30,.015,.073,rail,.005)
# Tres paños y juntas del umbral. El pavimento queda dentro del borde original.
for x in (.66,1.28,1.90):
 box('Umbral | paño antideslizante',x,-2.066,.202,.609,.43,.018,matte,.012)
for y in (-2.242,-2.207):
 box('Umbral | canal fino de drenaje',1.28,y,.222,1.80,.016,.005,rubber,.002)
# Herrajes de mantenimiento colocados a ras sobre las piezas de cubierta.
lc=bpy.data.objects['Azotea | placa alargada izquierda']
rr=bpy.data.objects['Azotea | caja lateral clara']
for name,o,dx,dy in [('ranura izquierda',lc,.68,.15),('caja lateral',rr,.42,.26)]:
 z=o.location.z+o.dimensions.z*.5
 for sx in (-1,1):
  for sy in (-1,1):
   bolt('Azotea | fijación de '+name,(o.location.x+sx*dx,o.location.y+sy*dy,z+.006),(0,0,1),.027,.014)
# Junta perimetral en la cara del soporte, no sobre la silueta del tejado.
box('Azotea | junta de carcasa de bancada',.74,-.558,2.61,3.10,.017,.024,joint,.006)
for x in (-.64,2.14):
 bolt('Azotea | fijación frontal al soporte',(x,-.575,2.625),(0,-1,0),.035,.018)
# Microtextura procedural a escala de material; no se mezcla con suciedad de fantasía.
def grain(name,extent,rough,rough_range,strength,distance):
 m=ms[name];ns=m.node_tree.nodes;lk=m.node_tree.links
 bs=ns.get('Principled BSDF')
 tex=ns.new('ShaderNodeTexCoord');tex.label='Escala de obra'
 noise=ns.new('ShaderNodeTexNoise');noise.label='Micrograno de superficie'
 noise.inputs['Scale'].default_value=extent;noise.inputs['Detail'].default_value=2.1
 lk.new(tex.outputs['Object'],noise.inputs['Vector'])
 span=ns.new('ShaderNodeMapRange');span.inputs['To Min'].default_value=rough-rough_range;span.inputs['To Max'].default_value=rough+rough_range
 lk.new(noise.outputs['Fac'],span.inputs['Value']);lk.new(span.outputs['Result'],bs.inputs['Roughness'])
 bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=distance
 lk.new(noise.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
grain('Fachada verde agua',47,.60,.065,.21,.018)
grain('Revestimiento claro lateral',53,.67,.085,.20,.019)
grain('Hormigón mineral claro',33,.83,.09,.28,.029)
grain('Baldosa exterior antideslizante',72,.81,.10,.27,.019)
grain('Cubierta esmaltada blanca',61,.57,.055,.14,.012)
grain('Azotea | verde agua de la bancada',58,.60,.07,.17,.013) if 'Azotea | verde agua de la bancada' in ms else grain('Cubierta | verde agua de la bancada',58,.60,.07,.17,.013)
# El tono varía muy poco en la pintura; el revoco mineral admite más variación.
def patina(name,low,high,scale,ground=False):
 m=ms[name];ns=m.node_tree.nodes;lk=m.node_tree.links
 bs=ns.get('Principled BSDF');base=tuple(bs.inputs['Base Color'].default_value)
 geom=ns.new('ShaderNodeNewGeometry');geom.label='Posición en el edificio'
 n=ns.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3
 lk.new(geom.outputs['Position'],n.inputs['Vector'])
 rand=ns.new('ShaderNodeValToRGB')
 rand.color_ramp.elements[0].position=.16;rand.color_ramp.elements[0].color=(*[x*low for x in base[:3]],1)
 rand.color_ramp.elements[1].position=.84;rand.color_ramp.elements[1].color=(*[min(1,x*high) for x in base[:3]],1)
 lk.new(n.outputs['Fac'],rand.inputs['Fac'])
 if not ground:
  lk.new(rand.outputs['Color'],bs.inputs['Base Color'])
  return
 sep=ns.new('ShaderNodeSeparateXYZ');lk.new(geom.outputs['Position'],sep.inputs[0])
 zmap=ns.new('ShaderNodeMapRange');zmap.inputs['From Min'].default_value=.04;zmap.inputs['From Max'].default_value=.65;zmap.inputs['To Min'].default_value=.33;zmap.inputs['To Max'].default_value=0.
 lk.new(sep.outputs['Z'],zmap.inputs['Value'])
 mix=ns.new('ShaderNodeMixRGB');mix.label='Humedad discreta junto al suelo'
 mix.inputs[2].default_value=(*[x*.61 for x in base[:3]],1)
 lk.new(zmap.outputs['Result'],mix.inputs[0]);lk.new(rand.outputs['Color'],mix.inputs[1]);lk.new(mix.outputs[0],bs.inputs['Base Color'])
patina('Hormigón mineral claro',.72,1.14,9,True)
patina('Revestimiento claro lateral',.82,1.08,4.7,True)
patina('Fachada verde agua',.88,1.06,5.3,True)
patina('Superficie de mantenimiento',.80,1.13,7.8)
patina('Baldosa exterior antideslizante',.74,1.17,12,True)
patina('Cubierta esmaltada blanca',.95,1.025,7.5)
# Cambiar la lectura del vidrio sin convertirlo en espejo ni abrir un interior inexistente.
for name in ['Cristal oscuro del acceso','Cristal ahumado azul verdoso']:
 b=ms[name].node_tree.nodes.get('Principled BSDF')
 b.inputs['Coat Weight'].default_value=.17
 b.inputs['Coat Roughness'].default_value=.23
cam=bpy.data.objects['Apertura | laboratorio aislado']; detail=bpy.data.objects['Detalle exterior']
rig=cam.users_collection[0]
c=bpy.data.cameras.new('Detalle de acabados | acceso');c.type='ORTHO';c.ortho_scale=5.18
close=bpy.data.objects.new(c.name,c);rig.objects.link(close)
target=Vector((.45,-1.38,1.2));close.location=target+Vector((-4.2,-11,4.0));close.rotation_euler=(target-close.location).to_track_quat('-Z','Y').to_euler()
s.camera=detail;s.cycles.samples=36
s.render.filepath='//Laboratorio_V14_General.png'
s['Nota de acabado']='El grano procedural vive en Blender. No exportar esta revisión a Godot sin validación de materiales.'
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V14_Detallado.blend'),compress=True)
for path,camera in [('Detalle',detail),('Acceso',close),('Apertura',cam)]:
 s.camera=camera;s.render.filepath=str(p/f'Laboratorio_V14_{path}.png');bpy.ops.render.render(write_still=True)
