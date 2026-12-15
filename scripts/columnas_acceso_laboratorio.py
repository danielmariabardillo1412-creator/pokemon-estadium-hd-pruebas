import bpy,sys,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
col=bpy.data.collections.new('01h | Columnas de la marquesina');asset.children.link(col)
ms=bpy.data.materials
paint=ms['Revestimiento claro lateral'];cap=ms['Perfil claro satinado'];metal=ms['Perfilería lacada verde pizarra']
slab=bpy.data.objects['Umbral | losa centrada']
roof=bpy.data.objects['Acceso | marquesina corta']
door=bpy.data.objects['Acceso | marco arqueado']
def bounds(o):
 points=[o.matrix_world@v.co for v in o.data.vertices]
 return [(min(x[i] for x in points),max(x[i] for x in points)) for i in range(3)]
sb,rb,db=map(bounds,(slab,roof,door));cx=sum(db[0])*.5
# Ejes simétricos, dentro de la marquesina y del umbral. Los postes están adelantados respecto al vidrio.
spread=.935;y=-2.055;base=sb[2][1];ceiling=rb[2][0]
def frame(n,x,y,z0,z1,w0,d0,w1,d1,m,b=.007):
 def points(w,d,z):
  return [(x+dx*w/2,y+dy*d/2,z) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 verts=points(w0,d0,z0)+points(w1,d1,z1)
 faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(m)
 be=o.modifiers.new('Canto biselado','BEVEL');be.width=b;be.segments=3
 wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
feet=[];tops=[]
for sign,label in [(-1,'izquierda'),(1,'derecha')]:
 x=cx+sign*spread
 feet.append(frame(f'Columna {label} | placa anclada',x,y,base-.009,base+.048,.215,.199,.204,.188,metal,.010))
 frame(f'Columna {label} | dado de apoyo',x,y,base+.036,base+.137,.173,.162,.151,.146,cap,.009)
 frame(f'Columna {label} | fuste con bisel',x,y,base+.125,ceiling-.048,.149,.143,.124,.130,paint,.011)
 tops.append(frame(f'Columna {label} | cabezal bajo marquesina',x,y,ceiling-.079,ceiling+.017,.142,.144,.193,.162,cap,.007))
# Comprobar apoyo y contacto reales mediante los límites de la malla.
for f,t in zip(feet,tops):
 a,b=bounds(f),bounds(t)
 assert sb[0][0]<a[0][0]<a[0][1]<sb[0][1] and sb[1][0]<a[1][0]<a[1][1]<sb[1][1]
 assert a[2][0]<base<a[2][1] and b[2][0]<ceiling<b[2][1]
 assert rb[0][0]<b[0][0]<b[0][1]<rb[0][1] and rb[1][0]<b[1][0]<b[1][1]<rb[1][1]
clear=2*spread-.215
assert clear>db[0][1]-db[0][0]
(p/'Columnas_QA.json').write_text(json.dumps({'centro_puerta':cx,'columnas_x':[cx-spread,cx+spread],'paso_libre_entre_bases':clear,'anchura_marco':db[0][1]-db[0][0],'cota_losa':base,'cota_bajo_marquesina':ceiling,'apoyo_y_contacto_verificados':True},indent=2))
detail=bpy.data.objects['Detalle exterior'];access=bpy.data.objects['Detalle de acabados | acceso'];front=bpy.data.objects['Umbral | control frontal']
s.camera=detail;s.cycles.samples=36
s.render.filepath='//Laboratorio_V20_Detalle.png'
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V20_Columnas.blend'),compress=True)
for path,c in [('Detalle',detail),('Acceso',access),('Frente',front)]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V20_{path}.png');bpy.ops.render.render(write_still=True)
