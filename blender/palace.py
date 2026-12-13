def column(p,h,r,detail=True):
 def profile(m,ls,color=1,n=16):lathe(m,p,[(y,r*w) for y,w in ls],color,n)
 profile(stone,[(0,1.72),(.12,1.72),(.16,1.48),(.44,1.41),(.5,1.55),(.63,1.01),(h-.66,.86),(h-.4,1.2),(h-.25,1.61),(h-.1,1.7),(h,1.86)],lambda u,v:mix(col('ad9bb4'),col('fff9fc'),.55+.35*sin(tau*u*8+.5)),24)
 for y,k in [(.15,1.62),(.51,1.54),(.637,1.1),(h-.67,1.03),(h-.19,1.77),(h-.05,1.85)]:ring(gold,p+U*y,r*k,.035,1,16,5)
 if not detail:return
 for i in range(8):
  d=polar(i*pi/4);x=polar(i*pi/4+pi/2)
  petal(gold,p+d*r*.88+U*(h-.8),p+d*r*1.94+U*(h-.22),x*r*.52,-d*.09,1,5,3)
  if not i%2:
   tube(brass,[p+d*r+U*.65,p+d*r*.875+U*(h-.65)],.014,1,4)
   gem(pearl,p+d*r*1.37+U*(h-.34),(.05,.111,.05),'7188fe',7,4)
def arch(p,x,z,w,rise,th,material,deep=.02,n=24):
 sweep(material,lambda t:p+x*w*cos(pi*t)+U*rise*sin(pi*t)+z*deep,th,1,n,7)
def bay(level,y,r,n,h,door):
 base=V((0,y,r));width=r*math.tan(pi/n);w=width*(.845 if door else .696);rise=h*.39;s=h-rise-.27
 def q(x,a,z):return base+V((x,a,z))
 def slab(face,d,t=1):prism(stone,[q(x,a,.18) for x,a in face],[q(x,a,d) for x,a in face],t)
 for k in [-1,1]:
  slab([(k*w,0),(k*width,0),(k*width,h),(k*w,h)],-.32,'d5c9db')
  column(q(k*w,0,.24),s,.145 if door else .118,level==0)
  for a in [-.28,.18]:
   tube(brass,[q(k*w,0,a),q(k*w,s,a)],.067)
 for i in range(24):
  a,b=pi*i/24,pi*(i+1)/24
  slab([(w*cos(a),s+rise*sin(a)),(w*cos(b),s+rise*sin(b)),(w*cos(b),h),(w*cos(a),h)],-.32,.79+.17*(i%2))
 for rad,off,m,t in [(0,.19,gold,.096),(.15,.17,stone,.107),(.18,.26,gold,.025),(0,-.31,brass,.088)]:arch(q(0,s,0),X,Z,w+rad,rise+rad,t,m,off)
 for k in [-1,1]:
  sweep(gold,lambda t:q(k*(w+.13)*cos(t*pi/2),s+(rise+.13)*sin(pi*t/2)+.12*t,.327),.026,1,18,5)
  sweep(gold,lambda t:q(k*(w*(.56+.23*t)+.135*cos(t*tau)),h-.28-.31*t+.12*sin(t*tau),.228),.03,1,14,5)
 if not door:
  grid(window,16,5,lambda u,v:q(w*(2*u-1),.19+v*(s+rise*sqrt(max(0,1-(2*u-1)**2))-.19),-.052),lambda u,v:mix(col('d18c94'),col('fff9db'),sin(pi*u)*.77+.15))
  slab([(-w,0),(w,0),(w,.24),(-w,.24)],-.38)
  for i in [-1,0,1]:
   tube(brass,[q(i*w/2,.22,.03),q(i*w/2,s,.03)],.038)
   arch(q((i*.5+.25)*w,s*.68,0),X,Z,w*.25,s*.32,.034,gold,.038,12)
  arch(q(-.75*w,s*.68,0),X,Z,w*.25,s*.32,.034,gold,.038,12)
  tube(gold,[q(-w,s,.05),q(w,s,.05)],.045)
  rr=min(w*.64,rise*.57)
  for t in [-1,1]:
   sweep(brass,lambda a:q(t*w*(1-a),s+rise*a**.68,.05),.047,1,15)
  mid=q(0,s+rise*.33,.091)
  sweep(gold,lambda a:mid+X*rr*cos(a*tau)+U*rr*sin(a*tau),.044,1,28,6,True)
  flower(mid,X,U,Z,rr*.94,glass,'9768ff')
 if door:
  mid=q(0,s+rise*.72,.26)
  for j in [-1,1]:
   sweep(gold,lambda t:q(w*j*(1-t),s+.85*rise*sin(t*pi/2)**.78,.22),.043,1,20)
  flower(mid,X,U,Z,.32,glass)
  for i in range(11):
   t=pi*(i+.5)/11
   gem(gold,q((w+.135)*cos(t),s+(rise+.135)*sin(t),.283),.063,1,7,4)
 # Projecting ornamental bay posts with struts under the roof
 post=q(width,0,.16)
 column(post,h,.18,True)
 for k in [-1,1]:
  sweep(stone,lambda t:post+V((k*.28*t*t,h-1.34+1.24*t,1.03*t*t)),lambda t:.113-.053*sin(pi*t),1,12,7)
  sweep(gold,lambda t:post+V((k*.28*t*t,h-1.28+1.22*t,1.065*t*t+.082)),.03,1,12,5)
 return flush('ARCH_Arcades','L%d%s'%(level,'Gate' if door else 'Bay'))
def roof_sector(level,n,outer,inner,y,h):
 step=tau/n
 def surf(u,v,off=0):
  a=step*(u-.5);f=abs(u*2-1)
  r=mix(inner,outer,v)+(.4*f**4)*v
  return polar(a)*r+U*(y+h*(1-v)**2+.56*f**4*v**2+.13*v**7+off)
 grid(roof,24,12,lambda u,v:surf(u,v),lambda u,v:mix(col('201949'),col('6154a2'),.31+.34*sin(u*12*tau)+.26*v))
 grid(brass,16,6,lambda u,v:surf(u,v,-.19),.62)
 for f in [0,1]:grid(roof,20,1,lambda u,v:surf(u,f,-v*.19),'344077')
 for i in range(19):
  u=i/19
  sweep(roof,lambda t:surf(u,t,.019),.047,('333389','424993','233172')[i%3],11,6)
  gem(gold,surf(u,1,.005),.048,1,6,3)
  if i%2==0:sweep(stone,lambda t:surf(u,t,-.21),.063,'ac90a5',9,5)
 for i in range(1,8):
  sweep(roof,lambda t:surf(t,i/8,.018),.018,'6972bb',18,4)
 for off,r,m in [(.06,.048,gold),(-.045,.067,roof),(-.153,.054,gold),(-.26,.069,stone)]:
  sweep(m,lambda t:surf(t,1,off),r,'453585' if m==roof else 1,24,7)
 sweep(gold,lambda t:surf(0,t,.07+.31*t**11),lambda t:.075+.044*t**6,1,20,8)
 gem(gold,surf(0,1,.44),(.08,.19,.08))
 for k in [-1,1]:
  sweep(brass,lambda t:surf(.5+k*t*.5,1,-.24-.24*sin(pi*t)),.042,1,14,5)
 return flush('ARCH_Roofs','Pagoda%d'%level)
def dome(p,r,h,tag):
 n=10
 def q(u,v,d=0):
  a=tau*(u-.5)/n
  rad=r*(.055+.945*cos(v*pi*.5)**.83)*(1+.042*sin(u*pi))
  return p+polar(a)*(rad+d)+U*(h*(sin(v*pi*.5)**1.15+.044*sin(pi*u)*sin(pi*v)))
 grid(glass,15,15,lambda u,v:q(u,v),lambda u,v:mix(col('392987'),col('bc70f7'),.22+.65*sin(pi*u)**2+.13*cos(24*v)))
 for i in range(4):
  sweep(gold,lambda t:q(i/4,t,.032),.031 if i else .105,1,19,7)
 for y in [.21,.5,.76]:
  sweep(brass,lambda t:q(t,y+.05*sin(pi*t),.028),.036,1,13,5)
 for k in [-1,1]:
  sweep(gold,lambda t:q(.5+k*.47*sin(pi*t)**.67,t,.103),lambda t:.036+.04*sin(t*pi),1,23,6)
  sweep(gold,lambda t:q(.5+k*(.31+.19*cos(pi*t)),.21+.13*sin(t*tau)+.24*t,.119),.027,1,22,6)
  petal(glass,q(.5,.03,.1),q(.5+k*.31,.37,.13),X*r*.074,Z*.16,'9d73de')
 obs=flush('ARCH_Dome',tag+'Lobe')
 # Lobes are built locally around the dome centre
 for ob in obs:
  for v in ob.data.vertices:v.co-=V(xyz(p))
  ob.location=xyz(p)
 for i in range(1,n):copy(obs,tag+'Lobe%02d'%i,p,i*tau/n)
 for j in [0,.12]:ring(gold,p+U*j,r+.06,.087)
 tip=p+U*h;size=r*.217
 lathe(gold,tip,[(-.26,size*.44),(0,size*.63),(.17,size*.83),(.24,size*.66)])
 for i in range(9):
  a=i*tau/9;d=polar(a);w=polar(a+pi/2)
  start=tip+U*.12
  def bud(u,t):
   return start+U*(t*size*2.08)+polar(a+(.52*u-.26)*1.44)*size*(.04+.85*sin(t*pi)**.7+.31*(1-t)**3)
  grid(glass,6,13,bud,lambda u,v:mix(col('472794'),col('bb72ff'),sin(pi*u)*.78))
  sweep(gold,lambda t:bud(0,t),.033,1,18)
  petal(gold,start,start+(d*1.47+U*1.48)*size,w*.37*size,-U*size*.6,1)
  sweep(gold,lambda t:start+(d*(t+.56*t*t)+U*(.91*t+.75*t**7))*size,lambda t:.085-.067*t,1,16)
 gem(light,tip+U*(.12+2.08*size),.065)
 flush('ARCH_Dome',tag+'Bud')
def railmid(p,x,z,w,detail=True):
 # 1.05 metre railing, scrolls and open seed-pod medallion
 for k in [-1,1]:
  sweep(gold,lambda t:p+x*(k*w*(.03+.90*t))+U*(.12+.8*t+.09*sin(t*pi)),.027,1,12,5)
  sweep(brass,lambda t:p+x*(k*w*(.73-.225*cos(t*tau)*(.4+.6*t)))+U*(.4+.5*t+.18*sin(t*tau)),.025,1,16,5)
 sweep(gold,lambda t:p+x*.36*sin(t*tau)+U*(.55+.43*cos(t*tau)),.034,1,20,5,True)
 if detail:flower(p+U*.55,x,U,z,.293,glass,'8963ee',False)
def palace():
 for i in range(8):
  top=(i+1)*.16;radius=12.68-i*.348
  disc(stone,U*top,radius,.178,.73+.18*(i%2),128);ring(gold,U*(top-.052),radius,.019,1,128,5)
 flush('ARCH_Foundation','Stair')
 for level,(n,r,y,h,rout,rin,dh) in enumerate([(12,8,1.28,4.32,10.34,6.8,1.08),(10,6.13,6.64,3.42,8.48,5.0,1.03),(8,4.65,11.08,3.1,6.53,3.89,.83)]):
  for door in [True,False]:
   ids=[j for j in range(n) if ((j in [0,3,6,9] if level==0 else j in [2,n-2]))==door]
   group=bay(level,y,r,n,h,door)
   for o in group:o.rotation_euler.z=tau*ids[0]/n
   for j in ids[1:]:copy(group,'L%dArc%02d'%(level,j),V(),tau*j/n)
  group=roof_sector(level,n,rout,rin,y+h-.27,dh)
  for j in range(1,n):copy(group,'L%dRoof%02d'%(level,j),V(),tau*j/n)
  ceiling=y+h-.085
  disc(stone,U*ceiling,r+.49,.18,'dfb8aa',72)
  for rr in [.59,r*.68,r-.18]:ring(gold,U*(ceiling-.2),rr,.067)
  for j in range(n):
   a=tau*j/n;d=polar(a);pos=d*(r*.65)+U*(y+.02)
   if level==0:column(polar(a+pi/n)*(r*.65)+U*y,h-.18,.165)
   sweep(gold,lambda t:U*(ceiling-.27-.22*sin(pi*t))+d*(.62+(r-.6)*t)+polar(a+pi/2)*.39*sin(t*pi),.046,1,12)
  if level<2:
   rad=[8.55,6.02][level];landing=[6.64,11.08][level]
   disc(stone,U*landing,rad,.48,1,96)
   for dhh in [-.32,.05,.99]:ring(gold,U*(landing+dhh),rad-.11,.055,1,96)
   for j in range(n*2):
    a=tau*j/(n*2);d=polar(a);q=U*landing+d*(rad-.11)
    lathe(stone,q,[(0,.145),(.095,.16),(.24,.103),(.84,.084),(.95,.146),(1.08,.14)],1,8)
    gem(gold,q+U*1.16,.115,1,8,4)
    a+=pi/(n*2)
    railmid(U*landing+polar(a)*(rad-.15),polar(a+pi/2),polar(a),rad*pi/(2*n),False)
  # Ceiling rosette and pendants
  tube(gold,[U*(ceiling-.13),U*(ceiling-.95)],.052)
  for j in range(9):
   a=j*tau/9
   end=U*(ceiling-1.07)+polar(a)*.76
   sweep(gold,lambda t:U*(ceiling-.94)+polar(a)*(.77*t)-U*.28*sin(t*pi*.85),.039,1,12)
   gem(light,end,(.117,.197,.117))
  gem(light,U*(ceiling-1.05),(.28,.41,.28))
  flush('ARCH_Balconies','LanternHall%d'%level)
 dome(U*14.56,4.16,2.516,'Crown')
 # A luminous rose window over the portal
 flower(V((0,8.29,6.62)),X,U,Z,1.19,glass,'7845c8')
 sweep(gold,lambda t:V((1.18*cos(t*tau),8.29+1.18*sin(t*tau),6.68)),.042,1,54,6,True)
 # Entry porch. Lifted central ridge springs from the outer piers
 for k in [-1,1]:
  p=V((k*2.83,1.28,9.45))
  column(p,4,.206)
  for j in range(2):
   sweep(gold,lambda t:p+U*(2.59+t*1.46)-X*k*(t**2*(1.54+j*.35)),.058,1,18)
  for j in range(15):
   def eave(t):
    return V((k*t*3.14,5.1+.96*(1-t)**2+.37*t**7+.54*(j/14)**2,10.53-j*.181-.34*t))
   sweep(roof,eave,.12,('262261','363481','483e93')[j%3],19,7)
  for j in range(12):
   u=j/11
   sweep(roof,lambda t:V((k*u*3.14,5.214+.96*(1-u)**2+.37*u**7+.54*t*t,10.53-t*2.53-.34*u)),.052,'5350aa',10)
  for dy,m in [(.1,gold),(-.05,stone),(-.17,gold)]:
   sweep(m,lambda t:V((k*t*3.17,5.1+.96*(1-t)**2+.37*t**7+dy,10.63-.34*t)),.067,1,22,7)
 arch(V((0,3.82,9.45)),X,Z,2.8,1.49,.162,stone)
 arch(V((0,3.82,9.45)),X,Z,2.76,1.4,.065,gold,.124)
 flower(V((0,5.495,10.73)),X,U,Z,.488,glass)
 flush('ARCH_MainPavilion','Portico')

