import bpy,math,sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
body=bpy.data.objects['Cuerpo | costados curvos continuos']
plinth=bpy.data.objects['Zócalo | sigue el pie de la pared']
ms=bpy.data.materials
rim=ms['Perfil claro satinado']; old=plinth.data.materials[0]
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
def surface(y,z):
 ok,vec,n,idx=body.ray_cast(Vector((-5,y,z)),Vector((1,0,0)))
 assert ok,(y,z)
 return vec.x
coords=[(-.85,.56,.25,.19),(-.32,.56,.24,.185),(.22,.56,.24,.185),(.77,.56,.22,.185)]
layout=[]
for y,z,w,h in coords:
 q=[(y-w/2,z-h/2),(y-w/2,z+h/2),(y+w/2,z+h/2),(y+w/2,z-h/2)]
 layout.append([(surface(yy,zz),yy,zz) for yy,zz in q])
for o in list(asset.objects):
 if o.name.startswith('Lateral visible |'):bpy.data.objects.remove(o,do_unlink=True)
for idx,vs in enumerate(layout,1):
 def layer(t):return [(x+t,y,z) for x,y,z in reversed(vs)]
 cutter=prism('Corte temporal',layer(-.13),layer(.088))
 mod=body.modifiers.new('Rebaje lateral','BOOLEAN');mod.solver='EXACT';mod.operation='DIFFERENCE';mod.object=cutter
 bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
 prism(f'Lateral | fondo retranqueado {idx}',layer(.062),layer(.082),vent,.005)
 for k,t in enumerate((.33,.68)):
  q=[]
  for a,b in [(vs[0],vs[1]),(vs[0],vs[1]),(vs[3],vs[2]),(vs[3],vs[2])]:
   fac=t+(.044 if len(q) in (1,2) else -.044)
   q.append(tuple(i+(j-i)*fac for i,j in zip(a,b)))
  prism(f'Lateral | lama {idx}.{k}',[(x+.035,y,z) for x,y,z in reversed(q)],[(x+.061,y,z) for x,y,z in reversed(q)],rim,.003)
# Un solo zócalo continuo. Se ensancha discretamente al frente para recibir el revestimiento.
rings=[(.022,plinth.dimensions.x/2-.022,1.58,1.42,.19),(.07,plinth.dimensions.x/2,1.61,1.44,.19),(.158,plinth.dimensions.x/2,1.60,1.44,.19),(.23,plinth.dimensions.x/2-.04,1.54,1.40,.17)]
verts=[]
for z,x,fr,back,r in rings:
 for cx,cy,start in [(x-r,back-r,0),(-x+r,back-r,90),(-x+r,-fr+r,180),(x-r,-fr+r,270)]:
  for j in range(9):
   t=math.radians(start+90*j/8)
   verts.append((cx+r*math.cos(t),cy+r*math.sin(t),z))
n=36
faces=[tuple(reversed(range(n)))]+[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(len(rings)-1) for j in range(n)]+[tuple(range(len(verts)-n,len(verts)))]
make('Zócalo continuo | apoyo del revestimiento',verts,faces,old,.015)
bpy.data.objects.remove(plinth,do_unlink=True)
# Remate frontal bajo y pálido, unido al zócalo y por debajo de los vanos.
lo=[(-2.70,-1.59,.18),(2.70,-1.59,.18),(2.70,-1.27,.18),(-2.70,-1.27,.18)]
hi=[(x,y,.39 if y<-1.5 else .41) for x,y,z in lo]
prism('Zócalo | encuentro con la fachada',lo,hi,rim,.026)
main=bpy.data.objects['Apertura | laboratorio aislado']
rig=main.users_collection[0]
d=bpy.data.cameras.new('Lateral izquierdo | revisión');d.type='ORTHO';d.ortho_scale=8.7
cam=bpy.data.objects.new(d.name,d);rig.objects.link(cam);cam.location=(-11,-8,4.7);cam.rotation_euler=(Vector((0,0,1.8))-cam.location).to_track_quat('-Z','Y').to_euler()
assert sum(o.name.startswith('Lateral | fondo retranqueado') for o in asset.objects)==4
s.camera=main;s.cycles.samples=16;s.render.filepath='//Laboratorio_V06_Apertura.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V06.blend'),compress=True)
for name,c in [('Apertura',main),('Lateral',cam)]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V06_{name}.png');bpy.ops.render.render(write_still=True)
