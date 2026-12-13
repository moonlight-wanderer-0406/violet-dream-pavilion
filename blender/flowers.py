def plant(i,lod):
 c=col(['673ac5','9c60ee','4a45be','b383ff','ded4ff','6942d4'][i])
 h=[.64,.54,.57,.62,.48,.41][i]
 top=V((.124*sin(i*2),h,.12*cos(i*4)))
 x=X;normal=(Z+U*[.5,.17,.95,2.1,.3,-.28][i]).normalized();up=normal.cross(x)
 def stem(t):return top*t+X*(.071*sin(t*pi))
 sweep(flora,stem,.011,'436246',3 if lod else 7,4)
 for j in range(2 if lod else 6):
  d=polar(2.4*j+i*.3);w=U.cross(d)
  p=stem(j*.05);sz=.33+.089*sin(j*31+i)
  def leaf(u,t):
   a=u*2-1
   return p+sz*(d*(t-.112*abs(a)*sin(pi*t))+w*(a*(.008+.46*sin(t**.66*pi)**.82))+U*(.15*abs(a)*sin(pi*t)+t*(.83+.13*j)-.57*t*t))
  grid(flora,2 if lod else 5,2 if lod else 6,leaf,lambda u,t:mix(col('153747'),col('4a8354'),.2+.52*t+.18*cos(7*u)))
  if not lod:sweep(flora,lambda t:leaf(.5,t)+U*.005,.004,'849756',6,3)
 for j in range(5):
  a=[.52,-.52,1.78,-1.78,pi][j]
  d=x*sin(a)+up*cos(a);w=x*cos(a)-up*sin(a)
  size=(.162+.022*cos(i+j*3))*(1.12 if j==4 else 1)
  def pet(u,t):
   q=u*2-1;curl=.25 if i!=5 else .86
   return top+size*(d*(t-.117*t*q*q+.018*sin(19*u+i)*t)+w*q*(.065+.57*sin(pi*t**1.36)**.49)+normal*(.23*sin(pi*t)+curl*t**2+.096*q*q+.029*cos(17*u)*t**3+.036*j))
  def hue(u,t):
   return mix(col('ffdfa6'),mix(c,col('ffe6ff'),.34*t*t),min(1,t*3))*(.68+.36*t+.16*cos(9*u+j))
  grid(flora,2 if lod else 8,2 if lod else 8,pet,hue)
  if lod:continue
  for l in [-1,0,1]:
   sweep(flora,lambda t:pet(.5+.156*l*t,.031+.56*t)+normal*.005,lambda t:.0041-.0035*t,'532684',5,3)
 gem(flora,top+normal*.037,.024,'ffb432',5 if lod else 9,3)
 if not lod:
  for k in range(4):
   a=k*tau/4
   gem(flora,top+normal*.054+(x*sin(a)+up*cos(a))*.015,.009,'fff19d',5,3)
  bud=stem(.9)+X*.164
  sweep(flora,lambda t:mix(stem(.31),bud,t)+X*.032*sin(pi*t),.007,'527542',6,4)
  gem(flora,bud,(.033,.064,.037),c,7,4)
 return flush('FLORA_Violets',('Low' if lod else 'Viola')+str(i))[0]
def vines():
 for i in range(4):
  def pos(t):return V(((.16+.04*i)*sin(6*t+i),-t*(1.75+i*.48),.21*sin(pi*t)+.26*t+.12*sin(9*t+i)))
  sweep(flora,pos,lambda t:.029-.019*t,'273449',18,4)
  for j in range(21):
   t=j/21;p=pos(t);d=polar(2.4*j)
   petal(flora,p,p+d*.21-U*.245,U.cross(d)*.122,d*.093,mix(col('26404a'),col('528455'),.5+.5*cos(j*4)),3,2)
   if j%4==1:
    for k in range(4):petal(flora,p,p+polar(k*pi/2)*.108-U*.137,polar(k*pi/2+pi/2)*.064,polar(k*pi/2)*.04,'9854ee',3,2)
  o=flush('FLORA_Vines','Liana%d'%i)[0]
  for j in range(94):
   c,r=[(V(),15.31),(V((-5,0,14.7)),6.05),(V((-35.5,2.2,-8)),4.31),(V((13,0,3.6)),5.35),(V((-13,0,3.6)),5.35)][j%5]
   a=rand(0,tau);p=c+polar(a)*r
   if c.length and p.length<15:continue
   if j%5==1 and (p-V((-8,0,20))).length<3:continue
   if j%5==0 and (p-V((-5,0,14.7))).length<6:continue
   if j%5==2 and p.x>-32:continue
   if j%5==0 and min((p-V((k*13,0,3.6))).length for k in [-1,1])<5.2:continue
   if j%5 in (3,4) and p.z<1:continue
   seed(p-polar(a)*.27,6,.22,1.02)
   copy([o],'Trail%d_%d'%(i,j),p,a)
  o.location=xyz(V((-14,0,38+i*.36)))
def botanical():
 vines()
 high=[plant(i,False) for i in range(6)]
 low=[plant(i,True) for i in range(6)]
 for o in low:o.hide_set(True);o.hide_render=True
 for i,o in enumerate(high):o.location=xyz(V((-4.3+i*.09,0,13.8)))
 transforms=[]
 for idx,(p,n,spread,scale) in enumerate(beds):
  for j in range(int(n)):
   i=rng.choices(range(6),[5,4,4,4,1,2])[0];a=rand(0,tau);r=spread*sqrt(rng.random())
   base=p+polar(a)*r;size=scale*rand(.69,1.3)*(1.18-.37*r/spread)
   rot=rand(-2.24,2.24)
   transforms.append([i,*base,rot,size])
 # Keep individual linked flower meshes editable. Export their transforms as one data table.
 group=coll('FLORA_Planting')
 for j,(i,x,y,z,a,size) in enumerate(transforms):
  o=bpy.data.objects.new('Bloom%04d'%j,high[i].data);group.objects.link(o);o.location=(x,-z,y);o.rotation_euler.z=a;o.scale=(size,)*3;o['species']=i
def insects():
 # Body along local Z. Hinge axes along the thorax.
 gem(pearl,V(),(.021,.022,.134),'342249',8,5);gem(brass,Z*.101,.029)
 for k in [-1,1]:
  sweep(brass,lambda t:Z*(.114+.115*t)+X*k*.056*t+U*.068*t*t,.004,1,8,4)
 flush('FX_Butterflies','Thorax')
 for k in [-1,1]:
  for lower in [0,1]:
   def point(u,v):
    a=mix(-.21,1.05,u) if not lower else mix(-1.37,-.12,u)
    radius=(.249+.104*u if not lower else .194)*(.67+.33*sin(pi*u)**.38+.037*sin(27*u))
    return V((k*radius*cos(a)*v,.045*v*v+.011*sin(pi*u)*v,radius*sin(a)*v+(.06 if not lower else -.036)))
   grid(glass,19,6,lambda u,v:point(u,.02+.98*v),lambda u,v:mix(col('92f5ff' if k<0 else '84dfff'),col('7142e9'),.33+.33*cos(u*4)) if v<.92 else col('1a164c'))
   for j in range(9):
    sweep(pearl,lambda t:point(j/8,t),.0031,'33225e',6,4)
    gem(pearl,point((j+.41)/9,.902),.009,'d3e8ff',5,3)
   obs=flush('FX_Butterflies','Flutter%d%d'%(k+1,lower))
   for o in obs:
    for frame in range(1,32,2):
     o.rotation_euler.y=k*(.44+.78*sin(tau*(frame-1)/30-.27*lower))
     o.keyframe_insert(data_path='rotation_euler',frame=frame)

