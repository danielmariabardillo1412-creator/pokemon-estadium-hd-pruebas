import bpy,sys,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
objs=[o for o in asset.objects if o.type=='MESH']
v=[];faces=[];normals=[];material_ids=[];materials=[];by_signature={}
dg=bpy.context.evaluated_depsgraph_get()
surfaces_before=0
for o in objs:
 ev=o.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles()
 offset=len(v);v.extend(tuple(o.matrix_world@x.co) for x in mesh.vertices)
 normal_xf=o.matrix_world.to_3x3().inverted().transposed()
 before=set()
 for t in mesh.loop_triangles:
  m=mesh.materials[t.material_index]
  b=m.node_tree.nodes.get('Principled BSDF')
  assert b and not any(i.is_linked for i in b.inputs)
  key=tuple(round(float(x),6) for x in (*b.inputs['Base Color'].default_value,b.inputs['Metallic'].default_value,b.inputs['Roughness'].default_value))
  before.add(t.material_index)
  if key not in by_signature:
   by_signature[key]=len(materials);materials.append(m)
  material_ids.append(by_signature[key])
  faces.append(tuple(offset+i for i in t.vertices))
  normals.extend(tuple((normal_xf@mesh.corner_normals[l].vector).normalized()) for l in t.loops)
 surfaces_before+=len(before)
 ev.to_mesh_clear()
mesh=bpy.data.meshes.new('Laboratorio agrupado por material');mesh.from_pydata(v,[],faces);mesh.update()
for m in materials:mesh.materials.append(m)
for f,mi in zip(mesh.polygons,material_ids):
 f.material_index=mi;f.use_smooth=True
mesh.normals_split_custom_set(normals)
out=bpy.data.objects.new('Laboratorio exterior',mesh);asset.objects.link(out)
for o in objs:o.hide_render=True
bpy.ops.object.select_all(action='DESELECT');out.select_set(True);bpy.context.view_layer.objects.active=out
# El GLB no incluye cámaras, luces ni los objetos editables.
floor=min(z for x,y,z in v)
out.location.z=-floor
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(p/'Laboratorio_V10_Godot_Compacto.glb'),export_format='GLB',use_selection=True,export_apply=True,export_cameras=False,export_lights=False,export_animations=False)
(p/'Compactacion_QA.json').write_text(json.dumps({'mallas_antes':len(objs),'mallas_despues':1,'superficies_antes':surfaces_before,'superficies_despues':len(materials),'triangulos_antes':len(faces),'triangulos_despues':len(mesh.polygons),'base_glb':0.0,'original_editable_modificado':False},indent=2))
