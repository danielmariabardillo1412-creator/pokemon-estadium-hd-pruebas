import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(sys.argv[-1]);s=bpy.context.scene;c=bpy.data.collections['02 Estadio central']
assert s.camera.name.startswith('Cotejo apertura')
k=s.camera.data.ortho_scale/320
m=s.camera.matrix_world
def zy(px):
 inv=m.inverted()
 return ((120-px)*k-(inv@Vector((-.60,2.50,0))).y)/inv[1][2]
# Measured widths in the reference vs ray intersections at the matched view.
profile=[(.44,0),(1.08,-.34)]
for y,a,b in [(115,77.4,84.6),(112,83.,87.4),(108,87.,89.2),(104,89.,89.8),(100,89.,88.4),(96,87.,86.),(92,85.3,82.8),(88,82.,78.8),(84,78.,73.6)]:
 z=zy(y); print(y,z)
 if 1.08<z<6.545:profile.append((z,max(-.53,min(.32,(a-b)*k*.5*.94))))
profile.extend([(6.545,0),(6.64,0)])
profile.sort()
P=profile; slopes=[]
for i,(z,r) in enumerate(P):
 if i==0 or i==len(P)-1:slopes.append(0);continue
 a=(r-P[i-1][1])/(z-P[i-1][0]);b=(P[i+1][1]-r)/(P[i+1][0]-z)
 slopes.append(2*a*b/(a+b) if a*b>0 else 0)
def dr(z):
 for i,((a,q),(b,r)) in enumerate(zip(P,P[1:])):
  if a<=z<=b:
   h=b-a;t=(z-a)/h
   return (2*t**3-3*t*t+1)*q+(t**3-2*t*t+t)*h*slopes[i]+(-2*t**3+3*t*t)*r+(t**3-t*t)*h*slopes[i+1]
 return 0
for o in c.all_objects:
 if o.type!='MESH' or not o.name.startswith(('Fachada | panel modular','Fachada | hombro circular','Nombre | ')):continue
 M=o.matrix_world.copy();I=M.inverted()
 for v in o.data.vertices:
  q=M@v.co;dx=q.x+.6;dy=q.y-2.5;r=math.hypot(dx,dy)
  if r<.2:continue
  delta=dr(q.z)
  if o.name.startswith('Nombre | '):
   q.y+=delta*dy/r
  else:
   if q.y<.3 and abs(dx)<2.06 and q.z<1.53:continue
   q.x+=delta*dx/r;q.y+=delta*dy/r
  v.co=I@q
 o.data.update()
(p/'Ajuste_Perfil.json').write_text(json.dumps(profile,indent=2))
s.render.filepath='//Estadio_Apertura_Perfil.png'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Estadio_Circular_Perfil_Editable.blend'),compress=True)
s.cycles.samples=16;s.render.filepath=str(p/'Perfil8.png');bpy.ops.render.render(write_still=True)
