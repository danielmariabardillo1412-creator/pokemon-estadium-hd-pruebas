import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
objs=[o for o in asset.all_objects if o.type=='MESH']
def bsdf(m):return m.node_tree.nodes.get('Principled BSDF')
def matches(m):
 b=bsdf(m)
 return b and any(b.inputs[i].is_linked for i in ('Base Color','Roughness','Normal'))
mats=sorted({m for o in objs for m in o.data.materials if m and matches(m)},key=lambda m:m.name)
baked=sorted([o for o in objs if any(m in mats for m in o.data.materials)],key=lambda o:o.name)
assert len(baked)>=6 and all(all(m in mats for m in o.data.materials) for o in baked)
maxn=math.ceil(math.sqrt(len(baked)))
for idx,o in enumerate(baked):
 bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.uv.smart_project(angle_limit=math.radians(65),island_margin=.045)
 bpy.ops.object.mode_set(mode='OBJECT')
 uv=o.data.uv_layers.active;uv.name='Atlas_Acabados'
 for val in uv.data:
  val.uv=((idx%maxn+.040+val.uv.x*.92)/maxn,(idx//maxn+.040+val.uv.y*.92)/maxn)
tex={}
for name,space in [('Color','sRGB'),('Rugosidad','Non-Color'),('Relieve','Non-Color')]:
 im=bpy.data.images.new('Laboratorio_'+name,1024,1024,alpha=False,float_buffer=False)
 im.colorspace_settings.name=space
 if name=='Relieve':im.generated_color=(.5,.5,1,1)
 tex[name]=im
nodes={}
for m in mats:
 ns=m.node_tree.nodes;n=ns.new('ShaderNodeTexImage');n.label='Destino temporal de horneado';nodes[m]=n
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.render.bake.margin=4
s.render.bake.use_clear=True
bpy.ops.object.select_all(action='DESELECT')
for o in baked:o.select_set(True)
bpy.context.view_layer.objects.active=baked[0]
for mode,prop in [('Color','Base Color'),('Rugosidad','Roughness'),('Relieve',None)]:
 tmp=[]
 for m in mats:
  ns=m.node_tree.nodes;lk=m.node_tree.links
  nodes[m].image=tex[mode];ns.active=nodes[m]
  if prop:
   b=bsdf(m);inp=b.inputs[prop];output=next(n for n in ns if n.type=='OUTPUT_MATERIAL')
   em=ns.new('ShaderNodeEmission')
   if inp.is_linked:lk.new(inp.links[0].from_socket,em.inputs[0])
   elif prop=='Base Color':em.inputs[0].default_value=inp.default_value
   else:
    v=inp.default_value;em.inputs[0].default_value=(v,v,v,1)
   lk.new(em.outputs[0],output.inputs['Surface']);tmp.append((m,output,em))
 bpy.ops.object.bake(type='EMIT' if prop else 'NORMAL')
 for m,output,em in tmp:
  m.node_tree.nodes.remove(em);m.node_tree.links.new(bsdf(m).outputs[0],output.inputs['Surface'])
 tex[mode].filepath_raw=str(p/f'Laboratorio_{mode}.png');tex[mode].file_format='PNG';tex[mode].save();tex[mode].pack()
for m in mats:
 ns=m.node_tree.nodes;lk=m.node_tree.links;b=bsdf(m)
 ns.remove(nodes[m])
 for mode,prop in [('Color','Base Color'),('Rugosidad','Roughness'),('Relieve','Normal')]:
  n=ns.new('ShaderNodeTexImage');n.image=tex[mode];n.label='Atlas para Godot'
  if mode=='Relieve':
   norm=ns.new('ShaderNodeNormalMap');norm.space='TANGENT';lk.new(n.outputs['Color'],norm.inputs['Color']);lk.new(norm.outputs[0],b.inputs[prop])
  else:lk.new(n.outputs['Color'],b.inputs[prop])
 bpy.context.view_layer.update()
# Sólo en la exportación: apoyo a ras de suelo y ninguna cámara o luz.
bpy.ops.object.select_all(action='DESELECT')
base=min((o.matrix_world@Vector(v)).z for o in objs for v in o.bound_box)
for o in objs:o.select_set(True);o.location.z-=base
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(p/'Laboratorio_Detallado_Godot.glb'),export_format='GLB',use_selection=True,export_apply=True,export_cameras=False,export_lights=False,export_animations=False)
(p/'Texturas_QA.json').write_text(json.dumps({'resolucion':1024,'objetos_con_atlas':len(baked),'mallas':len(objs),'materiales_horneados':[m.name for m in mats],'canales':list(tex)},indent=2,ensure_ascii=False))
