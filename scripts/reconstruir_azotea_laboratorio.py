import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
ball=bpy.data.objects['Esfera blanca superior']
cam=bpy.data.objects['Apertura | laboratorio aislado'];rig=cam.users_collection[0]
for o in list(asset.objects):
 if o.name.startswith(('Esfera | plinto circular','Esfera | apoyo','Anexo bajo de cubierta','Remate claro del anexo','Unidad pequeña de cubierta','Paso técnico claro a cubierta','Esfera | junta de la carcasa')):
  bpy.data.objects.remove(o,do_unlink=True)
ms=bpy.data.materials
def mat(n,c,rough,metal=0):
 m=ms.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 return m
rim=ms['Perfil claro satinado'];teal=ms['Fachada verde agua'];deep=ms['Cristal ahumado azul verdoso']
mount=mat('Cubierta | verde agua de la bancada',(.24,.45,.43),.48,.08)
slot=mat('Cubierta | ranura protegida',(.10,.19,.19),.56,.14)
coupler=mat('Esfera | acento aguamarina',(.39,.65,.60),.32,.19)
trim=mat('Esfera | ribete gris verdoso',(.32,.43,.42),.50,.08)
bottom=mat('Esfera | esmalte inferior gris claro',(.59,.72,.69),.49)
def finish(o,n,m,b=0):
 for col in list(o.users_collection):col.objects.unlink(o)
 asset.objects.link(o);o.name=n;o.data.materials.append(m)
 if b:
  be=o.modifiers.new('Canto redondeado','BEVEL');be.width=b;be.segments=3
  wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
def box(n,x,y,z,w,d,h,m,b=.03):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2));o=bpy.context.object;o.dimensions=(w,d,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,n,m,b)
def poly(n,points,z,h,m,b=.035):
 v=[(x,y,z) for x,y in points]+[(x,y,z+(h[i] if isinstance(h,list) else h)) for i,(x,y) in enumerate(points)]
 k=len(points); f=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]
 f += [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update()
 o=bpy.data.objects.new(n,mesh);asset.objects.link(o);return finish(o,n,m,b)
# Bancada continua, rectangular achaflanada, extendida hacia la derecha.
outline=[(-.78,-.56),(2.57,-.56),(3.10,-.23),(3.10,.59),(2.64,.94),(-.78,.94),(-1.03,.62),(-1.03,-.31)]
poly('Azotea | bancada no circular',outline,2.426,.32,mount,.055)
# La cuna rectangular sostiene la esfera y es parte de la bancada.
box('Azotea | cuna baja de la esfera',.34,.42,2.66,1.58,1.10,.22,rim,.095)
# A la derecha asoma una caja baja con una ranura oscura en el plano superior.
box('Azotea | caja lateral clara',2.03,.46,2.73,1.05,.72,.23,rim,.065)
box('Azotea | ranura lateral',1.98,.49,2.958,.54,.24,.028,slot,.036)
# La sombra alargada de la izquierda se lee como una ranura baja, no una torre.
box('Azotea | placa alargada izquierda',-2.49,.62,2.439,1.54,.48,.045,rim,.035)
box('Azotea | ranura izquierda',-2.50,.62,2.480,1.26,.265,.022,slot,.04)
ball.data.materials.append(bottom)
for polyface in ball.data.polygons:
 if polyface.center.z<-.39: polyface.material_index=1
dz=-.40;r=math.sqrt(1.22**2-dz*dz)
bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=10,location=ball.location+Vector((0,0,dz)),major_radius=r-.007,minor_radius=.034)
o=finish(bpy.context.object,'Esfera | junta visible',trim)
for f in o.data.polygons:f.use_smooth=True
# Disco visible a la derecha de la esfera en el original; no se presupone su función.
axis=Vector((.12,-.98,-.10)).normalized()
anchor=ball.location+axis*1.193+Vector((0,0,-.20))
def disc(n,r,d,pos,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=pos)
 o=finish(bpy.context.object,n,m,.025);o.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
disc('Esfera | aro de la pieza aguamarina',.285,.12,anchor,trim)
disc('Esfera | pieza frontal aguamarina',.215,.065,anchor+axis*.075,coupler)
disc('Esfera | disco claro',.135,.045,anchor+axis*.118,rim)
s.camera=cam;s.cycles.samples=16;s.render.filepath='//Laboratorio_V04_Apertura.png'
assert not any('apoyo verde agua' in o.name for o in asset.objects)
assert 2.66+.22>ball.location.z-1.22
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V04.blend'),compress=True)
for path,c in [('Apertura',cam),('Detalle',bpy.data.objects['Detalle exterior'])]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V04_{path}.png');bpy.ops.render.render(write_still=True)
