falls=[]
def shard(p,axis,r,color):
 d=axis.normalized();x=d.cross(X if abs(d.x)<.9 else Z).normalized();z=d.cross(x)
 def q(u,v):
  k=round(v*3);return p+axis*[0,.17,.76,1][k]+(x*sin(u*tau)+z*cos(u*tau))*r*[.8,1,.89,.032][k]
 grid(crystal,6,3,q,lambda u,v:col(color)*(.44+1.17*v),True,False,closed=True)
def landmass(center,r,h,hero=True):
 n=38 if hero else 17
 def profile(a):
  return 1+.06*sin(a*5+.31)+.061*cos(a*3)+.034*sin(11*a+1)
 def crag(p,rad,height,ringcount,drift,base):
  phase=rand(0,tau);factor=rand(.6,1.26)
  def surface(u,v):
   t=tau*u;f=(1-v)**.59*.9+.07
   return p+polar(t)*(f*rad*(profile(t)+rand(-.14,.12)))+U*height*(rand(-.08,.08)*min(1,.14+v*3)-v)+drift*v+X*(height*.04*sin(phase+v*7))
  grid(rock,ringcount,6,surface,lambda u,v:col(base)*rand(.66,1.11)*factor*(.62+.51*sin(v*pi)),True,False,closed=True)
 crag(center-U*(.816 if hero else .436),r*.98,h,n,V((-r*.098,0,r*.085)),'303154')
 for i in range(n):
  a=i*tau/n;d=polar(a);p=center+d*(r*.81*profile(a))-U*1.013
  height=h*rand(.31,.88)*(.84+.19*sin(a*3))
  crag(p,r*rand(.14,.213),height,8,d*rand(-r*.43,-r*.11),rng.choice(['485176','284b63','364064','473761']))
  if not hero:continue
  for j in range(5):
   q=p+d*r*.117+polar(a+pi/2)*rand(-1,1)-U*rand(.25,height*.47)
   crag(q,r*rand(.034,.087),height*rand(.26,.82),7,-d*rand(.32,2.91),rng.choice(['48577b','32405c','263b55','403560']))
  if i%3==0:
   q=p+d*r*.068-U*height*.47
   for j in range(9):
    axis=V((rand(-.56,.56),rand(-1.6,.48),rand(-.68,.72)))+d*.53
    shard(q+polar(tau*j/9)*.22,axis,rand(.094,.27),rng.choice(['8b6aff','9b54ec','bfaaff','426edc']))
   gem(pearl,q,.169,'b6afff',6,3)
def falling(p,d,w,H,tag):
 # 2.75 s flow cycle. Parameter is travel time, not distance.
 x=U.cross(d);D=2.75
 for i in range(12):
  center=rand(-.44,.44) if i else 0;width=rand(.043,.195) if i else .69
  s=rand(0,tau)
  def sheet(u,t):
   run=2.03*(1-exp(-3*t))+1.18*t+.13*sin(t*4+s)*t+.177*i/11
   drop=H*t*t
   f=w*(center+(.67+.21*sin(21*t+s)+.66*t*t)*width*(u-.5)+.087*sin(18*t+s)*t)
   return p+d*(run+.058*sin(11*u+s+t*6))+x*f-U*drop
  grid(water,9 if not i else 3,42,sheet,lambda u,t:V((.45+.42*sin(pi*u),t,(.14 if i else .81))),uv=lambda u,t:(u*width+center,t*sqrt(2*H/9.81)/D))
  if i==0:falls.append([list(sheet(.5,t)) for t in (0,.15,.48,.83)])
 for k in [-1,1]:
  for i in range(4):
   gem(rock,p+x*k*w*.45+d*(.29*i)-U*.19,(.37,.43,.45),'485778',8,4)
 for i in range(17):
  gem(water,p+x*w*rand(-.34,.34)+d*rand(.16,.68)-U*rand(.044,.23),rand(.053,.164),(.98,.01,.4),6,3)
 flush('WATER_Cascades',tag)
def landscape():
 landmass(V(),15.2,13.8)
 landmass(V((-5,0,14.7)),5.84,5.23,False)
 landmass(V((-35.5,2.2,-8)),4.21,5.56,False)
 for k in [-1,1]:landmass(V((13*k,0,3.6)),5.16,7.9,False)
 landmass(V((-9.9,0,43)),4.38,5.51,False)
 flush('LAND_FloatingIsland','Schist')
 for i,(p,d,w) in enumerate([(V((12.46,-.83,8.52)),polar(.976),1.95),(V((4.88,-1.34,14.09)),polar(.31),1.22),(V((-35.7,1.41,-3.89)),Z,.78),(V((-2.17,-.88,-14.91)),-Z,2.2),(V((17.3,-.82,5.84)),polar(1.1),.96)]):
  falling(p,d,w,rand(17,25),'Veil%d'%i)
 # Far landmarks in softer stone, perched spires and small gardens
 for i,(x,y,z,sz) in enumerate([(-93,14,-100,6.9),(-65,14,-143,6.3),(-75,2,-104,3.9),(102,0,-90,5.2),(55,3,40,8),(92,15,-70,15),(-96,2,31,13),(-6,16,142,13),(117,-2,25,18),(88,-8,-166,15),(-51,-8,76,9)]):
  p=V((x,y,z));landmass(p,sz,sz*1.54,False)
  disc(rock,p,sz*.919,.69,'585381',16)
  for k in range(26):
   q=p+polar(rand(0,tau))*rand(0,sz*.82);r=rand(.28,.74);h=rand(.8,sz*.46)
   lathe(rock,q,[(-.26,r),(h*.73,r*.69),(h*.84,r*1.16),(h*.92,r*.93),(h+1.91*r,.056)],'8984aa',7,False)
   gem(light,q+U*h*.66+Z*r,(.084,.19,.084),1,5,3)
  flush('LAND_Horizon','Oasis%02d'%i)

