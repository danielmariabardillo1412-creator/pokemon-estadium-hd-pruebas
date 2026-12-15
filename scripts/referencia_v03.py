import hashlib
def signature_bridge():
 out=[]
 for c0 in ('04 Torre de la consola','12 Viaducto abierto','08 Plaza y recorridos'):
  for o0 in C[c0].objects:
   if c0=='08 Plaza y recorridos' and not o0.name.startswith(('Puente ascendente','Pasamanos','Barrote de viaducto')):continue
   if o0.type=='MESH':d0=[tuple(v.co) for v in o0.data.vertices]
   elif o0.type=='CURVE':d0=[tuple(v.co) for s0 in o0.data.splines for v in s0.points]
   else:d0=[]
   out.append((o0.name,list(o0.location),list(o0.rotation_euler),d0))
 return hashlib.sha256(repr(sorted(out,key=lambda a:a[0])).encode()).hexdigest()
original_bridge=signature_bridge()
def conceal(o0):
 o0.hide_render=True;o0.hide_set(True)
# Stadium screenshot points in the right-hand lawn; they are geometry measurements, not texture pixels.
field_px=[(226,143),(231,134),(246,122),(264,119),(284,121),(300,127),(306,135),(305,149),(289,162),(270,166),(253,165),(234,154)]
# Undo the aerial foreshortening. Keep the existing field beside, not underneath, the bridge.
px0,py0=267,143
ax,ay=.109,.15
fx3,fy3=12.11,-3.62
field=[(fx3+(u-px0)*ax,fy3-(v-py0)*ay) for u,v in field_px]
for o0 in list(C['06 Cancha exterior'].objects)+list(C['13 Cancha ochavada'].objects):
 conceal(o0)
group='15 Campo de entrenamiento de la referencia'
lawn=mat('Hierba amarilla de entrenamiento',(.502,.68,.069),.81)
soft=mat('Hierba del circulo de practica',(.62,.75,.112),.78)
outgrass=mat('Hierba de la loma de entrenamiento',(.33,.51,.061),.85)
rimsoil=mat('Talud de tierra oscura',(.189,.136,.047),.94)
pale=mat('Marca crema de entrenamiento',(.89,.88,.36),.79,0,.065)
def expand(q,sx,sy):
 return [(fx3+(x-fx3)*sx,fy3+(y-fy3)*sy) for x,y in q]
def band(n,A0,B0,z1,z2,m,gaps=()):
 k=len(A0);vm=[(x,y,z1) for x,y in A0]+[(x,y,z2) for x,y in B0]
 return mesh(n,vm,[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k) if i not in gaps],m,.006)
# Soil apron and sloped embankment, not a raised sports fence.
ext=expand(field,1.052,1.061);crest=expand(field,1.018,1.028);inside0=expand(field,.964,.974)
extrude_xy('Suelo del antiguo campo de practicas',ext,.029,.094,outgrass,.015)
extrude_xy('Pradera marcada del campo',inside0,.106,.064,lawn,.013)
band('Terraplén hacia la loma',ext,crest,.105,.385,outgrass,(11,))
band('Cara interior terrosa del terraplen',inside0,crest,.168,.385,rimsoil,(11,))
# Segment thickness keeps the wall and lawn visibly connected even in a low view.
band('Canto vivo de hierba sobre tierra',crest,expand(field,1.004,1.01),.385,.371,outgrass,(11,))
CEN=(12.2,-3.72)
ell('Mancha interior clara de la practica',*CEN,[(.168,1.71,1.44),(.181,1.71,1.44)],soft,62)
def ring_2d(rx,ry):
 return [(CEN[0]+rx*math.cos(j*math.tau/96),CEN[1]+ry*math.sin(j*math.tau/96)) for j in range(96)]
band('Pintura crema plana del circulo',ring_2d(1.77,1.49),ring_2d(1.67,1.40),.186,.186,pale)
# The capture shows a low perimeter of stakes outside the lawn, not benches or football boxes.
for j,(x0,y0) in enumerate(ext):
 x1,y1=ext[(j+1)%len(ext)]
 k=max(1,round(math.hypot(x1-x0,y1-y0)/.42))
 for w0 in range(k):
  q0=(w0+.25)/k
  px=x0+(x1-x0)*q0;py=y0+(y1-y0)*q0
  dx=px-fx3;dy=py-fy3;L=max(.1,math.hypot(dx,dy))
  px+=dx/L*.17;py+=dy/L*.17
  if py>-1.3 and px<10.5:continue
  # The left arrival is left clear in the reference.
  if px<8.15 and -4.7<py<-2.9:continue
  dx=box('Estaca baja del terreno de entrenamiento',px,py,.049,.045,.055,.168,trim,.007)
for j,(x0,y0) in enumerate(((15.60,-5.43),(16.21,-4.43),(14.99,-6.11),(13.79,-6.85),(10.90,-6.61),(8.87,-6.18))):
 ball('Matorral al pie del talud',x0,y0,.26,(.34,.27,.25),shade[j%4])
# The terrace with brick-red cornices on the shore replaces the gabled cottage.
for o0 in list(C['07 Palacio y torre del fondo'].objects):
 if o0.name.startswith(('Palacio','Torre oscura','Merlon oscuro','Tronera ambar')):conceal(o0)
group='16 Palacio junto al agua'
px,py=-7.65,-6.03
redstone=mat('Cerámica rojiza del palacio',(.56,.126,.040),.50)
coral=mat('Enlucido claro del palacio',(.84,.72,.525),.64)
pool=mat('Cristal claro costero',(.26,.64,.73),.32,.19)
box('Palacio | base continua',px,py,.04,4.14,2.77,.25,trim)
box('Palacio | cuerpo al mar',px,py,.26,3.83,2.38,1.20,coral)
box('Palacio | cornisa rojiza inferior',px,py,1.32,4.06,2.60,.19,redstone)
box('Palacio | segundo cuerpo retranqueado',px-.22,py+.12,1.48,2.99,1.97,.41,white)
box('Palacio | terraza alta entre pretiles',px-.16,py+.11,1.83,3.38,2.19,.13,redstone)
for x0,y0,w,d in ((px-1.80,py,.17,2.63),(px+1.80,py,.17,2.63),(px,py-1.24,3.56,.14),(px,py+1.24,3.56,.14)):
 box('Palacio | antepecho de ladrillo',x0,y0,1.47,w,d,.19,redstone,.022)
for i0 in range(5):
 x=px+(i0-2)*.61
 box('Palacio | ventanal costero',x,py-1.20,.69,.34,.055,.41,glz,.023)
 box('Palacio | sillar del ventanal',x,py-1.25,.62,.47,.13,.075,white,.019)
box('Palacio | volumen bajo frente al agua',px+2.03,py-.49,.11,1.25,1.35,.72,white,.045)
box('Palacio | franja de vidrio azul de anexo',px+2.18,py-1.179,.32,.82,.039,.30,pool,.022)
ell('Palacio | remate cónico de terracota',px-.48,py+.17,[(1.92,.58,.55),(2.64,.046,.043)],redstone,20)
ell('Palacio | zócalo de la aguja',px-.48,py+.17,[(1.87,.69,.62),(1.98,.61,.58)],white,24)
# Back-left landmark: dark layered cliff with a tower rising through it, not a ring of crenellated cylinders.
group='17 Risco y castillo del fondo'
stone_a=mat('Risco de basalto negro',(.13,.176,.124),.87)
stone_b=mat('Risco húmedo oscuro',(.080,.112,.090),.89)
stone_c=mat('Costra verdosa de roca',(.182,.211,.119),.90)
R0=random.Random(9843)
sx0,sy0=-10.89,6.34
for k0,(dx,dy,z,rx,ry,h,tilt) in enumerate(((-.48,.23,2.25,1.48,1.18,1.73,-.18),(-.32,.49,3.67,1.26,.98,1.41,-.49),(-.90,.57,4.74,1.51,1.05,.81,-.43),(-1.30,.75,5.43,1.68,1.01,.70,-.34),(-1.60,.75,6.10,1.41,.84,.48,-.47))):
 rr=[]
 for z0,v0 in ((z,.88),(z+h*.34,1),(z+h*.77,1.055),(z+h,.79)):
  rr.append([(sx0+dx+tilt*(z0-z)/max(h,.1)+rx*math.cos(m*math.tau/11)*v0*(.80+.35*R0.random()),sy0+dy+ry*math.sin(m*math.tau/11)*v0*(.82+.31*R0.random()),z0+R0.uniform(-.06,.07)) for m in range(11)])
 n=len(rr[0]);Q=[v for r in rr for v in r];T=[tuple(range(n-1,-1,-1)),tuple(range(3*n,4*n))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]
 rock_ob=mesh('Estrato de roca quebrado y escorado',Q,T,[stone_a,stone_c,stone_b][k0%3],.034)
def tier(n,z,x,y,rx,ry):
 return [(x+rx*math.cos(t0*math.tau/8+math.pi/8),y+ry*math.sin(t0*math.tau/8+math.pi/8),z) for t0 in range(8)]
x,y=sx0+.59,sy0-.25
prism('Torre sobria encastrada en el risco',tier('base',2.52,x,y,.79,.72),tier('alto',5.09,x+.12,y,.62,.62),castle,.044)
prism('Cornisa superior de la torre',tier('base',5.03,x+.12,y,.64,.65),tier('alto',5.34,x+.09,y,.58,.62),stone_a,.06)
for i in range(3):box('Ventana oblonga iluminada del risco',x+.047+i*.028,y-.654,3.43+i*.51,.17,.061,.301,light,.037)
# The laboratory is made of stepped pale roofs and narrow blue windows rather than one slab.
group='18 Remates de laboratorio'
lx,ly=-10.87,.74
for side in (-1,1):
 for j0 in range(3):
  box('Laboratorio | ventana estrecha del ala',lx+side*2.445,ly-.72+j0*.66,.53,.065,.37,.31,glz,.029)
 box('Laboratorio | ala inferior saliente',lx+side*2.24,ly-.14,.13,.63,2.62,.31,white,.046)
box('Laboratorio | pretil retranqueado',lx+.23,ly+.97,2.10,3.70,.19,.22,white,.045)
box('Laboratorio | marquesina sobre la llegada',lx,ly-1.642,1.16,1.62,.62,.091,white,.058)
for side in (-1,1):box('Laboratorio | apoyo de marquesina',lx+side*.68,ly-1.83,.166,.074,.076,1.0,trim,.024)
assert signature_bridge()==original_bridge,'El puente y la consola no deben cambiar'
