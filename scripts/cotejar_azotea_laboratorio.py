import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(sys.argv[-1]).resolve();s=bpy.context.scene
asset=next(c for c in s.collection.children if 'Laboratorio exterior' in c.name)
cam=bpy.data.objects['Apertura | laboratorio aislado']; detail=bpy.data.objects['Detalle exterior']
ball=bpy.data.objects['Esfera blanca superior']
button=[bpy.data.objects[n] for n in ('Esfera | aro de la pieza aguamarina','Esfera | pieza frontal aguamarina','Esfera | disco claro')]
left=[bpy.data.objects[n] for n in ('Azotea | placa alargada izquierda','Azotea | ranura izquierda')]
right=[bpy.data.objects[n] for n in ('Azotea | caja lateral clara','Azotea | ranura lateral')]
def obs(v):
 q=world_to_camera_view(s,cam,v);return (320*q.x,240*(1-q.y))
def xy_at(pos,z):
 p0=obs(Vector((0,0,z)));px=obs(Vector((1,0,z)));py=obs(Vector((0,1,z)))
 a,b=px[0]-p0[0],py[0]-p0[0];c,d=px[1]-p0[1],py[1]-p0[1];r,t=pos[0]-p0[0],pos[1]-p0[1]
 return Vector(((d*r-b*t)/(a*d-b*c),(a*t-c*r)/(a*d-b*c),z))
ref={'Aplique':(62.1,101.2),'Ranura izquierda':(36.8,111.1),'Ranura derecha':(68.0,102.4)}
before={k:obs(o.location) for k,o in zip(ref,(button[-1],left[-1],right[-1]))}
# Alinear el aplique en la esfera sin desplazar su centro ni su contorno.
bpy.context.view_layer.update()
q=cam.matrix_world.to_quaternion(); rightvec=q@Vector((1,0,0));up=q@Vector((0,1,0));forward=q@Vector((0,0,1))
cx,cy=obs(ball.location); pxscale=cam.data.ortho_scale/320
x=(ref['Aplique'][0]-cx)*pxscale;y=(cy-ref['Aplique'][1])*pxscale
r=1.30
axis=(rightvec*x+up*y+forward*math.sqrt(r*r-x*x-y*y)).normalized()
for o,radius in zip(button,(1.177,1.255,1.301)):
 o.location=ball.location+axis*radius
 o.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
# El ribete se encuentra con la parte inferior del aplique, como en la captura.
seam=bpy.data.objects['Esfera | junta visible']
dz=max(-.40,min(-.085,axis.z*1.193-.155))
rate=(math.sqrt(1.22**2-dz*dz)-.007)/(math.sqrt(1.22**2-.40**2)-.007)
for vv in seam.data.vertices:
 vv.co.x*=rate;vv.co.y*=rate
seam.location.z=ball.location.z+dz
for face in ball.data.polygons: face.material_index=int(face.center.z<dz)
for group,n in [(left,'Ranura izquierda'),(right,'Ranura derecha')]:
 o=group[-1];delta=xy_at(ref[n],o.location.z)-o.location
 # No forzar a una caja a quedar fuera de su bancada: repartir parte en su altura.
 if n=='Ranura derecha' and abs(delta.y)>.21:
  delta.y=max(-.21,min(.21,delta.y))
  h=obs(o.location+delta)[1]-ref[n][1]
  proj=obs(o.location+Vector((0,0,1)))[1]-obs(o.location)[1]
  delta.z=max(-.10,min(.10,-h/proj))
 for o2 in group:o2.location+=delta
# Mantener la caja de la ranura apoyada sobre la bancada, aunque se corrija su altura.
if right[0].location.z-.23*.5>2.746:
 lift=right[0].location.z-.23*.5-2.746
 right[0].location.z-=lift*.5;right[0].scale.z=(.23+lift)/.23
after={k:obs(o.location) for k,o in zip(ref,(button[-1],left[-1],right[-1]))}
data={'puntos_en_captura_estimados':ref,'antes':before,'ahora':after,'errores_antes':{k:math.dist(before[k],r1) for k,r1 in ref.items()},'errores_ahora':{k:math.dist(after[k],r1) for k,r1 in ref.items()}}
(p/'Azotea_QA.json').write_text(json.dumps(data,indent=2))
s.camera=cam;s.cycles.samples=24;s.render.filepath='//Laboratorio_V10_Apertura.png'
bpy.ops.object.select_all(action='DESELECT')
for o in asset.objects:
 if o.type=='MESH':o.select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects['Cuerpo | costados curvos continuos']
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Laboratorio_Exterior_V10.blend'),compress=True)
for path,c in [('Apertura',cam),('Detalle',detail)]:
 s.camera=c;s.render.filepath=str(p/f'Laboratorio_V10_{path}.png');bpy.ops.render.render(write_still=True)
