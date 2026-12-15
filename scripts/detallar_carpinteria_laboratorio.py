import bpy,math,sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
col=bpy.data.collections.new('01e | Carpintería, ventilación y bajante');asset.children.link(col)
ms=bpy.data.materials
def mat(n,c,rough,metal):
 m=ms.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 return m
powder=mat('Perfilería lacada verde pizarra',(.20,.29,.28),.48,.46)
alu=mat('Aluminio cepillado claro',(.40,.46,.445),.36,.74)
fin=mat('Lama metálica verde gris',(.21,.32,.31),.48,.54)
gasket=ms['Goma oscura en apoyos']
def finish(o,n,m,b):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.name=n
 if m:o.data.materials.append(m)
 if b:
  be=o.modifiers.new('Bisel fino','BEVEL');be.width=b;be.segments=2
  wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
def box(n,x,y,z,w,d,h,m,b=.004):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h*.5));o=bpy.context.object;o.dimensions=(w,d,h)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,n,m,b)
def cylinder_between(n,a,b,r,m,vertices=24):
 a,b=Vector(a),Vector(b)
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=(b-a).length,location=(a+b)*.5)
 o=finish(bpy.context.object,n,m,.003);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return o
def tube(n,pts,r,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=r;c.bevel_resolution=4;c.use_fill_caps=True
 curve=c.splines.new('BEZIER');curve.bezier_points.add(len(pts)-1)
 for q,p0 in zip(curve.bezier_points,pts):q.co=p0;q.handle_left_type='AUTO';q.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,c);col.objects.link(o);c.materials.append(m)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 return o
# La marquesina se entiende ahora como una pieza montada: faldón, perfil posterior y dos ménsulas.
canopy=bpy.data.objects['Acceso | marquesina corta']
cx=1.03
box('Marquesina | canto plegado inferior',cx,-2.154,.963,2.095,.043,.053,powder,.010)
box('Marquesina | canal fino de sombra',cx,-1.839,.948,1.98,.49,.032,alu,.008)
for x in (.12,1.94):
 box('Marquesina | placa de fijación',x,-1.620,.758,.095,.044,.246,powder,.013)
 cylinder_between('Marquesina | brazo diagonal', (x,-1.632,.787),(x,-1.995,.954),.028,alu,12)
 for zz in (.810,.931):
  cylinder_between('Marquesina | tornillo de anclaje',(x,-1.655,zz),(x,-1.672,zz),.015,alu,10)
# Perfiles de los paños altos y travesaño de las hojas: se mantiene el arco.
for x in (.74,1.36):
 box('Acceso | travesaño de hoja',x,-1.704,.352,.45,.028,.027,powder,.004)
for x in (.42,2.14):
 x-=.25
 box('Acceso | junta horizontal del paño lateral',x,-1.708,.51,.245,.023,.021,powder,.005)
 for xx in (x-.119,x+.119):
  box('Acceso | junquillo del paño lateral',xx,-1.703,.283,.021,.022,.49,alu,.004)
# Los dos huecos de cubierta tienen lamas reales, apoyadas en sus marcos.
for name,wide,deep,n in [('Azotea | ranura izquierda',1.22,.235,11),('Azotea | ranura lateral',.50,.205,5)]:
 o=bpy.data.objects[name]
 x,y,z=o.location
 # Rebajar el fondo respecto al borde, de modo que quede sombra entre las lamas.
 for sy in (-1,1):
  box('Ventilación | canto de la rejilla',x,y+sy*deep*.49,z+.008,wide,.026,.034,powder,.006)
 for i in range(n):
  xx=x+wide*((i+.5)/n-.5)
  lama=box('Ventilación | lama inclinada',xx,y,z+.006,wide/n*.60,deep*.94,.032,fin,.004)
  lama.rotation_euler.y=math.radians(21)
# Tapas de mantenimiento enrasadas, sin convertir la cubierta en un piso extra.
for x,w in [(-1.65,1.01),(2.78,.53)]:
 box('Cubierta | junta baja de chapa',x,-1.00,2.445,w,.47,.008,gasket,.004)
 box('Cubierta | tapa registrable',x,-1.00,2.451,w-.035,.438,.019,ms['Perfil claro satinado'],.009)
# Bajante en la esquina menos visible: casquillos al muro y salida al pie, no una tubería colgando.
left=bpy.data.objects['Cuerpo | costados curvos continuos']
def surface(y,z):
 ok,v,n,i=left.ray_cast(Vector((-5,y,z)),Vector((1,0,0)))
 assert ok
 return v.x
yp=.99
coords=[(-3.55,1.10,2.37),(-3.55,1.045,2.24)]
for z in (2.11,1.84,1.51,1.12,.78,.49,.29):
 coords.append((surface(yp,z)-.068,yp,z))
coords.append((surface(yp,.26)-.20,yp-.05,.161))
tube('Desagüe | bajante gris verdosa',coords,.041,powder)
for z in (1.84,1.12,.49):
 x=surface(yp,z)
 cylinder_between('Desagüe | abrazadera', (x-.068,yp,z-.023),(x-.068,yp,z+.023),.055,alu)
 box('Desagüe | apoyo a pared',x-.042,yp,z-.017,.078,.105,.034,powder,.007)
end=Vector(coords[-1]);cylinder_between('Desagüe | boca oscura',end+Vector((.008,0,.005)),end+Vector((-.006,0,-.005)),.033,gasket)
# Preparar una lectura de cerca, con la misma luz y cámara general del modelo anterior.
s.cycles.samples=36
cam=bpy.data.objects['Apertura | laboratorio aislado']; detail=bpy.data.objects['Detalle exterior']; access=bpy.data.objects['Detalle de acabados | acceso']
rig=cam.users_collection[0]
d=bpy.data.cameras.new('Detalle técnico | cubierta y bajante');d.type='ORTHO';d.ortho_scale=7.6
roof=bpy.data.objects.new(d.name,d);rig.objects.link(roof)
t=Vector((-.95,.10,2.2));roof.location=t+Vector((-8,-2,7));roof.rotation_euler=(t-roof.location).to_track_quat('-Z','Y').to_euler()
s.camera=detail;s.render.filepath='//Laboratorio_V17_Detalle.png'
s['Nota de acabado']='Los detalles de construcción se han interpretado sin cambiar el volumen del original. Esta revisión aún no es el GLB de Godot.'
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V17_Detallado.blend'),compress=True)
for path,camera in [('Detalle',detail),('Acceso',access),('Cubierta',roof),('Apertura',cam)]:
 s.camera=camera;s.render.filepath=str(p/f'Laboratorio_V17_{path}.png');bpy.ops.render.render(write_still=True)
