import bpy,math,sys,hashlib
from pathlib import Path
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
roof=[o for o in asset.objects if o.name.startswith(('Azotea','Esfera'))]
def fingerprint(objects):
 return hashlib.sha256(repr([(o.name,tuple(o.location),[tuple(v.co) for v in o.data.vertices]) for o in sorted(objects,key=lambda x:x.name)]).encode()).hexdigest()
original=fingerprint(roof)
for o in list(asset.objects):
 if o.name.startswith(('Acceso |','Frente | hueco superior','Ventana frontal |')):
  bpy.data.objects.remove(o,do_unlink=True)
ms=bpy.data.materials
rim=ms['Perfil claro satinado'];teal=ms['Fachada verde agua'];deep=ms['Cristal oscuro del acceso'];plinth=ms['Hormigón mineral claro'];pane=ms['Cristal ahumado azul verdoso'];frames=ms['Perfilería verde gris']
front=bpy.data.objects['Revestimiento frontal verde agua']
def finish(o,n,m,b=0):
 for col in list(o.users_collection):col.objects.unlink(o)
 asset.objects.link(o);o.name=n
 if m:o.data.materials.append(m)
 if b:
  be=o.modifiers.new('Bisel fino','BEVEL');be.width=b;be.segments=3
  wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
def prism(n,q,y0,y1,m,b=0):
 a=len(q);v=[(x,y,z) for y in (y0,y1) for x,z in q]
 # El contorno antihorario en x,z tiene normal hacia -Y.
 f=[tuple(range(a)),tuple(range(2*a-1,a-1,-1))]
 f += [(i,i+a,(i+1)%a+a,(i+1)%a) for i in range(a)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update()
 o=bpy.data.objects.new(n,mesh);asset.objects.link(o);return finish(o,n,m,b)
def arch(x,z,w,h,shoulder=.48):
 return [(x-w/2,z),(x+w/2,z)]+[(x+w/2*math.cos(i*math.pi/24),z+h*shoulder+h*(1-shoulder)*math.sin(i*math.pi/24)) for i in range(25)]
def rectangle(x,z,w,h):
 return [(x-w/2,z),(x+w/2,z),(x+w/2,z+h),(x-w/2,z+h)]
def cut(o,q):
 tool=prism('Corte temporal',q,-2.36,-1.23,None)
 mod=o.modifiers.new('Rebaje real de fachada','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool
 bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0);bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(tool,do_unlink=True)
def box(n,x,y,z,w,d,h,m,b=.018):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2));o=bpy.context.object;o.dimensions=(w,d,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,n,m,b)
# Acceso bajo la marquesina: vano central arqueado con jambas iluminadas por ambiente.
x=1.28
cut(front,arch(x,.225,1.30,1.00))
prism('Acceso | plano oscuro al fondo',arch(x,.22,1.34,1.02),-1.571,-1.53,deep,.012)
outer=prism('Acceso | marco arqueado',arch(x,.20,1.48,1.10),-1.755,-1.56,rim)
cut(outer,arch(x,.18,1.10,.99))
box('Acceso | montante',x,-1.680,.24,.046,.09,.69,frames,.007)
for xx in (.42,2.14):
 box('Acceso | paño lateral de vidrio',xx,-1.638,.30,.29,.085,.64,pane,.021)
box('Acceso | marquesina corta',x,-1.84,1.23,2.20,.69,.13,rim,.047)
box('Acceso | umbral continuo',x,-1.94,.04,2.12,.91,.165,plinth,.047)
# Hueco de sombra sobre la marquesina: arqueado, en vez de un cuadrado pegado.
q=arch(.93,1.48,.63,.36,.25)
cut(front,q)
prism('Frente | fondo del hueco superior',q,-1.572,-1.54,deep,.007)
# Siluetas oscuras observadas: una ranura larga a la izquierda y pequeños vanos separados.
slots=[(-2.66,.68,.20,.23),(-1.59,.70,1.06,.165),(2.53,1.04,.34,.19),(2.98,1.07,.20,.16)]
for n,(xx,z,w,h) in enumerate(slots):
 q=rectangle(xx,z,w,h)
 cut(front,q)
 prism(f'Frente | vidrio retranqueado {n+1}',q,-1.572,-1.533,pane,.007)
 box(f'Frente | vierteaguas {n+1}',xx,-1.626,z-.024,w+.10,.12,.038,rim,.012)
assert fingerprint(roof)==original
s.cycles.samples=16;main=bpy.data.objects['Apertura | laboratorio aislado'];s.camera=main;s.render.filepath='//Laboratorio_V05_Apertura.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V05.blend'),compress=True)
for path,c in [('Apertura',main),('Detalle',bpy.data.objects['Detalle exterior'])]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V05_{path}.png');bpy.ops.render.render(write_still=True)
