import bpy,sys,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]); neutral=bpy.context.scene
neutral.name='01 · Cotejo neutro'
bpy.ops.scene.new(type='LINK_COPY')
day=bpy.context.scene;day.name='02 · Luz exterior de prueba'
studio=next(c for c in day.collection.children if c.name.startswith('Estudio | luces'))
day.collection.children.unlink(studio)
assert studio in neutral.collection.children.values()
building=bpy.data.collections['02 Estadio central']
assert building in neutral.collection.children.values() and building in day.collection.children.values()
assert neutral.camera==day.camera
lights=bpy.data.collections.new('Estudio | luz exterior independiente')
day.collection.children.link(lights)
def light(n,t,E,loc,at,color,size=0.):
 d=bpy.data.lights.new(n,t);d.energy=E;d.color=color
 if t=='AREA':d.size=size
 else:d.angle=size
 o=bpy.data.objects.new(n,d);lights.objects.link(o);o.location=loc
 o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
world=bpy.data.worlds.new('Exterior | cielo suave');world.use_nodes=True;day.world=world
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.61,.71,.88,1)
bg.inputs[1].default_value=.43
sun=light('Exterior | sol de lado','SUN',3.65,(-13,-8,13),(-.60,2.50,3.),(1,.944,.82),.12)
bounce=light('Exterior | rebote del pavimento','AREA',185,(2,-9,4),(-.60,2.50,3.8),(1,.984,.914),12)
day.cycles.samples=32
day.cycles.use_denoising=False
day.render.film_transparent=True
day.view_settings.view_transform='Khronos PBR Neutral'
day.view_settings.exposure=-.25
day.render.filepath=str(p/'Exterior_Prueba.png')
bpy.ops.render.render(write_still=True)
day.render.filepath='//Estadio_Exterior_Prueba.png'
assert neutral.world!=day.world
assert 'Estudio | luz exterior independiente' not in neutral.collection.children
assert len(building.all_objects)==418
report={'escena_neutra':neutral.name,'escena_exterior':day.name,'misma_coleccion_estadio':True,'misma_camara':True,'modelado_alterado':False,'plaza_local_editada':False,'exterior_solo_estudio':True}
(p/'Estadio_Prueba_Luz_QA.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Editable_Luz_Exterior.blend'),compress=True)
