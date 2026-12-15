import bpy,sys,json
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
col=bpy.data.collections.new('01g | Umbral y pavimento alineados');asset.children.link(col)
ms=bpy.data.materials
def limits(o):
 v=[o.matrix_world@x.co for x in o.data.vertices]
 return [(min(x[i] for x in v),max(x[i] for x in v)) for i in range(3)]
def center(o,axis=0):
 a,b=limits(o)[axis];return (a+b)*.5
arch=bpy.data.objects['Acceso | marco arqueado']
awning=bpy.data.objects['Acceso | marquesina corta']
oldslab=bpy.data.objects['Acceso | umbral continuo']
oldtile=[o for o in asset.all_objects if o.name.startswith('Umbral | paño antideslizante')]
oldgutter=[o for o in asset.all_objects if o.name.startswith('Umbral | canal fino de drenaje')]
cx=center(arch)
stats={'eje_marco':cx,'eje_marquesina':center(awning),'eje_umbral_previo':center(oldslab),'eje_baldosas_previo':sum(center(o) for o in oldtile)/len(oldtile),'eje_drenaje_previo':sum(center(o) for o in oldgutter)/len(oldgutter)}
for o in [oldslab,*oldtile,*oldgutter]:bpy.data.objects.remove(o,do_unlink=True)
def box(n,x,y,z,w,d,h,m,b=.004):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h*.5))
 o=bpy.context.object;o.dimensions=(w,d,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.name=n;o.data.materials.append(m)
 if b:
  be=o.modifiers.new('Bisel fino','BEVEL');be.width=b;be.segments=3
  wn=o.modifiers.new('Normales de acabado','WEIGHTED_NORMAL');wn.keep_sharp=True
 return o
stone=ms['Hormigón mineral claro'];tile=ms['Baldosa exterior antideslizante'];rubber=ms['Goma oscura en apoyos'];alu=ms['Aluminio cepillado claro']
# El propio marco define el eje; las dos jambas apoyan sobre el pavimento.
slab=box('Umbral | losa centrada',cx,-1.95,.022,2.14,.91,.162,stone,.029)
bed=box('Umbral | lecho continuo bajo las baldosas',cx,-1.961,.174,2.01,.788,.023,stone,.010)
tiles=[]
for row,y in enumerate((-1.760,-2.085)):
 for i in (-1,0,1):
  tiles.append(box('Umbral | baldosa enrasada',cx+i*.625,y,.191,.612,.314,.016,tile,.006))
# Canal transversal empotrado, recto y centrado en el borde de la losa.
gutter=box('Umbral | canal de drenaje centrado',cx,-2.282,.18,1.88,.075,.025,rubber,.008)
for i in range(-14,15):
 box('Umbral | lama del drenaje',cx+i*.063,-2.282,.203,.014,.055,.006,alu,.002)
front=box('Umbral | canto exterior',cx,-2.345,.173,2.06,.042,.032,stone,.007)
for group in ([slab],[bed],tiles,[gutter],[front]):
 assert abs(sum(center(o) for o in group)/len(group)-cx)<1e-5
assert max(limits(o)[2][1] for o in tiles)-min(limits(o)[2][1] for o in tiles)<1e-6
stats.update({'eje_umbral_actual':center(slab),'eje_baldosas_actual':sum(center(o) for o in tiles)/len(tiles),'eje_drenaje_actual':center(gutter),'cota_acabada':limits(tiles[0])[2][1]})
(p/'Umbral_QA.json').write_text(json.dumps(stats,indent=2))
detail=bpy.data.objects['Detalle exterior'];access=bpy.data.objects['Detalle de acabados | acceso']
rig=detail.users_collection[0]
camdata=bpy.data.cameras.new('Umbral | control frontal');camdata.type='ORTHO';camdata.ortho_scale=3.12
cam=bpy.data.objects.new(camdata.name,camdata);rig.objects.link(cam);t=Vector((cx,-1.92,.58));cam.location=t+Vector((0,-7,4.0));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
s.camera=detail;s.cycles.samples=36
s.render.filepath='//Laboratorio_V19_Acceso.png'
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V19_Umbral.blend'),compress=True)
for path,c in [('Acceso',access),('Umbral',cam)]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V19_{path}.png');bpy.ops.render.render(write_still=True)
