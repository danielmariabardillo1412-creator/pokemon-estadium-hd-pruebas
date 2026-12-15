import bpy,sys,json
from pathlib import Path
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
source=p.parent/'laboratorio-github-v15'/'Laboratorio_Detallado_Godot.glb'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=str(source))
objs=[o for o in s.objects if o.type=='MESH']
v=[];faces=[];normals=[];uvs=[];material_ids=[];materials=[];by_signature={}
dg=bpy.context.evaluated_depsgraph_get();surfaces_before=0
for o in objs:
 ev=o.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles()
 offset=len(v);v.extend(tuple(o.matrix_world@x.co) for x in mesh.vertices)
 normal_xf=o.matrix_world.to_3x3().inverted().transposed()
 before=set();uv=mesh.uv_layers.active
 for t in mesh.loop_triangles:
  m=mesh.materials[t.material_index]
  # Mantener cada material original para preservar atlas, canales y metales sin simplificar.
  key=m.name
  before.add(t.material_index)
  if key not in by_signature:
   by_signature[key]=len(materials);materials.append(m)
  material_ids.append(by_signature[key]);faces.append(tuple(offset+i for i in t.vertices))
  normals.extend(tuple((normal_xf@mesh.corner_normals[l].vector).normalized()) for l in t.loops)
  uvs.extend(tuple(uv.data[l].uv) if uv else (0.,0.) for l in t.loops)
 surfaces_before+=len(before)
 ev.to_mesh_clear()
mesh=bpy.data.meshes.new('Laboratorio detallado | malla agrupada');mesh.from_pydata(v,[],faces);mesh.update()
for m in materials:mesh.materials.append(m)
for f,mi in zip(mesh.polygons,material_ids):
 f.material_index=mi;f.use_smooth=True
u=mesh.uv_layers.new(name='Atlas')
assert len(u.data)==len(uvs)==len(normals)
for i,uv in enumerate(uvs):u.data[i].uv=uv
mesh.normals_split_custom_set(normals)
out=bpy.data.objects.new('Laboratorio detallado',mesh);s.collection.objects.link(out)
bpy.ops.object.select_all(action='DESELECT');out.select_set(True);bpy.context.view_layer.objects.active=out
# El modelo ya está apoyado a ras del suelo en su escena de origen.
assert abs(min(z for x,y,z in v))<1e-4
target=p/'Laboratorio_Detallado_Compacto.glb'
bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,export_apply=True,export_cameras=False,export_lights=False,export_animations=False)
(p/'Compactacion_QA.json').write_text(json.dumps({'mallas_antes':len(objs),'mallas_despues':1,'superficies_antes':surfaces_before,'superficies_despues':len(materials),'triangulos':len(faces),'antes_bytes':source.stat().st_size,'despues_bytes':target.stat().st_size},indent=2))
