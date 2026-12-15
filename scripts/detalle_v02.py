# Volumes from the N64 composition read locally. Nothing from the image is embedded.
from mathutils.geometry import tessellate_polygon
def prism(n,lo,hi,m,bev=.016):
 k=len(lo)
 return mesh(n,lo+hi,[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bev)
def extrude_xy(n,q,z,h,m,bev=.013):
 return prism(n,[(a,b,z) for a,b in q],[(a,b,z+h) for a,b in q],m,bev)
def aimx(n,x,y,z,w,d,h,angle,material):
 o=box(n,x,y,z,w,d,h,material,.027)
 o.rotation_euler.z=angle
 return o
def field_outline(x,y,rX,rY):
 return [(x+u*rX,y+v*rY) for u,v in ((-.64,-1),(.64,-1),(1,-.60),(1,.60),(.64,1),(-.64,1),(-1,.60),(-1,-.60))]
group='11 Muros de costa, caminos y accesos'
for name,a,b,sp in (('Paseo oeste',169,252,31),('Orilla del club',254,310,25),('Borde exterior del campo',312,345,14)):
 u0=math.radians(a);u1=math.radians(b)
 def edge(theta,scale,z):
  n=theta/math.tau*N;j=int(n)%N;w=n-int(n);r=outline[j];s=outline[(j+1)%N]
  return ((r[0]*(1-w)+s[0]*w)*scale,(r[1]*(1-w)+s[1]*w)*scale,z)
 for k in range(sp):
  p=u0+(u1-u0)*k/sp;q=u0+(u1-u0)*(k+1)/sp;delta=.0011
  points=[edge(j,v,-.189) for v,j in ((.987,p+delta),(1.003,p+delta),(1.003,q-delta),(.987,q-delta))]
  prism(name+' | sillar del malecón',points,[(x,y,.145) for x,y,z in points],trim,.013)
  rim=[edge(j,v,.14) for v,j in ((.983,p+delta),(1.006,p+delta),(1.006,q-delta),(.983,q-delta))]
  prism(name+' | albardilla del malecón',rim,[(x,y,z+.055) for x,y,z in rim],edges,.012)
# Southwest lookout and entrance apron: untangled walkways, little level changes and a wall below.
q=[(-14.86,-4.15),(-12.90,-4.45),(-11.76,-5.24),(-12.31,-6.49),(-13.27,-6.43),(-15.27,-4.91)]
extrude_xy('Mirador de caliza en costa oeste',q,-.77,.915,edges)
walk('Acera del mirador',[(-14.58,-4.93,.155),(-13.08,-4.90,.152),(-11.61,-4.38,.108),(-10.23,-4.27,.105)],.84)
for j,(x,y) in enumerate(((-13.56,-5.59),(-12.49,-5.45),(-10.16,-3.69),(-8.98,-3.84),(-4.75,-1.89),(1.74,-2.62),(4.13,-2.62),(5.07,-5.21))):
 box('Jardinera de borde bajo',x,y,.045,.69,.36,.19,trim,.054)
 box('Tierra de jardinera',x,y,.23,.55,.245,.023,wood,.038)
 for k in (-1,0,1):
  ball('Seto de paseo',x+k*.15,y,.345,(.14,.122,.14),shade[(j+k)%len(shade)],2)
# Double stairs give the palace and laboratory readable entrances without locking their paths.
for x,y,n in ((-10.87,-.61,'Entrada del laboratorio'),(-7.65,-4.81,'Entrada del palacio')):
 for i in range(3):
  box(n+' | grada',x,y-.22-i*.16,.059,1.08,.245,.06*(3-i),edges,.024)
# Continuous vaulted bridge. Every opening is geometric; there is no painted black panel.
group='12 Viaducto abierto'
for name in tuple(o.name for o in collection('08 Plaza y recorridos').objects if o.name.startswith('Pila de puente')):
 bpy.data.objects[name].hide_render=True;bpy.data.objects[name].hide_set(True)
# Use the measured axis of the ramp underneath the existing deck.
for s,(i,j) in enumerate(((16,22),(22,28),(28,34),(34,40),(40,46),(46,52),(52,56))):
 p,q=ramp[i],ramp[j]
 vec=q-p;vec.z=0;L=vec.length;T=vec.normalized();U=Vector((-T.y,T.x,0))
 top1=p.z-.084;top2=q.z-.084
 if min(top1,top2)<.23:continue
 rise=min(top1,top2)-.075;spring=max(.14,rise-L*.38);wide=L*.396
 interior=[]
 for h in range(17):
  k=math.tau*.5*h/16
  interior.append((L*.5+wide*math.cos(k),spring+(rise-spring)*math.sin(k)))
 Q=[(0,.026),(L*.5-wide,.026),(L*.5-wide,spring)]+list(reversed(interior))[1:-1]+[(L*.5+wide,spring),(L*.5+wide,.026),(L,.026),(L,top2),(0,top1)]
 def project(w,b,side):return (p.x+T.x*w+U.x*side,p.y+T.y*w+U.y*side,b)
 prism('Arco abierto del viaducto',[project(x,z,-.49) for x,z in Q],[project(x,z,.49) for x,z in Q],trim,.013)
 for k in (-1,1):
  wire('Dovela continua tallada',[project(x,z,.498*k) for x,z in interior],.035,edges)
  wire('Cornisa sobre los arcos',[project(0,top1-.033,.50*k),project(L,top2-.033,.50*k)],.027,path)
# A geometry lawn with eight sides, shallow bank and marked opposing boxes.
group='13 Cancha ochavada'
for name in ('Cesped de la cancha','Borde de la cancha','Linea central'):
 if name in bpy.data.objects:
  o=bpy.data.objects[name];o.hide_render=True;o.hide_set(True)
outer=field_outline(fx,fy,4.68,3.04);inner=field_outline(fx,fy,4.31,2.77)
prism('Explanada ochavada de tierra',[(x,y,.044) for x,y in outer],[(x,y,.174) for x,y in outer],sand,.027)
extrude_xy('Cancha de cal y hierba',inner,.164,.073,green)
wire('Linea central nueva',[(fx,fy-2.63,.244),(fx,fy+2.63,.244)],.028,line)
circ=bpy.data.objects.get('Circulo de la cancha')
if circ:circ.location.z=.077
for i in range(8):
 x0,y0=outer[i];x1,y1=outer[(i+1)%8]
 w0=inner[i];w1=inner[(i+1)%8]
 q=[(x0,y0,.174),(x1,y1,.174),(*w1,.235),(*w0,.235)]
 prism('Talud bajo de la cancha',q,[(x,y,z+.143) for x,y,z in q],wood,.019)
 # Slightly offset posts follow all diagonal sides.
 for f0 in (.14,.47,.81):
  A=Vector(q[0]).lerp(Vector(q[1]),f0)
  box('Piquete de cancha',A.x,A.y,.241,.074,.09,.27,trim,.009)
for side in (-1,1):
 for y in (-.70,.70):
  xx=fx+side*2.83
  box('Borde de zona de salida',xx,fy+y,.239,.91,.042,.016,line,.002)
 box('Borde trasero de zona de salida',fx+side*3.28,fy,.239,.038,1.42,.016,line,.002)
# Distant slopes are separate from the island, and constructed without a background photograph.
group='14 Sierra y costa lejana'
def ridge(name,y,z0,scale,m,phase):
 rr=random.Random(phase)
 N,M=100,25
 peaks=[(-47+k*8+rr.uniform(-1.5,1.5),rr.uniform(.44,1),rr.uniform(2.4,6.1),rr.uniform(-2.2,2.1)) for k in range(13)]
 vv=[]
 for j in range(M):
  t0=j/(M-1)
  for i in range(N):
   x=-50+i*100/(N-1)
   yy=y+(t0-.5)*17
   b=0
   for px,h,w,d in peaks:
    k=(x-px)/w
    k0=(yy-y-d)/4.3
    b=max(b,h*math.exp(-.6*(k*k+k0*k0)))
   z=-.87+(scale*b+z0*.35)*math.sin(math.pi*t0)**.85
   z+=math.sin(i*1.1+j*.53)*.09*math.sin(math.pi*t0)
   vv.append((x,yy,z))
 ff=[(i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j) for i in range(M-1) for j in range(N-1)]
 return mesh(name,vv,ff,m,0,True)
far=mat('Sierra azul de fondo',(.32,.43,.57),.88,0,.36)
mid=mat('Colinas atlánticas',(.25,.36,.37),.92,0,.26)
ridge('Silueta lejana de sierra',33,2.05,8.0,far,13)
ridge('Colinas delante de la sierra',25,.18,4.7,mid,24)
