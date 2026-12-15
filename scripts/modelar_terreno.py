import bpy, math, sys, json, hashlib, bmesh
from mathutils import Vector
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
b.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);b.links.new(ramp.outputs['Color'],shader.inputs['Base Color'])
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
shore += [(23.7,1.8),(21.2,6.8),(16.7,9.3),(11.3,10.6),(5.8,11.0),(-1.7,10.6),(-6.7,11.5),(-11.0,12.0),(-15.9,10.3),(-19.1,7.0),(-21.7,3.8),(-22.8,-1.7)]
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
 z+=2.72*G(x,y,-12.1,7.0,4.35,3.1)
 z+=.55*G(x,y,-8.6,7.95,6.3,2.1)
 z+=.47*G(x,y,3.0,-7.2,5.3,2.0)
 z+=.32*G(x,y,5.8,6.2,5.2,2.0)
 e=math.hypot((x-11.42)/3.45,(y-4.01)/2.70)
 z=z+(2.18-z)*(1-S(.57,1.45,e))
 f=math.hypot((x-12.1)/5.08,(y+3.68)/3.37)
 z=z+(.086-z)*(1-S(.70,1.0,f))
 z+=(.40*G(x,y,12.6,-1.0,5.1,1.54)+.20*G(x,y,16.3,-4.05,1.8,3.8))*S(.69,1.4,f)
 for xx,yy,rx,ry in [(-.60,2.5,5.5,4.5),(-10.87,.74,2.7,1.66),(-7.65,-6.03,2.30,1.51)]:
  z=z+(.035-z)*(1-S(.89,1.27,math.hypot((x-xx)/rx,(y-yy)/ry)))
 # Mould only the ground near the protected deck. No node is moved.
 d2,level=min((((x-a.x-ab.x*t)**2+(y-a.y-ab.y*t)**2),a.z+ab.z*t) for a,ab in spans for t in (max(0,min(1,((x-a.x)*ab.x+(y-a.y)*ab.y)/max(1e-8,ab.x*ab.x+ab.y*ab.y))),))
 d=math.sqrt(d2)
 z-=(1-S(.90,1.55,d))*max(0,z-level+.033)
 if d<.78 and level<.16:z=z+(level-.047-z)*(1-S(.40,.81,d))
 return z
xy=list(edge);n=len(edge)
for ix in range(-58,61):
 for iy in range(-25,32):
  x=ix*.42+(iy%2)*.21;y=iy*.42
  if inside(x,y):xy.append((x,y))
xy,_,faces,orig,*_=delaunay_2d_cdt([Vector(v) for v in xy],[(i,(i+1)%n) for i in range(n)],[list(range(n))],1,1e-6)
lookup={p:i for i,ls in enumerate(orig) for p in ls if p<n}
assert len(lookup)==n
v=[(r.x,r.y,H(r.x,r.y)) for r in xy]
indices=[0 for f in faces]
loops=[[lookup[i] for i in range(n)]]
for dz,offset in [(.21,.045),(.47,.105),(.76,.19),(None,.25)]:
 loop=[]
 for i,(x,y) in enumerate(edge):
  dx=edge[(i+1)%n][0]-edge[i-1][0];dy=edge[(i+1)%n][1]-edge[i-1][1];L=math.hypot(dx,dy)
  zz=water-.16 if dz is None else max(water-.1,H(x,y)-dz+.065*math.sin(i*.65)+.03*math.sin(i*1.32))
  if dz is not None:
   # taper relief to the waterline even when the headland is raised
   zz=(1-dz/.84)*H(x,y)+(dz/.84)*(water-.1)+.035*math.sin(i*.53)
  loop.append(len(v));v.append((x+dy/L*offset,y-dx/L*offset,zz))
 loops.append(loop)
for k,(a,b) in enumerate(zip(loops,loops[1:])):
 for i in range(n):
  j=(i+1)%n;faces.append((a[j],a[i],b[i],b[j]));indices.append((6,3,4,5)[k])
faces.append(tuple(reversed(loops[-1])));indices.append(5)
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
for label,y,base,peaks,col in [
 ('Sierra lejana',16.6,88,[(0,65),(32,64),(64,56),(92,59),(126,60),(152,62),(167,58),(187,66),(221,73),(253,67),(288,64),(320,59)],(.30,.39,.39)),
 ('Lomas detrás de la isla',13.5,94,[(0,79),(32,77),(65,66),(89,73),(109,71),(143,78),(175,80),(193,76),(220,85),(246,75),(276,72),(307,73),(320,70)],(.245,.352,.245))]:
 p=[(-50,peaks[0][1])]+peaks+[(370,peaks[-1][1])]
 crest=[]
 for (a,b),(c,d) in zip(p,p[1:]):
  for j in range(10):
   t=j/10;v=(1-math.cos(t*math.pi))/2
   crest.append((a+(c-a)*t,b+(d-b)*v))
 rings=[]
 for k in range(3):
  for u,w in crest:
   dest=screen(u,w,y=y)
   z=max(water+.34,dest.z) if k==1 else water+.015
   rings.append((dest.x,y+(-2.2,0,3)[k],z))
 mm=len(crest); ff=[(k*mm+i,k*mm+i+1,(k+1)*mm+i+1,(k+1)*mm+i) for k in range(2) for i in range(mm-1)]
 mesh(label,rings,ff,[0]*len(ff),[mat(label,col)])
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.cycles.samples=10
s.render.filepath='//Terreno_Referencia.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Plaza_Terreno_001.blend'))
bpy.ops.render.render(write_still=True)
print('GROUND_AND_BRIDGE',open_edges,len(land.data.vertices),len(bridge),original)
assert original==fingerprint()
tree=BVHTree.FromPolygons([p.co.copy() for p in land.data.vertices],[tuple(p.vertices) for p in land.data.polygons])
checks={}
for name,x,y in [('laboratorio',-10.87,.74),('estadio',-.6,2.5),('palacio',-7.65,-6.03),('campo',12.1,-3.68),('pie_viaducto',2.18,-2.41),('terraza',11.41,4.0),('loma',-12.1,7.0)]:
 p,_,_,_=tree.ray_cast((x,y,10),(0,0,-1));assert p is not None,name;checks[name]=round(p.z,3)
for o in bridge:show(o,not o.name.startswith('Pila de puente'))
s.render.filepath=str(out/'Control_Encaje_Viaducto.png')
s.cycles.samples=7
bpy.ops.render.render(write_still=True)
(out/'QA_Terreno.json').write_text(json.dumps({'malla_cerrada':open_edges==0,'vertices':len(land.data.vertices),'cotas':checks,'huella_puente_igual':original==fingerprint(),'elementos_puente_resguardados':len(bridge),'el_dorso_de_costa_es_inferido':True},indent=2),encoding='utf8')
