import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]);c=bpy.data.collections['02 Estadio central']
parts=[o for o in c.all_objects if o.name.startswith(('Fachada | panel modular','Fachada | hombro circular'))]
assert len(parts)==17
mats={}
for ob in parts:
 for slot in ob.material_slots:
  m=slot.material
  if m.name.endswith(' · juntas del estadio'):continue
  if m.name not in mats:
   mm=mats[m.name]=m.copy();mm.name=m.name+' · juntas del estadio'
  slot.material=mats[m.name]
for m in mats.values():
 n=m.node_tree.nodes; l=m.node_tree.links
 bs=next(z for z in n if z.type=='BSDF_PRINCIPLED')
 old=bs.inputs['Base Color'].default_value[:]
 g=n.new('ShaderNodeNewGeometry');xyz=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],xyz.inputs[0])
 def op(kind,a,b=None,label=''):
  node=n.new('ShaderNodeMath');node.operation=kind;node.label=label
  for i,nodeval in enumerate((a,b)):
   if nodeval is None:continue
   if isinstance(nodeval,(float,int)):node.inputs[i].default_value=nodeval
   else:l.new(nodeval,node.inputs[i])
  return node.outputs[0]
 def ramp(x,a,b,c=0.,d=1.):
  r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.clamp=True;l.new(x,r.inputs['Value'])
  for k,v in zip(('From Min','From Max','To Min','To Max'),(a,b,c,d)):r.inputs[k].default_value=v
  return r.outputs[0]
 x=op('ADD',xyz.outputs['X'],.60);y=op('SUBTRACT',xyz.outputs['Y'],2.50);z=xyz.outputs['Z']
 a=op('ARCTAN2',y,x)
 # 16 regular divisions are the best fit to the central and side traces;
 # the rear continuation is reconstructed, not visible in the screenshot.
 phase=op('MULTIPLY',a,8.)
 r=op('ADD',op('MULTIPLY',op('MULTIPLY',x,x),1),op('MULTIPLY',y,y));r=op('SQRT',r)
 dist=op('MULTIPLY',op('ABSOLUTE',op('SINE',phase)),op('MULTIPLY',r,.125))
 vmask=ramp(dist,.012,.043,1.,0.)
 # Stronger in the panel course. Fade near the lowest door surround and
 # on the very top where the original dark opening takes over.
 vlow=ramp(z,.62,3.54,.20,1.)
 vhigh=ramp(z,5.88,6.53,1.,.78)
 vm=op('MULTIPLY',op('MULTIPLY',vmask,vlow),vhigh)
 # The first horizontal joint meets the existing assembly seam exactly.
 h1=ramp(op('ABSOLUTE',op('SUBTRACT',z,5.997)),.025,.080,1.,0.)
 h2=ramp(op('ABSOLUTE',op('SUBTRACT',z,3.48)),.018,.067,1.,0.)
 strength=op('MAXIMUM',op('MULTIPLY',vm,.65),op('MAXIMUM',op('MULTIPLY',h1,1.),op('MULTIPLY',h2,.62)))
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.label='Sombra fina de juntas';mix.inputs[1].default_value=old;mix.inputs[2].default_value=(*[x*.57 for x in old[:3]],1)
 l.new(strength,mix.inputs[0]);l.new(mix.outputs[0],bs.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Strength'].default_value=.31;bump.inputs['Distance'].default_value=.028;bump.label='Surco suave, no moldura añadida'
 if bs.inputs['Normal'].is_linked:l.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 l.new(strength,bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
s=bpy.context.scene
s.render.film_transparent=True;s.cycles.samples=36;s.cycles.use_denoising=False
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.filepath='//Estadio_Frontal.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Juntas_Editable.blend'),compress=True)
for nm in ['Inicio','Trasera']:
 if nm=='Trasera':
  cam=s.camera;cam.location.y=5.-cam.location.y;cam.rotation_euler=(Vector((-.60,2.50,3.8))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(p/f'Circular_{nm}.png')
 bpy.ops.render.render(write_still=True)
