import bpy,sys,math
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
col=bpy.data.collections.new('01f | Marcos de ventanas');asset.children.link(col)
ms=bpy.data.materials
m=ms.new('Aluminio anodizado gris verdoso de ventanas');m.diffuse_color=(.29,.365,.35,1);m.use_nodes=True
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.43;bs.inputs['Metallic'].default_value=.58
rubber=ms['Goma oscura en apoyos']
def ring(n,outer,inner,front,back,material,bevel):
 k=len(outer);assert k==len(inner) and k>=4
 verts=[(x,y,z) for y in (front,back) for loop in (outer,inner) for x,z in loop]
 faces=[]
 for i in range(k):
  j=(i+1)%k
  faces.extend([(i,j,j+k,i+k),(i+2*k,i+3*k,j+3*k,j+2*k),(i,i+2*k,j+2*k,j),(i+k,j+k,j+3*k,i+3*k)])
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update()
 o=bpy.data.objects.new(n,mesh);col.objects.link(o);mesh.materials.append(material)
 if bevel:
  mod=o.modifiers.new('Bisel del perfil','BEVEL');mod.segments=2;mod.width=bevel
  wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
def rect(x0,x1,z0,z1):
 return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
windows=sorted((o for o in asset.objects if o.name.startswith('Frente | vidrio retranqueado ')),key=lambda a:a.name)
for i,o in enumerate(windows):
 v=[o.matrix_world@q.co for q in o.data.vertices]
 x0=min(q.x for q in v);x1=max(q.x for q in v);z0=min(q.z for q in v);z1=max(q.z for q in v)
 expansion=.030 if x1-x0>.26 else .024
 outer=rect(x0-expansion,x1+expansion,z0-.021,z1+expansion)
 inner=rect(x0+.014,x1-.014,z0+.014,z1-.014)
 ring('Ventana | marco de aluminio '+str(i+1),outer,inner,-1.647,-1.593,m,.006)
 ring('Ventana | junta de goma '+str(i+1),inner,rect(x0+.026,x1-.026,z0+.023,z1-.023),-1.621,-1.575,rubber,.002)
# Sigue la curva de la pieza de vidrio, no un rectángulo superpuesto.
o=bpy.data.objects['Frente | fondo del hueco superior']; vs=[o.matrix_world@v.co for v in o.data.vertices]
y0=min(q.y for q in vs); arch=[(q.x,q.z) for q in vs if abs(q.y-y0)<.0001]
assert len(arch)>12
cx=(min(x for x,z in arch)+max(x for x,z in arch))*.5
cz=(min(z for x,z in arch)+max(z for x,z in arch))*.5
def resize(fx,fz):return [(cx+(x-cx)*fx,cz+(z-cz)*fz) for x,z in arch]
ring('Ventana alta | marco arqueado',resize(1.13,1.20),resize(.942,.92),-1.65,-1.593,m,.005)
ring('Ventana alta | junta interior',resize(.942,.92),resize(.91,.884),-1.621,-1.574,rubber,.002)
assert len(windows)==4
detail=bpy.data.objects['Detalle exterior']
rig=detail.users_collection[0]
d=bpy.data.cameras.new('Ventanas | vista de inspección');d.type='ORTHO';d.ortho_scale=6.7
cam=bpy.data.objects.new(d.name,d);rig.objects.link(cam)
at=Vector((.12,-1.46,1.18));cam.location=at+Vector((-1.7,-13,4.0));cam.rotation_euler=(at-cam.location).to_track_quat('-Z','Y').to_euler()
s.camera=detail;s.cycles.samples=36
s.render.filepath='//Laboratorio_V18_Detalle.png'
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V18_Marcos.blend'),compress=True)
for path,c in [('Detalle',detail),('Ventanas',cam)]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V18_{path}.png');bpy.ops.render.render(write_still=True)
