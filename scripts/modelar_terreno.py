import bpy, math, sys, json, hashlib, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[-1]); s=bpy.context.scene
cam=s.camera; m=cam.matrix_world; q=m.to_quaternion()
R=q@Vector((1,0,0)); U=q@Vector((0,1,0)); D=q@Vector((0,0,-1)); W=cam.data.ortho_scale
water=-.84
cs=s.collection.children
bridge=set(cs['12 Viaducto abierto'].objects)|{o for o in bpy.data.objects if o.name.startswith(('Puente ascendente','Pila de puente','Pasamanos de viaducto','Barrote de viaducto'))}
def fingerprint():
 return hashlib.sha256(repr([(o.name,tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices) if o.type=='MESH' else len(o.data.splines)) for o in sorted(bridge,key=lambda o:o.name)]).encode()).hexdigest()
original=fingerprint()
for o in bpy.data.objects:
 if o.type not in {'CAMERA','LIGHT'}:
  o.hide_render=True
  o.hide_set(True)
def show(o,visible=True):
 o.hide_render=not visible; o.hide_set(not visible)
show(bpy.data.objects['Bahia'])
bpy.data.objects['Bahia'].scale.y = .78
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.64,.82,1)
tc=bpy.data.collections.new('01 | Terreno de referencia');cs.link(tc)
def mat(n,c):
 a=bpy.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True
 b=next(n for n in a.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.91
 return a
mats=[mat('Pradera seca',(.235,.335,.12)),mat('Pradera templada',(.257,.368,.131)),mat('Loma de hierba baja',(.183,.278,.107)),mat('Tierra del talud',(.325,.234,.118)),mat('Estrato mineral',(.23,.222,.17)),mat('Roca de orilla mojada',(.135,.171,.136)),mat('Canto de caliza',(.41,.36,.25))]
b=mats[0].node_tree
nd=b.nodes
noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.55;noise.inputs['Detail'].default_value=2.3
b.links.new(nd.new('ShaderNodeNewGeometry').outputs['Position'],noise.inputs['Vector'])
ramp=nd.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.185,.27,.078,1)
ramp.color_ramp.elements[1].color=(.29,.40,.157,1)
shader=next(n for n in nd if n.type=='BSDF_PRINCIPLED')
b.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
geom=nd.new('ShaderNodeNewGeometry')
normz=nd.new('ShaderNodeSeparateXYZ');b.links.new(geom.outputs['Normal'],normz.inputs[0])
steep=nd.new('ShaderNodeMapRange');steep.clamp=True
for key,val in [('From Min',.58),('From Max',.80),('To Min',1.0),('To Max',.0)]:steep.inputs[key].default_value=val
b.links.new(normz.outputs['Z'],steep.inputs['Value'])
mix=nd.new('ShaderNodeMixRGB');b.links.new(steep.outputs[0],mix.inputs[0]);b.links.new(ramp.outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=(.24,.19,.12,1);b.links.new(mix.outputs[0],shader.inputs['Base Color'])
# Blend stone into turf by location and slope, never by hard triangle borders.
def mathn(op,a,second):
 n=nd.new('ShaderNodeMath');n.operation=op
 for i,v in enumerate((a,second)):
  if isinstance(v,(float,int)):n.inputs[i].default_value=v
  else:b.links.new(v,n.inputs[i])
 return n.outputs[0]
loc=nd.new('ShaderNodeNewGeometry');xyz=nd.new('ShaderNodeSeparateXYZ');b.links.new(loc.outputs['Position'],xyz.inputs[0])
X,Y,Z=(xyz.outputs[k] for k in ('X','Y','Z'))
def mul(a,b):return mathn('MULTIPLY',a,b)
def add(a,b):return mathn('ADD',a,b)
def ss(v,a,c,l=0,h=1):
 t=nd.new('ShaderNodeMapRange');t.clamp=True;t.interpolation_type='SMOOTHSTEP'
 for k,val in [('From Min',a),('From Max',c),('To Min',l),('To Max',h)]:t.inputs[k].default_value=val
 b.links.new(v,t.inputs['Value'])
 return t.outputs[0]
nx=mul(add(X,13.66),1/4.15);ny=mul(add(Y,7.30),1/2.95)
reg=ss(add(mul(nx,nx),mul(ny,ny)),.45,1.0,1,0)
rock_noise=nd.new('ShaderNodeTexNoise');rock_noise.inputs['Scale'].default_value=1.44;rock_noise.inputs['Detail'].default_value=3.0
b.links.new(loc.outputs['Position'],rock_noise.inputs['Vector']);rn=rock_noise.outputs['Fac']
slope=ss(add(normz.outputs['Z'],mul(rn,.18)),.53,.81,1,0)
zone=mul(mul(reg,slope),mul(ss(Z,1.05,1.74),ss(Z,3.35,3.80,1,0)))
wav=mathn('SINE',add(add(mul(Z,12.5),mul(X,2.1)),mul(rn,7.4)),0)
stonev=add(add(.47,mul(wav,.094)),mul(add(rn,-.44),.70))
rc=nd.new('ShaderNodeValToRGB')
rc.color_ramp.elements[0].color=(.199,.145,.082,1)
rc.color_ramp.elements[1].color=(.385,.285,.169,1)
b.links.new(stonev,rc.inputs[0])
m2=nd.new('ShaderNodeMixRGB');b.links.new(zone,m2.inputs[0]);b.links.new(mix.outputs[0],m2.inputs[1]);b.links.new(rc.outputs[0],m2.inputs[2])
b.links.new(m2.outputs[0],shader.inputs['Base Color'])
bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.031
b.links.new(mul(stonev,zone),bump.inputs['Height']);b.links.new(bump.outputs[0],shader.inputs['Normal'])
def mesh(n,v,f,mi,materials=mats):
 g=bpy.data.meshes.new(n);g.from_pydata(v,[],f);g.materials.clear()
 for a in materials:g.materials.append(a)
 for p,i in zip(g.polygons,mi):p.material_index=i;p.use_smooth=True
 bm=bmesh.new();bm.from_mesh(g);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(g);bm.free();g.update()
 o=bpy.data.objects.new(n,g);tc.objects.link(o);return o
def screen(u,v,z=None,y=None):
 a=m.translation+R*((u/320-.5)*W)+U*((.5-v/240)*W*.75)
 return a+D*((z-a.z)/D.z if z is not None else (y-a.y)/D.y)
# Visible coast read at water level, left to right. The back is hidden by the hill and buildings in the source.
front=[(-9,190),(9,185),(25,179),(40,175),(49,177),(54,184),(66,192),(81,194),(96,190),(104,188),(114,193),(129,199),(151,201),(172,200),(189,197),(208,190),(220,181),(226,174),(231,178),(245,184),(263,184),(282,180),(299,171),(312,161),(329,155)]
shore=[tuple(screen(u,v,z=water).xy) for u,v in front]
# Transition into inland flanks and an inferred rear contour.
rear=[(23.55,1.65),(32.3,5.4),(39.0,12.2),(42.4,18.3),(47.4,25.8),(53.0,37.0),(57.0,51.0),(51.0,62.0),(24.0,66.0),(.0,67.0),(-26.0,65.0),(-47.0,58.0),(-51.0,45.0),(-47.5,32.0),(-41.0,22.0),(-34.0,13.3),(-29.0,6.6),(-25.5,1.1),(-23.1,-2.5)]
# Reserve pad locations against the visible massing, not the previous island perimeter.
left=screen(12,104,z=.76); right=screen(302,77,z=1.09)
pads={'edificio_detras_del_laboratorio':(left.x,left.y,2.85,1.80,.76),'edificio_detras_de_Game_Boy':(right.x,right.y,3.55,2.25,1.09)}
shore += rear
def length(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def smooth(q):
 res=[]
 for i,p in enumerate(q):
  q0=q[i-1];q1=q[(i+1)%len(q)];q2=q[(i+2)%len(q)]
  for j in range(max(2,math.ceil(length(p,q1)/.34))):
   t=j/max(2,math.ceil(length(p,q1)/.34))
   res.append(tuple(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t) for a,b,c,d in zip(q0,p,q1,q2)))
 return res
edge=smooth(shore)
def inside(x,y):
 return sum((ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax for (ax,ay),(bx,by) in zip(edge,edge[1:]+edge[:1]))%2
def G(x,y,a,b,w,h):
 return math.exp(-((x-a)/w)**2-((y-b)/h)**2)
def S(a,b,x):
 q=max(0,min(1,(x-a)/(b-a)));return q*q*(3-2*q)
deck=bpy.data.objects['Puente ascendente a la Game Boy']
points=[deck.matrix_world@v.co for v in deck.data.vertices]
center=[(a+b)*.5 for a,b in zip(points[::2],points[1::2])]
spans=[(a,b-a) for a,b in zip(center,center[1:])]
def H(x,y):
 z=.035+.071*math.sin(x*.29)*math.sin(y*.57)
 # The castle has a proper shoulder in the hillside, not a separate rock pile.
 z+=3.72*G(x,y,-13.45,7.72,4.25,3.45)
 z+=.58*G(x,y,-15.10,6.00,2.1,2.1)
 z-=.44*G(x,y,-11.45,5.08,1.35,1.46)
 z+=.58*G(x,y,-14.5,9.25,4.35,2.72)
 z+=.50*G(x,y,-5.85,9.30,5.20,2.20)
 z+=.23*G(x,y,-11.15,7.78,4.5,2.59)*math.sin(.97*(x+12.0)+.42*y)
 z+=.13*G(x,y,-14,9.3,4.0,3.4)*math.sin(2.40*y+.44*x)
 K=math.hypot((x+13.35+.24*(y-7.67))/1.76,(y-7.77)/1.42)
 z=z+(3.84-.035*(y-7.77)-z)*(1-S(.60,1.44,K))
 z+=.57*G(x,y,3.0,-7.2,5.3,2.)
  # Game Boy: a gently elongated bench cut into the slope, not a circular cone.
 e=(((x-(11.96+.26*(y-4.24)))/3.82)**4+((y-4.49)/2.82)**4)**.25
 z=z+(2.173-z)*(1-S(.63,1.33,e))
 z+=.84*G(x,y,13.4,7.28,5.25,1.82)*(1-(1-S(.59,1.23,e)))
 z+=.45*G(x,y,14.45,8.78,5.15,3.5)
 # Contiguous foothills and two mountain runs, integrated in the land mesh.
 z+=S(9.1,23.5,y)*(.42+.70*G(x,y,2,20,23,10))
 z+=3.55*G(x,y,-16.3,21.4,7.0,4.65)+2.25*G(x,y,-6.8,24.3,9.1,6.8)
 z+=4.68*G(x,y,2.8,24.8,8.6,6.3)+3.19*G(x,y,15.2,23.7,7.7,6.1)
 z+=5.92*G(x,y,-13.8,34.4,11.4,6.65)+7.31*G(x,y,9.5,35.6,13.4,8.1)
 z+=4.0*G(x,y,28,40.5,12.5,8.2)+3.2*G(x,y,-32.1,36.0,13.6,6.9)
 z+=S(12,20,y)*(.55*math.sin(x*.31+y*.63)+.25*math.sin(x*.96-y*.42))*G(x,y,0,26,38,19)
 for xa,ya,rx,ry,h in pads.values():
  p=math.hypot((x-xa)/rx,(y-ya)/ry)
  z=z+(h-z)*(1-S(.83,1.45,p))
 # Field: uneven natural basin open to the south-west, with a higher earthen back.
 dx=(x-12.40)/4.99;dy=(y+3.99)/3.21
 a=math.atan2(dy,dx)
 radial=1+.052*math.sin(3*a+.62)+.042*math.sin(5*a-.33)
 f=math.hypot(dx,dy)/radial
 floor=.067+.023*dx-.015*dy
 rim=(.21+.53*S(-.35,.76,math.sin(a))+.28*S(-.40,.81,math.cos(a)))
 rim*=.32+.68*S(-.96,-.24,math.cos(a))
 blend=(1-S(.72,1.32,f))
 z+=(floor-z)*blend
 bank=S(.74,1.02,f)*(1-S(1.05,1.47,f))
 z+=rim*bank*(1.0+.12*math.sin(4*a+.57))
 for xx,yy,rx,ry in [(-.60,2.5,5.5,4.5),(-10.87,.74,2.7,1.66),(-7.65,-6.03,2.30,1.51)]:
  z=z+(.035-z)*(1-S(.89,1.27,math.hypot((x-xx)/rx,(y-yy)/ry)))
 # Mould only the ground near the protected deck. No node is moved.
 d2,level=min((((x-a.x-ab.x*t)**2+(y-a.y-ab.y*t)**2),a.z+ab.z*t) for a,ab in spans for t in (max(0,min(1,((x-a.x)*ab.x+(y-a.y)*ab.y)/max(1e-8,ab.x*ab.x+ab.y*ab.y))),))
 d=math.sqrt(d2)
 z-=(1-S(.90,1.55,d))*max(0,z-level+.033)
 if d<.78 and level<.16:z=z+(level-.047-z)*(1-S(.40,.81,d))
 # Exclusive castle mountain pass: original elsewhere, softened limits.
 a=math.hypot((x+13.66)/4.86,(y-7.40)/3.76)
 w=1-S(.63,1.0,a)
 w*=S(.90,1.40,math.hypot((x-left.x)/2.85,(y-left.y)/1.80))
 if w and '--base-montana' not in sys.argv:
  # Narrow flatter crown, a hard band on the sunny foreface, a long shoulder to the east.
  xx=x+13.60; yy=y-7.87
  cap=math.hypot((xx+.29*yy)/1.50,(yy-.14*xx)/1.13)
  m=1-S(.72,2.77,math.hypot((xx+.25*yy)/1.51,(yy-.17*xx)/1.37))
  ramp=G(x,y,-11.89,6.42,2.77,1.46)
  wall=G(x,y,-14.08,6.51,2.61,.62)
  ribs=(.17*math.sin(5.17*xx+.55*yy)+.11*math.sin(8.67*xx-1.6*yy)) * G(x,y,-13.75,6.48,2.76,.97)
  strata=.112*math.sin(11.9*yy+.82*xx)*wall
  h=.34+3.46*m+.50*ramp+.24*wall+.43*ribs+.24*strata
  shelf=1-S(.79,1.12,cap)
  h+=(3.85+.049*xx-.026*yy-h)*shelf
  # The eastern shoulder reserves room for the original winding access; no path mesh.
  bend=abs(yy-(-.91+.26*xx+.07*xx*xx))
  k=(1-S(.16,.53,bend))*S(.95,1.55,xx)*(1-S(3.43,4.35,xx))
  h=h*(1-k)+(3.55-.47*xx)*k
  z=z*(1-w)+h*w
 return z
xy=list(edge);n=len(edge)
for ix in range(-130,143):
 for iy in range(-30,163):
  x=ix*.42+(iy%2)*.21;y=iy*.42
  if y>17 and (ix%2 or iy%2):continue
  if inside(x,y):xy.append((x,y))
for ix in range(56):
 for iy in range(47):
  x=-18.73+ix*.184;y=3.12+iy*.179
  if math.hypot((x+13.66)/4.76,(y-7.4)/3.67)<1.02 and inside(x,y):xy.append((x,y))
xy,_,faces,orig,*_=delaunay_2d_cdt([Vector(v) for v in xy],[(i,(i+1)%n) for i in range(n)],[list(range(n))],1,1e-6)
lookup={p:i for i,ls in enumerate(orig) for p in ls if p<n}
assert len(lookup)==n
v=[(r.x,r.y,H(r.x,r.y)) for r in xy]
indices=[]
for f in faces:
 center_f=sum((Vector(v[i]) for i in f),Vector((0,0,0)))/len(f)
 x,y,z=center_f
 norm=(Vector(v[f[1]])-Vector(v[f[0]])).cross(Vector(v[f[2]])-Vector(v[f[0]])).normalized()
 exposure=.69+.09*math.sin(x*3.2+y*2.7)+.035*math.cos(x*6.4)
 at_scarp=math.hypot((x+13.66)/3.89,(y-7.39)/2.75)<.92 and -18<x<-10.43 and 1.08<z<3.68
 indices.append(0)
loops=[[lookup[i] for i in range(n)]]
for dz,offset in [(.21,.045),(.47,.105),(.76,.19),(None,.25)]:
 loop=[]
 for i,(x,y) in enumerate(edge):
  dx=edge[(i+1)%n][0]-edge[i-1][0];dy=edge[(i+1)%n][1]-edge[i-1][1];L=math.hypot(dx,dy)
  zz=water-.16 if dz is None else max(water-.1,H(x,y)-dz+.065*math.sin(i*.65)+.03*math.sin(i*1.32))
  if dz is not None:
   # taper relief to the waterline even when the headland is raised
   zz=(1-dz/.84)*H(x,y)+(dz/.84)*(water-.1)+.035*math.sin(i*.53)
  # The rear shoreline is inferred: broad rock shelves under the hill,
  # a softer setback behind the console. Front pixel anchors are unchanged.
  back=S(6.4,9.5,y)
  taper=offset*(1+back*(.42+.18*math.sin(x*.70)))
  if dz is not None:zz+=.046*back*math.sin(x*1.77+y*.88)
  loop.append(len(v));v.append((x+dy/L*taper,y-dx/L*taper,zz))
 loops.append(loop)
for k,(a,b) in enumerate(zip(loops,loops[1:])):
 for i in range(n):
  j=(i+1)%n;faces.append((a[j],a[i],b[i],b[j]));indices.append((6,3,4,5)[k])
faces.append(tuple(reversed(loops[-1])));indices.append(5)
# Campo de entrenamiento: intervención aislada, conserva todos los demás relieves.
field_before=[tuple(p) for p in v]
boundary=set(lookup.values())
field_moved=[]
for ij,(x,y,z) in enumerate(v[:len(xy)]):
 if ij in boundary or x<8.0 or y<-8.8 or y>1.55:continue
 u=(x-14.08)/5.04; w=(y+2.62)/4.04
 a=math.atan2(w,u);rr=math.hypot(u,w)/(1+.05*math.sin(3*a+.55)+.05*math.cos(5*a-.25))
 if rr>1.48:continue
 guard=S(.81,1.48,math.hypot((x-11.44)/3.45,(y-4.0)/3.50))
 guard*=S(.60,1.33,math.hypot((x-11.8)/6.0,(y+8.66)/1.07))
 guard*=S(.55,1.65,math.hypot(x-12.40,y+.70))
 # The side closest to the access stays lower than the irregular rear/outer bank.
 rim=S(.71,1.13,rr)*(1-S(1.15,1.47,rr))
 asym=.12+.80*S(-.3,.9,math.sin(a))+.31*S(-.35,.76,math.cos(a))
 floor=.102+.023*u-.022*w+.019*math.sin(u*2.7+w*.45)
 level=z+(floor-z)*(1-S(.69,1.24,rr))*guard
 level+=.44*rim*asym*guard*(.95+.13*math.cos(a*4.1))
 level-=.09*G(x,y,9.12,-3.40,1.52,1.13)*guard
 if abs(level-z)>.002:
  v[ij]=(x,y,level);field_moved.append(ij)
assert field_moved and all(v[i]==field_before[i] for i in boundary)
field_moved_set=set(field_moved)
assert all(v[i]==field_before[i] for i in range(len(v)) if i not in field_moved_set)
land=mesh('Isla | terreno y costa continuos',v,faces,indices)
bm=bmesh.new();bm.from_mesh(land.data);open_edges=sum(not e.is_manifold for e in bm.edges);bm.free();assert open_edges==0
# Foreground island and soft background contours are separate landforms.
def low_islet(u,v,rx,ry):
 c=screen(u,v,z=water)
 vv=[]; ff=[]
 for h,r in [(-.12,1),(.025,.96),(.105,.61)]:
  vv.extend([(c.x+rx*r*math.cos(j*math.tau/26),c.y+ry*r*math.sin(j*math.tau/26),water+h) for j in range(26)])
 for k in range(2):
  ff.extend((26*k+j,26*k+(j+1)%26,26*(k+1)+(j+1)%26,26*(k+1)+j) for j in range(26))
 ff.extend((tuple(range(25,-1,-1)),tuple(range(52,78))))
 mesh('Islote bajo en la bahía',vv,ff,[5]*26+[6]*26+[5,0])
low_islet(244,208,1.07,.62)
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.cycles.samples=10
def createcam(n,loc,at):
 data=bpy.data.cameras.new(n)
 ob=bpy.data.objects.new(n,data);tc.objects.link(ob)
 ob.location=loc
 ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
 return ob
persp=createcam('Perspectiva de la costa y la sierra',(-1.6,-40.0,12.5),(.1,6.6,1.8))
persp.data.type='PERSP';persp.data.lens=32.6;persp.data.clip_end=245.
for n,(x,y,rx,ry,z) in pads.items():
 em=bpy.data.objects.new(n.replace('_',' ').capitalize(),None)
 tc.objects.link(em);em.location=(x,y,z+.065);em.empty_display_type='CUBE';em.empty_display_size=1;em.scale=(rx,ry,.05);em.color=(1,.66,.17,1);em.hide_set(True)
s.camera=persp
s.render.filepath='//Perspectiva_Tierra_Firme.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Plaza_Terreno_005.blend'))
bpy.ops.render.render(write_still=True)
s.camera=cam
s.render.filepath=str(out/'Terreno_Referencia.png')
bpy.ops.render.render(write_still=True)
# report portable independent measurements
print('GROUND_AND_BRIDGE',open_edges,len(land.data.vertices),len(bridge),original)
assert original==fingerprint()
tree=BVHTree.FromPolygons([p.co.copy() for p in land.data.vertices],[tuple(p.vertices) for p in land.data.polygons])
checks={}
for name,x,y in [('laboratorio',-10.87,.74),('estadio',-.6,2.5),('palacio',-7.65,-6.03),('campo',12.1,-3.68),('pie_viaducto',2.18,-2.41),('terraza',11.41,4.0),('loma',-12.1,7.0)]:
 p,_,_,_=tree.ray_cast((x,y,10),(0,0,-1));assert p is not None,name;checks[name]=round(p.z,3)
def terreno(a,b):
 p,_,_,_=tree.ray_cast((a,b,12),(0,0,-1))
 return p.z if p is not None else None
# Sample all stations of the preserved deck at the center and both edges.
clear=[]
for i in range(len(center)):
 for frac in (.0,.5,1.0):
  p=points[2*i].lerp(points[2*i+1],frac)
  z=terreno(p.x,p.y)
  assert z is not None,('puente sin terreno',i,frac)
  clear.append(p.z-z)
assert min(clear)>.003, min(clear)
# Independent numerical check that the front anchors stay in the camera plate.
front_delta=[]
for (u,w),(x,y) in zip(front,shore):
 p=world_to_camera_view(s,cam,Vector((x,y,water)))
 front_delta.append(math.hypot(u-p.x*320,w-(1-p.y)*240))
assert max(front_delta)<.03
def support(name,x,y,rx,ry,h):
 zs=[terreno(x+u*rx,y+v*ry) for u in (-.68,0,.68) for v in (-.48,0,.48)]
 assert all(z is not None for z in zs),(name,zs)
 return {'x':round(x,2),'y':round(y,2),'cota':round(sum(zs)/len(zs),3),'desnivel':round(max(zs)-min(zs),3),'reserva_completa':True}
parcelas={name:support(name,*pad) for name,pad in pads.items()}
for name,q in parcelas.items():assert q['desnivel']<.16,(name,q)
connect=[terreno(x,y) for x in (-17,-10,-3,4,11,18) for y in range(7,43)]
assert all(z is not None and z>water+.18 for z in connect),[(i,z) for i,z in enumerate(connect) if z is None or z<=water+.18]
relieve={}
for n,X,Y in [('alto_castillo',-13.35,7.77),('pie_del_castillo',-13.35,3.65),('terraza_Game_Boy',11.70,4.46),('pie_terraza',11.70,1.23),('fondo_del_campo',12.40,-3.99),('talud_detras_del_campo',12.40,-.7),('acceso_bajo_del_campo',7.9,-4.05)]:
 relieve[n]=round(terreno(X,Y),3)
assert relieve['alto_castillo']-relieve['pie_del_castillo']>1.3,relieve
assert relieve['talud_detras_del_campo']-relieve['fondo_del_campo']>.38,relieve
assert relieve['terraza_Game_Boy']-relieve['pie_terraza']>.6,relieve
for o in bridge:show(o,not o.name.startswith('Pila de puente'))
s.render.filepath=str(out/'Control_Encaje_Viaducto.png')
s.cycles.samples=7
bpy.ops.render.render(write_still=True)
for o in bridge:show(o,False)
for o in tc.objects:
 if o.name in ('Sierra lejana','Lomas detrás de la isla'):show(o,False)
ob=bpy.data.objects['Bahia'];ob.scale.y=3.0
dat=bpy.data.cameras.new('Inspección de la costa trasera')
cam2=bpy.data.objects.new(dat.name,dat);tc.objects.link(cam2)
cam2.location=(32.0,2.,43.)
cam2.rotation_euler=(Vector((.4,13.5,.75))-cam2.location).to_track_quat('-Z','Y').to_euler()
dat.type='ORTHO';dat.ortho_scale=73.0
s.camera=cam2;s.render.filepath=str(out/'Costa_Trasera.png')
bpy.ops.render.render(write_still=True)
cam2.location=(0,13.,95.)
cam2.rotation_euler=(Vector((0,13.,0))-cam2.location).to_track_quat('-Z','Y').to_euler()
dat.ortho_scale=83;s.render.filepath=str(out/'Planta_Terreno.png')
bpy.ops.render.render(write_still=True)
# Low-angle inspection views make the unbuilt landforms readable.
for name,loc,at,scale in [
 ('Montana_Frente',(-16.5,-2.14,6.72),(-13.32,7.15,1.90),11.75),
 ('Montana_Lateral',(-24.4,7.20,7.0),(-13.32,7.15,1.86),10.75),
 ('Campo_En_Nube',(21,-14,12.0),(13.6,-2.45,.75),17.0)]:
 detail=createcam(name,loc,at)
 detail.data.type='ORTHO';detail.data.ortho_scale=scale
 s.camera=detail;s.render.filepath=str(out/(name+'.png'))
 s.render.resolution_x=900;s.render.resolution_y=650
 bpy.ops.render.render(write_still=True)
(out/'Campo_prueba.json').write_text(json.dumps({'solo_terreno':True,'cambio_acotado_al_campo':True,'vertices_cambiados':len(field_moved),'costa_sin_cambios':True,'puente_sin_cambios':original==fingerprint(),'cota_centro':round(terreno(14.08,-2.62),3),'cota_talud_este':round(terreno(18.35,-3.0),3),'integrado_en_V007_local':False},indent=2),encoding='utf8')
(out/'QA_Terreno.json').write_text(json.dumps({'malla_cerrada':open_edges==0,'vertices':len(land.data.vertices),'cotas':checks,'huella_puente_igual':original==fingerprint(),'elementos_puente_resguardados':len(bridge),'retaguardia_es_tierra_firme':True,'cotas_de_las_formas':relieve,'limites_escultura_castillo':[-18.52,-8.80,3.64,11.16],'sondeos_continuidad_tierra_firme':len(connect),'parcelas_reservadas':parcelas,'puntos_visibles_trazados':sum(0<=u<320 for u,_ in front),'controles_frente_fuera_de_cuadro':sum(not 0<=u<320 for u,_ in front),'puntos_inferidos_trasera':len(rear),'error_max_proyeccion_px':round(max(front_delta),6),'muestras_despiece_tablero':len(clear),'gálibo_mínimo_tablero_suelo':round(min(clear),4)},indent=2),encoding='utf8')
