import bpy,math,sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
body=bpy.data.objects['Cuerpo | costados curvos continuos']
ms=bpy.data.materials
rim=ms['Perfil claro satinado']; old=ms['Hormigón mineral claro']
panel=ms['Perfilería verde gris']
vent=panel.copy();vent.name='Lateral | ventilación verde gris mate'; vent.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.65
def make(n,v,f,m=None,bevel=0):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new(n,me);asset.objects.link(o)
 if m:me.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Bisel fino','BEVEL');mod.width=bevel;mod.segments=3
  wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
def prism(n,c0,c1,m=None,b=0):
 return make(n,c0+c1,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,b)
# Las superficies ocultas se terminan sin atribuirles detalles del original.
def xy_on_face(face,u,z):
 origin=Vector((5,u,z)) if face=='este' else Vector((u,5,z))
 direction=Vector((-1,0,0)) if face=='este' else Vector((0,-1,0))
 ok,v,n,idx=body.ray_cast(origin,direction)
 assert ok,(face,u,z)
 return tuple(v)
def add_recess(name,face,u,z,w,h,depth,m,louvers=0):
 q=[(u-w/2,z-h/2),(u-w/2,z+h/2),(u+w/2,z+h/2),(u+w/2,z-h/2)]
 if face=='trasera':q.reverse()
 def plane(coords,d):
  out=[]
  for uu,zz in coords:
   x,y,z0=xy_on_face(face,uu,zz)
   out.append((x+d,y,z0) if face=='este' else (x,y+d,z0))
  return out
 outside=plane(q,.14);inside=plane(q,-depth)
 glass1=plane(q,-depth+.021);glass2=plane(q,-depth+.006)
 slats=[]
 for i in range(louvers):
  zz=z-h/2+h*(i+1)/(louvers+1)
  qq=[(u-w/2+.011,zz-.008),(u-w/2+.011,zz+.008),(u+w/2-.011,zz+.008),(u+w/2-.011,zz-.008)]
  if face=='trasera':qq.reverse()
  slats.append((plane(qq,-.028),plane(qq,-.05)))
 cutter=prism('Corte temporal',outside,inside)
 mod=body.modifiers.new('Rebaje exterior','BOOLEAN');mod.solver='EXACT';mod.operation='DIFFERENCE';mod.object=cutter
 bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
 prism(name,glass1,glass2,m,.005)
 for i,(a,b) in enumerate(slats,1):prism(f'{name} | lama {i}',a,b,rim,.003)
for index,y in enumerate((-.85,-.32,.22,.77),1):
 add_recess(f'Derecha | rejilla baja {index}','este',y,.56,.235,.185,.092,vent,2)
add_recess('Trasera | respiradero horizontal','trasera',-1.11,1.40,1.22,.19,.075,vent,3)
add_recess('Trasera | tapa de mantenimiento','trasera',1.25,.78,.62,.75,.062,rim)
# Marca en el archivo la diferencia entre medición e interpretación.
s['Nota de la referencia']='Fachada, costado izquierdo y azotea cotejados con la captura. Trasera y lateral derecho inferidos.'
main=bpy.data.objects['Apertura | laboratorio aislado'];rig=main.users_collection[0]
d=bpy.data.cameras.new('Trasera y derecha | revisión');d.type='ORTHO';d.ortho_scale=9.6
cam=bpy.data.objects.new(d.name,d);rig.objects.link(cam);cam.location=(10,13,7.3);cam.rotation_euler=(Vector((0,0,2.1))-cam.location).to_track_quat('-Z','Y').to_euler()
ld=bpy.data.lights.new('Relleno trasero | revisión','AREA');ld.energy=540;ld.shape='DISK';ld.size=6
lo=bpy.data.objects.new(ld.name,ld);rig.objects.link(lo);lo.location=(1,8,7);lo.rotation_euler=(Vector((0,1,1.5))-lo.location).to_track_quat('-Z','Y').to_euler()
lo.hide_render=True
s.camera=main;s.cycles.samples=16;s.render.filepath='//Laboratorio_V07_Apertura.png'
assert not any(o.name.startswith('Corte temporal') for o in asset.objects)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V07.blend'),compress=True)
for name,c in [('Apertura',main),('Trasera',cam)]:
 lo.hide_render=c==main;s.camera=c;s.render.filepath=str(p/f'Laboratorio_V07_{name}.png');bpy.ops.render.render(write_still=True)
