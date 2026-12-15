import bpy, math, sys, json, random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
cli_args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
root=Path(cli_args[0]) if cli_args else Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
F=math
rng=random.Random(920)
C={}
def collection(name):
 if name not in C:
  C[name]=bpy.data.collections.new(name);sc.collection.children.link(C[name])
 return C[name]
group='01 Isla y agua'
def move(o,n,m=None):
 o.name=n
 col=collection(group)
 if o not in col.objects.values():col.objects.link(o)
 for x in list(o.users_collection):
  if x!=col:x.objects.unlink(o)
 if m:o.data.materials.append(m)
 return o
def mat(n,v,r=.64,metal=0,emit=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*v,1);m.use_nodes=True
 p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*v,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 p.inputs['Emission Color'].default_value=(*v,1);p.inputs['Emission Strength'].default_value=emit
 return m
grass=mat('Hierba profunda',(.22,.37,.075));cliff=mat('Estrato de arcilla',(.24,.159,.088));sand=mat('Piedra de costa',(.44,.347,.206));path=mat('Baldosa de caliza',(.65,.59,.46));edges=mat('Bordillo de piedra',(.77,.71,.55));green=mat('Cesped de campo',(.23,.48,.082))
shade=[mat('Follaje '+str(i),c) for i,c in enumerate(((.14,.32,.053),(.21,.41,.072),(.31,.52,.094),(.32,.43,.075)))]
wood=mat('Madera',(.18,.086,.036));white=mat('Piedra blanca',(.77,.77,.641));trim=mat('Zocalo calizo',(.55,.55,.44));gold=mat('Techo amarillo',(.97,.63,.036),.35,.49)
glz=mat('Cristal azul humo',(.035,.22,.33),.23,.41);light=mat('Cristal verde suave',(.33,.51,.22),.29,.19,.16)
turq=mat('Ceramica de laboratorio',(.238,.54,.56),.45,.14);brick=mat('Baldosa oxido roja',(.53,.13,.048),.54)
purple=mat('Cubierta ciruela',(.36,.17,.48),.43);lilac=mat('Muro lavanda',(.68,.42,.71));teal=mat('Pabellon turquesa',(.045,.61,.41),.45);navy=mat('Azul marino',(.073,.22,.43),.39)
black=mat('Marco grafito',(.047,.054,.054),.57);castle=mat('Piedra carbon del castillo',(.203,.204,.167))
ocean=mat('Agua de la bahia',(.045,.235,.43),.27,.20);nn=ocean.node_tree.nodes;ll=ocean.node_tree.links
noise=nn.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=12;noise.inputs['Detail'].default_value=3
co=nn.new('ShaderNodeTexCoord');ll.new(co.outputs['Object'],noise.inputs[0]);bu=nn.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.040;bu.inputs['Strength'].default_value=.18;ll.new(noise.outputs['Fac'],bu.inputs['Height']);ll.new(bu.outputs[0],next(n for n in nn if n.type=='BSDF_PRINCIPLED').inputs['Normal'])
foam=mat('Agua somera',(.079,.380,.48),.42);line=mat('Rayas de cal',(.89,.88,.62))
def mesh(n,vs,fs,m,bev=0,sm=False):
 d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update();o=bpy.data.objects.new(n,d);collection(group).objects.link(o);d.materials.append(m)
 if bev:
  mo=o.modifiers.new('Bisel ligero','BEVEL');mo.width=bev;mo.segments=2
 if sm:
  for p in d.polygons:p.use_smooth=True
 return o
def box(n,x,y,z,a,b,h,m,bev=.055):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2));o=bpy.context.object;o.dimensions=(a,b,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);move(o,n,m)
 if bev:
  mo=o.modifiers.new('Canto','BEVEL');mo.width=bev;mo.segments=2
 return o
def ell(n,x,y,rings,m,N=64,sm=False):
 Q=[(x+a*math.cos(k*math.tau/N),y+b*math.sin(k*math.tau/N),z) for z,a,b in rings for k in range(N)]
 fs=[tuple(range(N-1,-1,-1)),tuple(range(len(Q)-N,len(Q)))]+[(i+j,i+(j+1)%N,i+(j+1)%N+N,i+j+N) for i in range(0,len(Q)-N,N) for j in range(N)]
 return mesh(n,Q,fs,m,0,sm)
def ball(n,x,y,z,scale,m,sub=2):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=(x,y,z));o=bpy.context.object;o.scale=scale;move(o,n,m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def wire(n,p,r,m):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=1
 s=d.splines.new('POLY');s.points.add(len(p)-1)
 for z,v in zip(s.points,p):z.co=(*v,1)
 o=bpy.data.objects.new(n,d);collection(group).objects.link(o);d.materials.append(m);return o
def sign(n,text,x,y,z,size,m,flat=False):
 d=bpy.data.curves.new(n,'FONT');d.body=text;d.size=size;d.align_x='CENTER';d.extrude=.013;d.bevel_depth=.004
 o=bpy.data.objects.new(n,d);collection(group).objects.link(o);d.materials.append(m);o.location=(x,y,z);o.rotation_euler.x=0 if flat else math.pi/2
 return o
def ringpath(n,x,y,z,rx,ry,r,m,N=64):
 return wire(n,[(x+rx*math.cos(k*math.tau/N),y+ry*math.sin(k*math.tau/N),z) for k in range(N+1)],r,m)
def smooth(pts,steps=12):
 ps=[Vector(p) for p in pts];Q=[]
 for i in range(len(ps)-1):
  A=ps[max(0,i-1)];B=ps[i];C=ps[i+1];D=ps[min(len(ps)-1,i+2)]
  for j in range(steps):
   u=j/steps;Q.append(.5*((2*B)+(-A+C)*u+(2*A-5*B+4*C-D)*u*u+(-A+3*B-3*C+D)*u*u*u))
 return Q+[ps[-1]]
roads=[]
def walk(n,center,w,material=path,border=True,hill=None):
 p=smooth(center);V=[];E=[]
 for i,v in enumerate(p):
  u=p[min(i+1,len(p)-1)]-p[max(i-1,0)];u.z=0;u.normalize()
  T=Vector((-u.y,u.x,0))*w*.5
  for edge in (v-T,v+T):
   if hill:
    h,*_=hill.ray_cast(Vector((edge.x,edge.y,6)),Vector((0,0,-1)),7)
    edge.z=max(.104,h.z+.048) if h is not None else .104
   V.append(tuple(edge))
 for i in range(len(p)-1):E.append((2*i,2*i+1,2*i+3,2*i+2))
 o=mesh(n,V,E,material);s=o.modifiers.new('Cuerpo de camino','SOLIDIFY');s.thickness=.085
 if border:
  wire(n+' | bordes',[v for v in V[::2]],.036,edges)
  wire(n+' | bordes',[v for v in V[1::2]],.036,edges)
 roads.append(p)
 return p
# One continuous outline with the two southern headlands.
box('Bahia',0,-32,-.96,160,116,.12,ocean,0)
N=112
outline=[]
for i in range(N):
 a=i*math.tau/N
 R=1+.069*math.cos(3*a-.45)+.048*math.sin(5*a+.70)+.024*math.cos(8*a)+.26*math.exp(-((math.atan2(math.sin(a+.43),math.cos(a+.43)))/.39)**2)
 outline.append((17.0*R*math.cos(a),.25+10.5*R*math.sin(a)))
rings=[]
for zz,sx,offset in ((-.86,1.035,-.028),(-.49,1.009,.030),(-.12,1.,.017),(.03,.985,.007)):
 rings.append([(x*sx,y*sx,zz+offset*math.sin(i*1.19)) for i,(x,y) in enumerate(outline)])
V=[j for p in rings for j in p]
faces=[tuple(range(N-1,-1,-1)),tuple(range(3*N,4*N))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(3) for j in range(N)]
island=mesh('Isla con tres bandas de costa',V,faces,grass,.034);island.data.materials.append(cliff);island.data.materials.append(sand)
for p in island.data.polygons:
 if p.index!=1:p.material_index=1 if p.index<2+N else 2
ringpath('Contorno de agua somera',0,.25,-.816,1,1,.04,foam,N=16).hide_render=True
wire('Rompiente clara',[ (x*1.04,y*1.04,-.817) for x,y in outline+outline[:1]],.040,foam)
ell('Islote de la bahia',7,-11.25,[(-.86,1.38,.6),(-.74,1.28,.53),(-.65,.91,.44)],grass,22)
# Individual stadium asset. Retain the plaza datum and the footprint from the existing draft.
group='02 Estadio central'
sx,sy=-.60,2.50
stad_base=mat('Estadio | basamento de caliza mate',(.56,.546,.458),.81)
stad_wall=[mat('Estadio | panel mineral %02d'%j,(.932+.004*j,.907+.004*j,.814+.004*j),.43+.012*j) for j in range(4)]
stad_rib=mat('Estadio | nervios de hormigon blanco',(.925,.895,.807),.54)
stad_joint=mat('Estadio | juntas a sombra',(.128,.134,.103),.84)
stad_metal=mat('Estadio | aluminio anodizado',(.163,.19,.207),.31,.72)
stad_letter=mat('Estadio | letras en azul profundo',(.035,.18,.395),.30,.31)
stad_rim=mat('Estadio | canto esmaltado claro',(.86,.89,.86),.32,.16)
stad_glass=mat('Estadio | vidrio ahumado azul',(.043,.142,.206),.20,.36)
stad_amber=mat('Estadio | luminaria bajo marquesina',(.92,.74,.38),.36,.06,.36)
stad_roof=[mat('Estadio | esmalte amarillo de cubierta %02d'%j,(.985+.003*j,.72+.012*j,.007+.002*j),.33+.010*j,.16) for j in range(4)]
stad_seam=mat('Estadio | junta dorada de pie',(.71,.505,.026),.39,.27)
stad_inside=mat('Estadio | sombra del vestibulo',(.050,.065,.060),.88)
stad_concrete=mat('Estadio | piedra de las puertas',(.71,.67,.55),.66)
stad_paver=[mat('Estadio | losas banco %02d'%j,(.53+.022*j,.50+.019*j,.405+.015*j),.82) for j in range(3)]
for z0,m0 in enumerate([stad_base]+stad_wall):
 nt=m0.node_tree;n=nt.nodes;L=nt.links;bs=next(n0 for n0 in n if n0.type=='BSDF_PRINCIPLED')
 f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=31.+z0;f.inputs['Detail'].default_value=2.2
 coords=n.new('ShaderNodeTexCoord');L.new(coords.outputs['Object'],f.inputs['Vector'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.024
 L.new(f.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],bs.inputs['Normal'])
# Cut in the shell is a genuine entrance recess, not a row of blue bars stuck to a wall.
prof=((.33,6.54,4.62),(.87,6.87,4.79),(1.90,6.90,4.81),(2.90,6.76,4.70),(4.06,6.49,4.40),(5.16,5.70,3.91),(5.565,4.68,3.44))
front_axis=-math.pi/2
sectors=32
theta0=front_axis-math.tau/2
step=math.tau/sectors
front_set={14,15,16,17}
def pblend(a,b,t):return tuple(j+(k-j)*t for j,k in zip(a,b))
def point(row,th,dx=0):
 z,r,d=row;return sx+(r+dx)*math.cos(th),sy+(d+dx)*math.sin(th),z
def skin_piece(n,rows,a,b,m,depth=.073,nu=5):
 if n.startswith(('Fachada |','Acceso | mejilla')) and rows[0][0]<5.16:
  dense=[]
  for p,q in zip(rows,rows[1:]):
   steps=max(2,math.ceil((q[0]-p[0])/.075))
   dense.extend(pblend(p,q,k/steps) for k in range(steps))
  rows=dense+[rows[-1]]
 va=[point(r,a+(b-a)*j/nu,d) for d in (0,-depth) for r in rows for j in range(nu+1)]
 M=len(rows)*(nu+1);f=[]
 for side in range(2):
  r0=side*M
  for i in range(len(rows)-1):
   for j in range(nu):
    x=r0+i*(nu+1)+j;t=[x,x+1,x+1+nu+1,x+nu+1];f.append(tuple(reversed(t)) if side else t)
 for i in (0,len(rows)-1):
  for j in range(nu):
   x=i*(nu+1)+j;f.append((x,x+1,x+1+M,x+M))
 for i in range(len(rows)-1):
  for j in (0,nu):
   x=i*(nu+1)+j;y=x+nu+1;f.append((x,y,y+M,x+M))
 o=mesh(n,va,f,m,.007,True)
 # Smooth within the panel but not across its physical seams.
 for P in o.data.polygons:
  if P.index>=2*(len(rows)-1)*nu:P.use_smooth=False
 return o
def band_curve(n,rows,a,b,m,nu=72):
 return skin_piece(n,rows,a,b,m,.060,nu)
ell('Plataforma anclada del estadio',sx,sy,[(.025,8.35,5.52),(.076,8.35,5.52),(.146,8.20,5.42),(.187,8.12,5.36)],stad_base,96,True)
ell('Paseo inmediato de caliza del estadio',sx,sy,[(.175,8.09,5.36),(.255,8.09,5.36),(.269,8.04,5.31)],stad_joint,96,True)
# Fewer and subtler radial seams; through-going mineral collar near the crown.
shelln=0
for j in range(0,sectors,2):
 a=theta0+j*step;b=a+2*step
 for k,(lo,hi) in enumerate(((0,5),(5,6))):
  dintel=j in front_set and k==0
  if dintel:
   z_lintel=1.295
   first=pblend(prof[1],prof[2],(z_lintel-prof[1][0])/(prof[2][0]-prof[1][0]))
   rows=[first]+list(prof[2:6])
  else:
   rows=list(prof[lo:hi+1])
   rows[0]=pblend(prof[lo],prof[lo+1],.0015)
  rows[-1]=pblend(prof[hi],prof[hi-1],.0015)
  skin_piece('Fachada | panel modular %02d-%02d'%(j,k),rows,a+.0017,b-.0017,stad_wall[(j//2+2*k)%4],.113 if dintel else .073,14);shelln+=1
band_curve('Fachada | collar mineral continuo',[(4.995,5.86,4.015),(5.045,5.819,3.988),(5.093,5.772,3.960),(5.122,5.75,3.944)],0,math.tau,stad_rib,144)
# Two physical junctions: stone course under the shell and pale curb outside
# the charcoal deck. No change to the deck footprint, plaza or entrance.
piedra_pie=mat('Estadio | caliza del apoyo',(.66,.625,.535),.76)
piedra_borde=mat('Estadio | caliza clara de bordillo',(.68,.66,.57),.67)
for lo,hi in ((front_axis+.327,math.pi/2-.20),(math.pi/2+.20,front_axis+math.tau-.327)):
 skin_piece('Zócalo | apoyo asentado bajo la fachada',[(.239,6.51,4.59),(.268,6.55,4.628),(.330,6.553,4.638),(.367,6.545,4.635)],lo,hi,piedra_pie,.19,100)
# At the stadium's approach the curb pinches down into the existing deck.
for lo,hi in ((front_axis+.27,front_axis+math.tau-.27),):
 a=lo; b=hi
 rows=[(.177,8.107,5.375),(.232,8.112,5.38),(.276,8.092,5.36),(.301,8.054,5.329),(.302,7.976,5.253),(.274,7.942,5.218)]
 curb=skin_piece('Bordillo | canto claro del paseo',rows,a,b,piedra_borde,.055,192)
 m=len(rows)*193
 for i,v in enumerate(curb.data.vertices):
  j=(i%m)%193; u=min(1.,min(j,192-j)/5.)
  v.co.z=.177+(v.co.z-.177)*(u*u*(3.-2.*u))
 curb.data.update()
# The apron remains level, but its rear arc is fuller; keep the approach fixed.
# The extension is wholly behind the near edge, not a hill or raised side skirt.
def dar_fondo_al_anillo(v):
 nx=(v.x-sx)/8.35
 ny=(v.y-sy)/5.52
 t=max(0.,min(1.,(ny+.39)/.56))
 gain=t*t*t*(10.+t*(-15.+6.*t))
 v.y+=gain*(.35+1.23*abs(nx)**2.4+1.15*max(ny,0.))
for deck in C['02 Estadio central'].objects:
 if deck.name.startswith(('Plataforma anclada','Paseo inmediato','Bordillo | canto claro')):
  for v in deck.data.vertices:dar_fondo_al_anillo(v.co)
  deck.data.update()
# Crown and an uninterrupted band above the main access.
band_curve('Cornisa superior de caliza',[(5.39,5.17,3.81),(5.463,5.017,3.70),(5.53,4.82,3.54),(5.559,4.70,3.46)],0,math.tau,stad_rib,128)
# Structural ring between the white shoulder and the gold canopy; its dark face is
# visible as a real recessed band, with restrained vertical supports in the opening.
anillo_techo=mat('Estadio | metal oscuro bajo la cubierta',(.080,.088,.078),.68,.22)
montante_techo=mat('Estadio | montantes bajo la cubierta',(.27,.29,.26),.64,.25)
band_curve('Cámara en sombra bajo la cubierta',[(5.544,4.64,3.404),(5.590,4.582,3.354),(5.774,4.585,3.359),(5.820,4.615,3.390)],0,math.tau,anillo_techo,160)
for j in range(18):
 a=(j+.37)*math.tau/18
 band_curve('Cámara de cubierta | parteluz',[(5.550,4.637,3.413),(5.635,4.634,3.415),(5.798,4.642,3.421)],a-.026,a+.026,montante_techo,5)
# Gold dome assembled in actual metal gores. No applied photographic texture.
cpr=[]
for i in range(20):
 a=math.pi/2*(i/20)
 cpr.append((5.82+2.60*math.sin(a)**1.23,max(.13,4.62*math.cos(a)**.91),max(.095,3.43*math.cos(a)**.91)))
cpr.insert(0,(5.788,4.65,3.43))
cpr.append((8.422,.135,.099))
for j in range(24):
 a=j*math.tau/24;b=(j+1)*math.tau/24
 skin_piece('Cubierta | paño de latón %02d'%j,cpr,a+.0006,b-.0006,stad_roof[(j*13+j//6)%4],.046,7)
 wire('Cubierta | junta fina', [point(r,a,.002) for r in cpr[1:]],.004,stad_seam)
ell('Cubierta | cierre central a ras',sx,sy,[(8.406,.151,.117),(8.419,.156,.121),(8.438,.102,.077),(8.441,.053,.041)],stad_roof[1],36,True)
band_curve('Cubierta | canalón perimetral',[(5.797,4.65,3.43),(5.824,4.66,3.447),(5.841,4.64,3.43)],0,math.tau,stad_seam,128)
# Actual recessed vestibule. Jambs and soffit connect the outer shell to a rear row of doors.
wy=sy-4.70; inner=sy-4.10
def cube(n,x,y,z,w,d,h,m,bev=.024):return box(n,sx+x,y,z,w,d,h,m,bev)
for side in (-1,1):
 cube('Vestíbulo | jamba estructural',side*2.00,wy+.28,.22,.38,.76,1.94,stad_rib)
 cube('Vestíbulo | recubrimiento interior',side*1.80,wy+.39,.25,.085,.66,1.76,stad_concrete)
 cube('Vestíbulo | encuentro del zócalo',side*2.22,wy+.32,.26,.24,.57,.45,stad_base)
cube('Vestíbulo | fondo continuo',0,inner+.16,.24,3.57,.14,1.78,stad_inside)
cube('Vestíbulo | losa integrada en el dintel',0,wy+.13,1.979,4.08,.90,.154,stad_rib)
cube('Vestíbulo | goterón del alero',0,wy-.311,1.962,4.08,.056,.067,stad_metal,.012)
for i in range(6):
 x=(i-2.5)*.51
 cube('Puertas | luz de vidrio en su marco',x,inner-.054,.398,.446,.028,1.14,stad_glass,.014)
 cube('Puertas | zócalo de aluminio',x,inner-.083,.293,.471,.028,.143,stad_metal,.007)
 cube('Puertas | manilla horizontal',x,inner-.109,.817,.274,.021,.027,stad_metal,.009)
for i in range(7):
 x=(i-3)*.51
 cube('Puertas | divisor vertical',x,inner-.089,.284,.042,.029,1.54,stad_metal,.006)
cube('Puertas | dintel continuo',0,inner-.072,1.831,3.25,.126,.136,stad_metal,.014)
cube('Puertas | travesaño superior',0,inner-.079,1.567,3.27,.048,.042,stad_metal,.009)
for j in range(3):
 cube('Vestíbulo | luminaria de techo',(j-1)*1.04,wy-.43,1.928,.46,.115,.043,stad_amber,.016)
# Landing and stone steps are part of the building. Paths remain outside this asset.
for j,(z,w,d) in enumerate(((.048,4.63,.96),(.113,4.46,.75),(.177,4.29,.50),(.241,4.07,.27))):
 cube('Acceso | escalón continuo %02d'%j,0,wy-.63+j*.104,z,w,d,.076,stad_concrete,.021)
for i in range(14):
 for j in range(3):
  cube('Acceso | losa con junta',(i-6.5)*.257,wy-.39+j*.229,.269,.250,.221,.030,stad_paver[(i+7*j)%3],.005)
# Dark thin ventilation reveals around the rear base, absent over the entrance.
for j in range(15):
 a=.09+j*math.tau/15
 if abs(math.atan2(math.sin(a-front_axis),math.cos(a-front_axis)))<.52:continue
 for i in range(3):
  aa=a+(i-1)*.025
  x,y,z=point((.51,6.76,4.745),aa,.018)
  o=box('Zócalo | ventilación encastrada',x,y,z,.082,.054,.107,stad_joint,.008)
  o.rotation_euler.z=aa+math.pi/2
# Joinery pass: solid carrier behind the facade, maintained access recess and a separate rear service door.
for j,(lo,hi) in enumerate(((theta0,front_axis-2*step),(front_axis+2*step,theta0+math.tau))):
 skin_piece('Fachada | soporte mineral detrás de paneles',[(z,r-.093,d-.093) for z,r,d in prof],lo,hi,stad_base,.061,64)
skin_piece('Fachada | soporte sobre el acceso',[(z,r-.093,d-.093) for z,r,d in prof[3:]],front_axis-2*step,front_axis+2*step,stad_base,.061,28)
for j in range(3):
 cube('Vestíbulo | soporte oculto de marquesina',(j-1)*1.1,wy-.19,1.851,.105,1.16,.145,stad_metal,.016)
cube('Puertas | cajeado inferior de guía',0,inner-.125,.277,3.24,.088,.035,stad_metal,.009)
for i in range(3):
 xx=(i-1)*1.02
 cube('Puertas | sensor discreto',xx,inner-.124,1.738,.136,.035,.038,stad_inside,.005)
 for side in (-1,1):
  pass
rear_y=sy+4.765
rear_metal=mat('Estadio | chapa de la puerta de servicio',(.126,.164,.183),.47,.66)
for i in range(2):
 cube('Servicio posterior | hoja negra',(.36 if i else -.36),rear_y,.294,.688,.12,1.505,rear_metal)
cube('Servicio posterior | cubrejuntas',0,rear_y+.062,.277,.051,.041,1.60,stad_metal)
for side in (-1,1):
 cube('Servicio posterior | jamba',side*.753,rear_y+.04,.275,.058,.13,1.60,stad_metal)
cube('Servicio posterior | dintel',0,rear_y+.04,1.851,1.57,.14,.088,stad_metal)
cube('Servicio posterior | umbral',0,rear_y+.185,.221,1.62,.49,.079,stad_concrete)
for i in range(3):
 cube('Servicio posterior | ventilación de dosel',0,rear_y+.069,1.957+i*.054,.59,.131,.025,stad_joint,.005)

# Glazed entrance and fitted recess: preserve the exterior envelope and the sole building datum.
door_bs=next(n for n in stad_glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
door_bs.inputs['Base Color'].default_value=(.55,.67,.73,1)
door_bs.inputs['Roughness'].default_value=.095
door_bs.inputs['Metallic'].default_value=.04
door_bs.inputs['Transmission Weight'].default_value=.96
door_bs.inputs['IOR'].default_value=1.46
door_bs.inputs['Coat Weight'].default_value=.08
door_bs.inputs['Coat Roughness'].default_value=.14
# Seven independently editable cut letters, measured with the historic sign as
# a size guide. No screenshot texture or machine-specific font in the build.
trazos={
 'S': [[(.92,.86),(.79,1),(.26,1),(.10,.91),(.03,.78),(.03,.65),(.12,.54),(.29,.47),(.66,.38),(.73,.32),(.73,.25),(.66,.19),(.30,.19),(.16,.27),(0,.12),(.18,0),(.72,0),(.91,.10),(.98,.25),(.97,.37),(.88,.49),(.71,.55),(.32,.65),(.27,.70),(.27,.76),(.34,.81),(.66,.81),(.77,.74)]],
 'T': [[(0,.82),(.36,.82),(.36,0),(.64,0),(.64,.82),(1,.82),(1,1),(0,1)]],
 'A': [[(0,0),(.21,0),(.30,.20),(.70,.20),(.79,0),(1,0),(.61,1),(.39,1)],[(.37,.38),(.50,.73),(.63,.38)]],
 'D': [[(0,0),(.56,0),(.76,.07),(.90,.20),(.97,.33),(1,.49),(.97,.66),(.91,.79),(.77,.93),(.56,1),(0,1)],[(.24,.19),(.51,.19),(.64,.24),(.72,.33),(.76,.49),(.72,.65),(.64,.77),(.51,.81),(.24,.81)]],
 'I': [[(.12,0),(.88,0),(.88,1),(.12,1)]],
 'U': [[(0,1),(0,.31),(.06,.16),(.18,.05),(.35,0),(.65,0),(.82,.05),(.94,.16),(1,.31),(1,1),(.75,1),(.75,.34),(.71,.25),(.63,.20),(.37,.20),(.29,.25),(.25,.34),(.25,1)]],
 'M': [[(0,0),(.23,0),(.23,.66),(.45,.32),(.55,.32),(.77,.66),(.77,0),(1,0),(1,1),(.76,1),(.50,.60),(.24,1),(0,1)]],
}
canto_letras=mat('Estadio | canto azul grisáceo del rótulo',(.36,.48,.54),.43,.30)
cara_letras=mat('Estadio | esmalte azul del rótulo',(.065,.208,.345),.34,.26)
def letra_recortada(g,ancho,alto,mundo,rot):
 d=bpy.data.curves.new('Perfil macizo '+g,'CURVE')
 d.dimensions='2D';d.fill_mode='BOTH';d.extrude=.108;d.bevel_depth=.019;d.bevel_resolution=3
 for i,coords in enumerate(trazos[g]):
  q=list(coords)
  area=sum(x*ny-y*nx for (x,y),(nx,ny) in zip(q,q[1:]+q[:1]))
  if (area>0)!=(i==0):q.reverse()
  line=d.splines.new('POLY');line.points.add(len(q)-1)
  for v,(x,y) in zip(line.points,q):v.co=((x-.5)*ancho,y*alto,0,1)
  line.use_cyclic_u=True
 tmp=bpy.data.objects.new('Perfil provisional '+g,d);C[group].objects.link(tmp)
 dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
 md=bpy.data.meshes.new_from_object(tmp.evaluated_get(dg),depsgraph=dg)
 bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(d)
 o=bpy.data.objects.new('Nombre | '+g+' en relieve',md);C[group].objects.link(o)
 md.materials.append(canto_letras);md.materials.append(cara_letras)
 ztop=max(v.co.z for v in md.vertices)
 for poly in md.polygons:
  if poly.center.z>ztop-.023 and poly.normal.z>.78:poly.material_index=1
 o.location=mundo;o.rotation_euler=rot
 return o
# Letter boundaries relative to the measured width. Different glyph widths
# preserve the silhouette and spacing instead of forcing equal font advances.
for g,(x1,x2) in zip('STADIUM',((122,129.7),(130.5,138.3),(139.1,147.2),(148,156.3),(157.0,160.8),(161.7,169.8),(170.6,179.1))):
 scale=13.8/90
 x=((x1+x2)/2-150)*scale
 ax,ay=6.82,4.79
 y=sy-ay*math.sqrt(1-(x/ax)**2)
 turn=math.atan(ay*x/(ax*ax*math.sqrt(1-(x/ax)**2)))
 ancho=(x2-x1)*scale/math.cos(turn)*(.974 if g not in 'SM' else 1.)
 letra_recortada(g,ancho,(1.58 if g not in 'SU' else 1.61),(sx+x,y-.149,1.38),(math.radians(85),0,turn))
# Bring the foyer opening into the oval shell, with lateral shell returns.
for side in (-1,1):
 lo,hi=sorted((front_axis+side*.293,front_axis+side*.402))
 skin_piece('Acceso | mejilla curva integrada',list(prof[:4]),lo,hi,stad_wall[1],.13,16)
# Through the glass, a deep entrance reads as an interior rather than blue metal doors.
backpanel=bpy.data.objects.get('Vestíbulo | fondo continuo')
if backpanel:
 backpanel.location.y+=.61
 backpanel.data.materials[0]=stad_concrete
cube('Vestíbulo | losa interior continua',0,inner+.36,.239,3.54,.87,.104,stad_concrete,.018)
cube('Vestíbulo | cielo raso detrás de las puertas',0,inner+.30,1.894,3.51,.79,.064,stad_metal,.016)
lightwall=mat('Estadio | chapa cálida de vestíbulo',(.36,.29,.187),.64,.06,.09)
lightglass=mat('Estadio | señal interior crema',(.93,.73,.355),.42,0,.62)
for side in (-1,1):
 cube('Vestíbulo | panel interior lateral',side*1.72,inner+.32,.42,.072,.76,1.38,lightwall,.013)
 cube('Vestíbulo | luz cálida detrás de puerta',side*.99,inner+.69,1.34,.62,.038,.096,lightglass,.013)
 cube('Vestíbulo | pilar de la segunda entrada',side*.92,inner+.65,.32,.115,.098,1.51,stad_metal,.010)
d=bpy.data.lights.new('Vestíbulo | luz indirecta cálida','AREA')
d.energy=16;d.color=(1,.81,.62);d.shape='RECTANGLE';d.size=1.6;d.size_y=.43
o=bpy.data.objects.new(d.name,d);collection(group).objects.link(o);o.location=(sx,inner+.21,1.80)
cube('Vestíbulo | dintel interior retraído',0,inner+.66,1.827,1.97,.104,.11,stad_metal,.018)
for i in range(3):
 cube('Vestíbulo | junta de solado interior',0,inner+.17+i*.177,.346,3.48,.013,.012,stad_joint,.002)
for j in range(3):
 x=(j-1)*1.02
 cube('Entrada | cubrejuntas de pareja de puertas',x,inner-.126,.31,.024,.027,1.23,stad_metal,.006)
# Base ventilation is built into a shallow metal frame and reads at a lower height.
for j in range(15):
 a=.09+j*math.tau/15
 if abs(math.atan2(math.sin(a-front_axis),math.cos(a-front_axis)))<.52:continue
 xx,yy,z0=point((.49,6.76,4.745),a,.012)
 ob=box('Ventilación | marco bajo',xx,yy,z0,.314,.048,.155,stad_joint,.014)
 ob.rotation_euler.z=a+math.pi/2

# Close-up materials: continuous mineral aggregate and restrained weathering, not a painted wash.
def mineral_variation(material,base_scale,low,high,rlo,rhi):
 nt=material.node_tree
 n=nt.nodes;L=nt.links
 bs=next(node for node in n if node.type=='BSDF_PRINCIPLED')
 base=tuple(bs.inputs['Base Color'].default_value[:3])
 coord=n.new('ShaderNodeTexCoord')
 broad=n.new('ShaderNodeTexNoise');broad.inputs['Scale'].default_value=base_scale
 broad.inputs['Detail'].default_value=3.0
 L.new(coord.outputs['Object'],broad.inputs['Vector'])
 col=n.new('ShaderNodeValToRGB')
 col.color_ramp.elements[0].position=.24;col.color_ramp.elements[0].color=(*[c*low for c in base],1)
 col.color_ramp.elements[1].position=.78;col.color_ramp.elements[1].color=(*[min(1,c*high) for c in base],1)
 L.new(broad.outputs['Fac'],col.inputs[0]);L.new(col.outputs['Color'],bs.inputs['Base Color'])
 rng=n.new('ShaderNodeMapRange');rng.inputs['To Min'].default_value=rlo;rng.inputs['To Max'].default_value=rhi
 L.new(broad.outputs['Fac'],rng.inputs['Value']);L.new(rng.outputs['Result'],bs.inputs['Roughness'])
for j,m in enumerate(stad_wall):
 mineral_variation(m,4.2,.963,1.024,.40+.012*j,.58+.012*j)
 bs=next(node for node in m.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
 bs.inputs['Specular IOR Level'].default_value=.31
 bs.inputs['Coat Weight'].default_value=.14
 bs.inputs['Coat Roughness'].default_value=.36
mineral_variation(stad_base,5.6,.81,1.09,.63,.88)
mineral_variation(stad_concrete,6.1,.86,1.06,.61,.83)
for j,m in enumerate(stad_roof):
 mineral_variation(m,9.0,.969,1.018,.28+.010*j,.42+.012*j)
 bs=next(node for node in m.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
 bs.inputs['Specular IOR Level'].default_value=.31
 bs.inputs['Coat Weight'].default_value=.21
 bs.inputs['Coat Roughness'].default_value=.30

# Stone fascia has a drained reveal just above the paving, interrupted at real entrances.
base_joint=mat('Estadio | sombra del zócalo',(.23,.216,.166),.88)
collar=[(.335,6.55,4.64),(.366,6.577,4.658),(.401,6.605,4.676)]
for lo,hi in ((front_axis+.43,math.pi/2-.20),(math.pi/2+.20,front_axis+math.tau-.43)):
 band_curve('Zócalo | resalte perimetral de drenaje',collar,lo,hi,stad_base,66)
 wire('Zócalo | ranura de sombra',[point(collar[-1],lo+(hi-lo)*q/66,.005) for q in range(67)],.014,base_joint)
# Recessed louvers with visible slats, rather than a black decal.
stad_louvre=mat('Estadio | aletas de ventilación',(.24,.23,.189),.48,.63)
for j in range(15):
 a=.09+j*math.tau/15
 if abs(math.atan2(math.sin(a-front_axis),math.cos(a-front_axis)))<.52:continue
 for z0 in (.524,.560):
  xx,yy,_=point((z0,6.76,4.745),a,.047)
  ob=box('Ventilación | lama horizontal',xx,yy,z0,.233,.014,.017,stad_louvre,.003)
  ob.rotation_euler.z=a+math.pi/2

# The thin threshold channel and drain have real depth; leave the central entry unobstructed.
tread=mat('Estadio | acero mate de umbral',(.205,.220,.221),.47,.72)
cube('Acceso | canal de drenaje encastrado',0,wy-.454,.300,3.54,.079,.011,stad_joint,.003)
for i in range(44):
 cube('Acceso | travesaño estrecho de rejilla',(i-21.5)*.079,wy-.453,.309,.021,.067,.008,tread,.002)
for i in range(5):
 cube('Servicio posterior | línea antideslizante',0,rear_y+.10+i*.060,.298,1.41,.016,.009,tread,.002)
cube('Servicio posterior | botonera',.615,rear_y+.095,1.025,.091,.028,.153,tread,.010)
cube('Servicio posterior | botón bajo relieve',.615,rear_y+.112,1.091,.028,.013,.027,lightglass,.004)

# The vestibule is now legible through relatively thin panes.
# Kept inside the existing walls, without changing the map or making a playable interior.
lobby_ceiling=mat('Estadio | plafón opal del vestíbulo',(.82,.76,.62),.44,0,1.25)
lobby_finish=mat('Estadio | piedra del vestíbulo',(.62,.54,.414),.67)
lobby_floor=mat('Estadio | terrazo del vestíbulo',(.47,.431,.365),.48)
cube('Vestíbulo | terrazo continuo',0,inner+.42,.353,3.535,.865,.019,lobby_floor,.007)
for side in (-1,1):
 cube('Vestíbulo | retorno de piedra hacia adentro',side*1.63,inner+.47,.372,.088,.72,1.45,lobby_finish,.009)
 cube('Vestíbulo | rodapié al fondo',side*1.58,inner+.40,.363,.063,.76,.118,tread,.007)
 cube('Vestíbulo | pantalla lateral de paso',side*1.26,inner+.67,.386,.466,.057,1.245,lobby_finish,.010)
 cube('Vestíbulo | trazo del solado',side*.83,inner+.41,.372,.021,.775,.006,tread,.002)
 cube('Vestíbulo | línea indirecta bajo plafón',side*.90,inner+.38,1.871,.074,.65,.025,lobby_ceiling,.009)
 cube('Vestíbulo | encuentro superior de jamba',side*1.79,wy+.26,1.821,.16,.67,.13,stad_rib,.016)
# Use slim perimeter hardware and let the crystal, not the metal, occupy most of the opening.
for i in range(6):
 x=(i-2.5)*.51
 for edge in (-1,1):
  cube('Puertas | perfilería fina del cristal',x+edge*.224,inner-.067,.391,.019,.032,1.165,stad_metal,.004)
 cube('Puertas | marco superior del cristal',x,inner-.066,1.529,.468,.037,.026,stad_metal,.004)
 cube('Puertas | punto de anclaje de manilla',x-.10,inner-.102,.805,.045,.025,.042,tread,.004)
 cube('Puertas | punto de anclaje de manilla',x+.10,inner-.102,.805,.045,.025,.042,tread,.004)
# Feedback fixtures sit in the jambs rather than protruding across access.
for side in (-1,1):
 cube('Acceso | lector encastrado en jamba',side*1.83,wy-.12,.984,.082,.043,.144,stad_metal,.013)
 cube('Acceso | testigo de lector',side*1.83,wy-.148,1.080,.034,.014,.017,lightglass,.004)
# A reachable side landing joins the small local height change without erasing the frontal steps.
for side in (-1,1):
 xx=sx+side*2.29
 y0=wy-.015; y1=wy+.35
 # Two changes of level are within the original base. The edges are real closed meshes.
 va=[(xx+u*w,y,z0) for z0 in (.247,.268) for y,w in ((y0,.17),(y1,.18)) for u in (-1,1)]
 vv=[(x,y,z+(0.038 if i>=6 else 0)) for i,(x,y,z) in enumerate(va)]
 mesh('Acceso | encuentro inclinado de los laterales',vv,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],stad_concrete,.011)
# Low vestibule in the opening view. Keep the terrace and threshold at their
# original datum; only the foyer leaves/hardware/soffit follow the lowered lintel.
bpy.context.view_layer.update()
for entry in list(C['02 Estadio central'].objects):
 name0=entry.name
 if name0.startswith('Vestíbulo |') and entry.type=='LIGHT':
  entry.location.z=.306+(entry.location.z-.306)*.55
  continue
 if not name0.startswith(('Vestíbulo |','Puertas |','Entrada |','Acceso | lector','Acceso | testigo')) or entry.type!='MESH':continue
 M0=entry.matrix_world.copy()
 Mi=M0.inverted_safe()
 for v in entry.data.vertices:
  p=M0@v.co
  if p.z>.306:p.z=.306+(p.z-.306)*.55
  v.co=Mi@p
 entry.data.update()
# Grow only the upper mineral shell; keep the vestibule and terrace on their datum.
# The measured roof keeps its own physical curve and is translated as one piece.
def estadio_cota(z):
 q=min(z,5.82)-2.26
 e=.18
 h=0. if q<=-e else q if q>=e else (q+e)*(q+e)/(4.*e)
 return z+.29*h
# One horizontal-radius curve for the whole side, rather than a straight upper
# wall stuck to a separate taper. Original shoulder elevation and roof stay put.
# Profile fitted to the visible lateral trace at nine heights, using a single
# smooth meridian so matching the trace does not create scattered ridges.
perfil_lateral=((.26,5.30),(.40,5.57),(.82,6.31),(1.54,6.71),(2.14,6.85),(2.73,6.91),(3.10,6.72),(3.55,6.53),(4.06,6.28),(4.55,5.99),(5.16,5.70))
sec_lateral=[(rb-ra)/(zb-za) for (za,ra),(zb,rb) in zip(perfil_lateral,perfil_lateral[1:])]
pend_lateral=[sec_lateral[0]]+[2*a*b/(a+b) if a*b>0. else 0. for a,b in zip(sec_lateral,sec_lateral[1:])]+[-.89]
def radio_curvo(z):
 z=max(perfil_lateral[0][0],min(z,perfil_lateral[-1][0]))
 for i,((za,ra),(zb,rb)) in enumerate(zip(perfil_lateral,perfil_lateral[1:])):
  if za<=z<=zb:
   h=zb-za; u=(z-za)/h;u2=u*u;u3=u2*u
   return (2*u3-3*u2+1)*ra+(u3-2*u2+u)*h*pend_lateral[i]+(-2*u3+3*u2)*rb+(u3-u2)*h*pend_lateral[i+1]
# Loft of horizontal ellipses: an X meridian drawn from the visible contour
# and a continuous Y meridian inferred under an oval-body assumption.
# The opening is a separate inset, so its jambs and sign remain protected.
def suavizar(t):
 t=max(0.,min(1.,t))
 return t*t*t*(10.+t*(-15.+6.*t))
def fondo_abombado(z):
 if z<=2.63:
  t=max(0.,min(1.,(2.63-z)/2.30))
  return 4.82-.32*t*t
 t=min(1.,(z-2.63)/(5.565-2.63))
 return 4.82-1.11*t*t-.27*t**4
def modelar_pie(p):
 if p.z>=5.565:return p
 z=max(prof[0][0],p.z); oldx,oldy=prof[0][1:]
 for a,b in zip(prof,prof[1:]):
  if a[0]<=z<=b[0]:
   _,oldx,oldy=pblend(a,b,(z-a[0])/(b[0]-a[0]));break
 rel=p.x-sx
 f=suavizar((abs(rel)-2.9)/3.45)
 if p.z<5.565:
  # Gradually transfer from the measured lower shoulder to a single continuously
  # curving upper meridian; avoid a nearly linear series of upper-radius segments.
  t=max(0.,min(1.,(p.z-2.52)/(5.565-2.52)))
  xalto=6.91-1.62*t**1.60-.61*t**11
  mezcla=suavizar((p.z-2.03)/.74)
  medido=radio_curvo(p.z) if p.z<5.16 else oldx
  p.x+=(1 if rel>=0. else -1)*f*((1.-mezcla)*medido+mezcla*xalto-oldx)
 # At the very top the mineral moldings are continuous with the existing neck.
 # Blend the small remaining depth offset into that fixed junction.
 cierre=1.-suavizar((p.z-5.31)/.255)
 syrel=(p.y-sy)/oldy
 if syrel<0.:
  protector=1.-(1.-suavizar((p.z-2.72)/.90))*(1.-suavizar((abs(rel)-2.3)/2.8))
 else:protector=1.
 p.y+=syrel*(fondo_abombado(p.z)-oldy)*protector*cierre
 return p
bpy.context.view_layer.update()
for item in list(C['02 Estadio central'].objects):
 if item.name.startswith('Nombre | '):continue
 if item.type=='MESH':
  wm=item.matrix_world.copy()
  inv=wm.inverted_safe()
  for v in item.data.vertices:
   p=wm@v.co
   if item.name.startswith(('Fachada |','Zócalo |','Ventilación |','Acceso | mejilla')):p=modelar_pie(p)
   p.z=estadio_cota(p.z); v.co=inv@p
  item.data.update()
 elif item.type=='CURVE' and item.name.startswith('Zócalo |'):
  for spline in item.data.splines:
   for q in spline.points:q.co=(*modelar_pie(q.co.to_3d()),1)
 elif item.type=='CURVE' and item.name.startswith('Cubierta |'):
  item.location.z+=estadio_cota(5.82)-5.82
assert shelln==32
group='03 Laboratorio'
x,y=-10.87,.74
box('Laboratorio | basamento',x,y,.04,5.16,3.24,.22,trim)
box('Laboratorio | volumen bajo',x,y,.22,4.87,2.87,1.09,turq)
box('Laboratorio | segundo nivel',x,y+.12,1.25,4.44,2.60,.69,white)
box('Laboratorio | cornisa',x,y+.12,1.90,4.68,2.75,.15,turq)
for i in range(5):box('Laboratorio | ventanal',x+(i-2)*.76,y-1.339,.58,.67,.085,.38,glz,.026)
for i in (-1,1):box('Laboratorio | equipo de cubierta',x+i*1.51,y+.42,2.05,.70,.65,.26,trim)
ell('Observatorio | anillo',x-.49,y+.26,[(2.03,1.04,.98),(2.32,1.04,.98)],turq,36)
ball('Observatorio | cupula',x-.49,y+.26,2.56,(.91,.91,.83),white,3)
ringpath('Observatorio | junta',x-.49,y+.26,2.42,.90,.90,.027,turq,48)
sign('Rotulo laboratorio','LABORATORIO',x,y-1.32,1.48,.35,navy)
group='04 Torre de la consola'
gx,gy=11.45,4.97
ell('Terraza elevada de la consola',gx,gy,[(.02,3.4,2.60),(.48,3.15,2.53),(1.44,2.70,2.11),(2.02,2.20,1.84),(2.12,2.26,1.88)],sand,44)
ell('Suelo circular superior',gx,gy,[(2.07,2.18,1.81),(2.19,2.18,1.81)],path,42)
box('Consola | apoyo',gx,gy,2.19,2.46,1.10,.23,trim)
box('Consola | carcasa gris',gx,gy,2.35,2.46,.92,3.34,white,.21)
box('Consola | marco de pantalla',gx,gy-.491,3.74,2.03,.168,1.57,black,.13)
box('Consola | pantalla verde',gx,gy-.588,3.94,1.71,.031,1.19,light,.085)
box('Consola | cruceta horizontal',gx-.63,gy-.489,3.05,.50,.097,.171,black,.043)
box('Consola | cruceta vertical',gx-.63,gy-.492,2.88,.17,.096,.50,black,.043)
for i in range(2):ball('Consola | boton',gx+.41+i*.39,gy-.51,3.05+i*.123,(.131,.071,.131),brick,2)
for i in range(3):box('Consola | rejilla',gx-.20+i*.15,gy-.47,2.68,.084,.085,.155,black,.013)
group='05 Club de minijuegos'
def kiosk(n,x,y,r,M,roof,cone):
 ell(n+' | base',x,y,[(.04,r*1.17,r*1.09),(.17,r*1.18,r*1.10),(.25,r*1.025,r*.90)],trim,24)
 ell(n+' | cuerpo',x,y,[(.22,r,r*.87),(1.43,r,r*.87)],M,30)
 ell(n+' | cubierta',x,y,[(1.36,r*1.15,r),(1.55,r*1.17,r),(2.55 if cone else 2.01,r*.09 if cone else r*.77,r*.08 if cone else r*.69)],roof,32,not cone)
 box(n+' | puerta',x,y-r*.88,.25,r*.65,.12,.87,glz,.07)
 for a in (-.6,.6):box(n+' | ventana',x+a*r,y-r*.72,.70,r*.22,.078,.35,white,.025)
kiosk('Pabellon lavanda',.70,-5.34,1.28,lilac,gold,True)
kiosk('Pabellon jade',3.65,-4.55,1.12,teal,purple,False)
kiosk('Pabellon amarillo',5.55,-6.59,.78,white,gold,True)
kiosk('Cabina violeta',2.45,-6.97,.78,purple,navy,True)
sign('Rotulo minijuegos','MINIJUEGOS',2.7,-8.13,.089,.42,navy,True)
group='06 Cancha exterior'
fx,fy=11.97,-3.50
ell('Cesped de la cancha',fx,fy,[(.045,4.55,3.06),(.115,4.61,3.11),(.162,4.43,2.95)],green,60)
ringpath('Borde de la cancha',fx,fy,.17,4.46,3.01,.066,wood,N=64)
ringpath('Circulo de la cancha',fx,fy,.17,1.18,1.18,.023,line,N=56)
wire('Linea central',[(fx,fy-2.2,.175),(fx,fy+2.2,.175)],.026,line)
for side in (-1,1):
 x=fx+side*2.7
 for j in range(2):box('Banco exterior',x,fy+side*.8+j*.31,.16,.93,.20,.17,wood,.03)
group='07 Palacio y torre del fondo'
x,y=-7.65,-6.03
box('Palacio | base',x,y,.04,3.91,2.65,.16,trim)
box('Palacio | salon',x,y,.20,3.65,2.39,1.14,white)
for i in range(4):box('Palacio | ventana',x+(i-1.5)*.69,y-1.216,.48,.45,.078,.54,glz)
# Roof ridges, no textures sourced from game data.
def gable(n,x,y,z,w,d,h,m):
 Q=[(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x,y-d/2,z+h),(x-w/2,y+d/2,z),(x+w/2,y+d/2,z),(x,y+d/2,z+h)]
 return mesh(n,Q,[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m,.017)
gable('Palacio | tejado rojo',x,y,1.30,3.91,2.65,.69,brick)
box('Palacio | aguja central',x,y,1.13,.66,.80,1.42,white)
ell('Palacio | tejadillo de aguja',x,y,[(2.53,.429,.452),(3.17,.045,.045)],brick,16)
# Back-left dark tower on a hill, visible as a distant landmark.
hillobj=ell('Cerro del castillo',-10.8,6.51,[(.04,4.33,2.96),(.40,3.97,2.77),(1.73,2.67,2.03),(2.64,1.64,1.32)],grass,33)
for i,(x,y,r,h) in enumerate(((-11,6.61,1.04,2.67),(-10.22,6.39,.75,2.02),(-11.67,6.22,.72,1.98))):
 ell('Torre oscura al fondo',x,y,[(2.56,r,r),(2.7,r,r),(2.56+h,r*.95,r*.95),(2.69+h,r*1.05,r*1.05)],castle,12)
 for j in range(8):
  a=j*math.tau/8;box('Merlon oscuro',x+.81*r*math.cos(a),y+.81*r*math.sin(a),2.65+h,.32,.32,.35,castle,.034)
 for j in range(2):box('Tronera ambar',x,y-r*.961,2.83+j*.57,.13,.07,.29,gold,.025)
group='08 Plaza y recorridos'
ell('Plaza central',-.65,-2.62,[(.04,4.27,2.54),(.092,4.27,2.54)],path,72)
for r in (1.0,1.08):ringpath('Incrustacion de la plaza',-.65,-2.61,.099,r,r,.016,trim)
walk('Avenida lateral al laboratorio',[(-.74,-2.62,.105),(-5.43,-2.22,.10),(-8.57,-1.80,.105),(-10.87,-.75,.11)],1.25)
walk('Paseo a minijuegos',[(-.65,-3.61,.105),(-.31,-4.37,.102),(2.82,-5.79,.102),(3.41,-7.16,.104),(5.5,-7.99,.105)],.88)
walk('Paseo a palacio',[(-2.87,-3.00,.103),(-5.30,-3.73,.106),(-6.60,-5.04,.101),(-7.59,-4.80,.104)],1.09)
walk('Paseo perimetral al campo',[(1.33,-2.41,.10),(4.20,-2.17,.106),(6.61,-2.0,.102),(8.03,-1.93,.105)],.98)
ramp=walk('Puente ascendente a la Game Boy',[(2.18,-2.41,.104),(4.85,-1.90,.32),(6.87,-.25,.78),(8.99,2.09,1.43),(10.30,3.57,2.15),(11.41,4.00,2.202)],1.45)
for i in (15,23,31,40,47):
 a=ramp[i]
 box('Pila de puente',a.x,a.y,.012,.50,.49,a.z-.058,trim,.08)
for s in (-1,1):
 U=[]
 for i,p in enumerate(ramp):
  Q=ramp[min(i+1,len(ramp)-1)]-ramp[max(i-1,0)];Q.z=0;Q.normalize();t=Vector((-Q.y,Q.x,0))*.73*s
  if i%7==2:box('Barrote de viaducto',p.x+t.x,p.y+t.y,p.z,.062,.062,.275,trim,.014)
  U.append(tuple(p+t+Vector((0,0,.26))))
 wire('Pasamanos de viaducto',U,.038,trim)
hilltree=BVHTree.FromPolygons([v.co.copy() for v in hillobj.data.vertices],[tuple(p.vertices) for p in hillobj.data.polygons])
walk('Camino blanco del castillo',[(-12.0,2.15,.10),(-13.2,3.8,.10),(-13.62,5.17,.10),(-12.93,6.10,.10),(-12.20,6.40,.10),(-11.85,5.79,.10)],.73,hill=hilltree)
walk('Entrada desde el paseo de mar',[(-13.,-4.80,.105),(-10.30,-4.28,.102),(-6.29,-3.52,.101),(-2.19,-3.30,.104)],1.40)
group='09 Arboles y mobiliario'
pads=[(sx,sy,8.39,5.59),(-10.87,.74,2.9,1.9),(gx,gy,3.55,2.7),(fx,fy,4.7,3.28),(-10.8,6.51,4.48,3.04),(-7.65,-6.03,2.3,1.69),(-.65,-2.62,4.42,2.7),(.7,-5.34,1.62,1.45),(3.65,-4.55,1.49,1.32),(5.55,-6.59,1.0,.85),(2.45,-6.97,1.03,.91)]
def inside(x,y):
 parity=False
 for (xa,ya),(xb,yb) in zip(outline,outline[1:]+outline[:1]):
  if (ya>y)!=(yb>y) and x<(xb-xa)*(y-ya)/(yb-ya)+xa:parity=not parity
 return parity
def tree(x,y,z,size,j):
 h=size*.73
 ell('Tronco',x,y,[(z,size*.056,size*.057),(z+h,size*.037,size*.036)],wood,7)
 ball('Copa de arbol',x,y,z+h,(size*.42,size*.35,size*.67),shade[j%4])
 used.append((x,y))
used=[]
for j in range(1150):
 x=rng.uniform(-15.9,15.95);y=rng.uniform(-9.65,8.85)
 if not inside(x*1.064,y*1.064):continue
 if any(((x-A)/U)**2+((y-B)/V)**2<1 for A,B,U,V in pads):continue
 if any((p.x-x)**2+(p.y-y)**2<.87**2 for r in roads for p in r[::3]):continue
 if any((u-x)**2+(v-y)**2<.44**2 for u,v in used):continue
 tree(x,y,.035,rng.uniform(.41,1.18),j)
 if len(used)>=136:break
for j,(x,y) in enumerate(((-2.4,-3.4),(1.6,-3.6),(-4.5,-2.7),(-6.9,-2.66),(1.65,-.95),(4.59,-2.43),(7.57,-.47),(-9.0,-2.46))):
 ell('Farola | poste',x,y,[(.095,.035,.035),(.85,.024,.024)],navy,10);ball('Farola | luz',x,y,.88,(.090,.090,.143),white,2)
ext=Path(__file__).with_name('detalle_v02.py')
exec(compile(ext.read_text('utf-8-sig'),str(ext),'exec'),globals())
ext3=Path(__file__).with_name('referencia_v03.py')
exec(compile(ext3.read_text('utf-8-sig'),str(ext3),'exec'),globals())
group='10 Camaras e iluminacion'
def camera(n,loc,at,size):
 ca=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,ca);collection(group).objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
 ca.type='ORTHO';ca.ortho_scale=size;return o
sc.camera=camera('Panoramica desde la bahia',(-1.6,-33,24),(.58,.0,2.17),42.0)
camera('Plaza desde el acceso',(-4.4,-19,8.8),(1.1,1.13,1.81),32.3)
bridge_cam=camera('Cotejo del viaducto',(16,-14,7.3),(8.3,1.5,1.35),15.2)
field_cam=camera('Cotejo del campo de entrenamiento',(13,-16,11.3),(12.09,-3.62,.22),12.8)
world=bpy.data.worlds.new('Cielo de la isla');world.use_nodes=True;sc.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.64,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.44
d=bpy.data.lights.new('Sol de la tarde','SUN');d.energy=2.3;d.angle=.23;d.color=(1,.92,.78);o=bpy.data.objects.new('Sol de la tarde',d);collection(group).objects.link(o);o.rotation_euler=(.44,-.64,-.42)
d=bpy.data.lights.new('Reflejo de la bahia','AREA');d.energy=990;d.shape='DISK';d.size=24;d.color=(.74,.84,1);o=bpy.data.objects.new('Reflejo de la bahia',d);collection(group).objects.link(o);o.location=(6,-17,13);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'
portable='--portable' in cli_args
sc.cycles.samples=24 if portable else 10
sc.cycles.use_denoising=not portable
sc.render.resolution_x=1120;sc.render.resolution_y=840;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.08
bpy.context.preferences.filepaths.save_version=0
for folder in ('modelo','vistas'):(root/folder).mkdir(exist_ok=True,parents=True)
for nm in ('02 Estadio central','03 Laboratorio','04 Torre de la consola','05 Club de minijuegos','06 Cancha exterior'):
 assert len(C[nm].objects)>6,nm
assert all(inside(x,y) for x,y in field_outline(fx,fy,4.68,3.04)), 'El campo debe asentarse dentro del terreno'
assert len([x for x in bpy.data.images if x.source=='FILE' and x.filepath and not x.packed_file])==0
audit={'colecciones':{c:len(o.objects) for c,o in C.items()},'arboles':len(used),'caminos':len(roads),'dependencias_externas':0,'revision':3,'huella_puente_y_Game_Boy':original_bridge,'campo_sin_trazado_de_futbol':True,'arcos_abiertos':sum(o.name.startswith('Arco abierto') for o in C['12 Viaducto abierto'].objects),'rutas_jugables_verificadas':False,'integrado_en_el_juego':False}
(root/'modelo'/'Resumen.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sc.render.filepath='//../vistas/Plaza_Inicial.png'
for win in bpy.context.window_manager.windows:
 for area in win.screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str((root/'modelo'/'Plaza_Inicial.blend').resolve()))
sc.render.filepath=str((root/'vistas'/'Plaza_Inicial.png').resolve())
bpy.ops.render.render(write_still=True)
if '--detalle' in cli_args:
 sc.camera=bridge_cam;sc.render.resolution_x=940;sc.render.resolution_y=650
 sc.render.filepath=str((root/'vistas'/'Detalle_Viaducto.png').resolve())
 bpy.ops.render.render(write_still=True)
 sc.camera=field_cam
 sc.render.filepath=str((root/'vistas'/'Detalle_Entrenamiento.png').resolve())
 bpy.ops.render.render(write_still=True)
# Standalone asset and close-ups, exported without the island, castle or reference images.
stad_collection=C['02 Estadio central']
assert len(stad_collection.objects)>270
bpy.data.libraries.write(str((root/'modelo'/'Estadio_Central_Independiente.blend').resolve()),{stad_collection},fake_user=True,compress=True)
assert sum(o.name.startswith('Zócalo | apoyo asentado') for o in stad_collection.objects)==2
assert sum(o.name.startswith('Bordillo | canto claro') for o in stad_collection.objects)==1
stad_audit={'apoyo_perimetral':2,'bordillo_rebajado':True,'anclaje':[sx,sy,.025],'paneles_fachada':shelln,'panos_cupula':24,'altura_cubierta':2.60,'ancho_blanco':13.8,'ancho_cupula':9.3,'rotulo_curvo':7,'rejilla_umbral':44,'panos_vidrio':6,'objetos':len(stad_collection.objects),'recursos_externos':0,'trabajo_local_007_editado':False,'integrado_en_el_juego':False,'paseo_de_la_plaza_incluido':False}
(root/'modelo'/'Estadio_Inspeccion.json').write_text(json.dumps(stad_audit,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
group='10 Camaras e iluminacion'
sc.cycles.samples=34 if portable else 28
sc.cycles.use_denoising=not portable
sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100
excluded=[]
for o in bpy.data.objects:
 if o.type not in {'LIGHT','CAMERA'} and not o.hide_render and o.name not in stad_collection.objects:
  o.hide_render=True;excluded.append(o)
group='02 Estadio central'
box('Base neutra solo para la foto',sx,sy,-.10,300,300,.10,mat('Estudio | suelo neutro',(.44,.43,.39),.86),0)
group='10 Camaras e iluminacion'
sc.camera=camera('Inspección de fachada',(-.40,-27.5,8.57),(-.60,2.5,4.08),18.55)
sc.render.filepath=str((root/'vistas'/'Estadio_Fachada.png').resolve())
bpy.ops.render.render(write_still=True)
sc.camera=camera('Inspección del acceso',(-4.2,-11.8,4.05),(-.60,-1.69,1.73),8.90)
sc.render.filepath=str((root/'vistas'/'Estadio_Acceso.png').resolve())
bpy.ops.render.render(write_still=True)
sc.cycles.samples=20 if portable else 14
sc.camera=camera('Inspección del costado posterior',(9.7,17.1,6.1),(-.60,3.05,2.4),18.0)
sc.render.filepath=str((root/'vistas'/'Estadio_Posterior.png').resolve())
bpy.ops.render.render(write_still=True)
print('ESTADIO_ASSET_VALIDADO',json.dumps(stad_audit,ensure_ascii=True))

print('PLAZA_VALIDADA',json.dumps(audit,ensure_ascii=True))
