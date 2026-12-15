import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
# Acabados PBR sencillos y portables: la diferenciación no depende de la iluminación de prueba.
finish={
 'Cubierta esmaltada blanca':((.79,.84,.82),.57,.03),
 'Perfil claro satinado':((.76,.81,.79),.49,.08),
 'Revestimiento claro lateral':((.65,.73,.705),.68,0),
 'Fachada verde agua':((.235,.505,.468),.61,.02),
 'Hormigón mineral claro':((.445,.465,.445),.82,0),
 'Cristal oscuro del acceso':((.025,.060,.064),.235,.19),
 'Cristal ahumado azul verdoso':((.035,.115,.118),.26,.19),
 'Carcasa blanca de la esfera':((.84,.875,.86),.315,.04),
 'Esfera | esmalte inferior gris claro':((.53,.67,.64),.42,.06),
 'Cubierta | verde agua de la bancada':((.25,.44,.41),.61,.09),
 'Superficie de mantenimiento':((.53,.61,.58),.72,0),
 'Esfera | acento aguamarina':((.35,.61,.56),.31,.10),
}
for name,(color,rough,metal) in finish.items():
 m=bpy.data.materials[name];b=m.node_tree.nodes.get('Principled BSDF')
 m.diffuse_color=b.inputs['Base Color'].default_value=(*color,1)
 m.roughness=b.inputs['Roughness'].default_value=rough
 m.metallic=b.inputs['Metallic'].default_value=metal
meshes=[o for o in asset.objects if o.type=='MESH']
def stats(objects):
 dg=bpy.context.evaluated_depsgraph_get(); coords=[]; tris=0; slots=set()
 for o in objects:
  ev=o.evaluated_get(dg); me=ev.to_mesh();me.calc_loop_triangles()
  tris+=len(me.loop_triangles)
  coords.extend(tuple(o.matrix_world@v.co) for v in me.vertices)
  slots.update(m.name for m in o.data.materials if m)
  ev.to_mesh_clear()
 return {'mallas':len(objects),'triangulos':tris,'materiales':len(slots),'min':[min(v[i] for v in coords) for i in range(3)],'max':[max(v[i] for v in coords) for i in range(3)]}
main=bpy.data.objects['Apertura | laboratorio aislado']; detail=bpy.data.objects['Detalle exterior']
s.camera=main;s.cycles.samples=24
s.render.filepath='//Laboratorio_V08_Apertura.png'
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects['Cuerpo | costados curvos continuos']
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V08.blend'),compress=True)
before=stats(meshes)
# Bajar sólo la exportación al suelo; mantener posición de cámaras y geometría editables.
for o in meshes:o.location.z-=before['min'][2]
bpy.context.view_layer.update()
expected=stats(meshes)
bpy.ops.export_scene.gltf(filepath=str(p/'Laboratorio_Exterior_V08.glb'),export_format='GLB',use_selection=True,export_apply=True,export_cameras=False,export_lights=False,export_animations=False)
for o in meshes:o.location.z+=before['min'][2]
bpy.context.view_layer.update()
for name,c in [('Apertura',main),('Detalle',detail)]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V08_{name}.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p/'Laboratorio_Exterior_V08.glb'))
objects=list(bpy.context.scene.objects);actual=stats([o for o in objects if o.type=='MESH'])
assert all(o.type in {'MESH','EMPTY'} for o in objects)
assert expected['triangulos']==actual['triangulos']
assert expected['mallas']==actual['mallas']
assert expected['materiales']==actual['materiales']
assert max(abs(i-j) for a in ('min','max') for i,j in zip(expected[a],actual[a]))<.001
assert abs(actual['min'][2])<.001
(p/'Exportacion_QA.json').write_text(json.dumps({'exportado':expected,'reimportado_en_blender':actual,'probado_en_godot':False,'integrado_en_plaza':False},indent=2))
