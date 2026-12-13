beds=[];lights=[];route={}
def seed(p,count,spread=.43,scale=1):
 beds.append((p,count,spread,scale))
def lantern(p,short=False):
 lathe(brass,p,[(0,.155),(.118,.15),(.185,.1),(.28,.091),(.78,.079),(.88,.118),(.98,.172),(1.07,.151),(1.12,.081),(1.29,.105),(1.37,.16)],1,10)
 for y,r in [(.15,.143),(.91,.144),(1.05,.164),(1.32,.137)]:ring(gold,p+U*y,r,.024,1,12,5)
 for k in range(6):
  a=tau*k/6;d=polar(a)
  sweep(gold,lambda t:p+U*(1.26+.674*t)+d*(.287*sin(pi*t)**1.36+.053),.024,1,14,5)
  petal(window,p+U*1.32,p+U*1.77+d*.154,polar(a+pi/2)*.103,d*.195,1,6,3)
 gem(light,p+U*1.58,(.183,.224,.183),1,12)
 gem(gold,p+U*1.98,(.066,.115,.066),1,8,4)
 lights.append(list(p+U*1.59))
def paving(p,r):
 for j in range(4):
  ring(gold,p+U*.012,r*(.97-j*.043),.014,1,56,5)
 for j in range(10):
  a=j*tau/10;d=polar(a);x=polar(a+pi/2)
  def loop(t):return p+r*(d*(.533+.326*cos(t*tau))+x*(.17*sin(t*tau)))+U*.026
  sweep(gold,loop,.018,1,21,5,True)
  petal(roof,p+d*r*.235+U*.017,p+d*r*.828+U*.017,x*.138*r,U*.007,lambda u,t:mix(col('61448a'),col('baa9ee'),t),6,4)
 flower(p+U*.036,X,Z,U,r*.648,roof,'7258bf')
def archunder(a,b,amount):
 for k in [1]:
  for m,r,h in [(stone,.159,0),(gold,.038,.17)]:
   sweep(m,lambda t:mix(a,b,.5-.5*cos(t*pi))+U*(amount*(sin(t*pi)-1)-h),r,1,18,6)
  p=a
  lathe(stone,p, [(-amount-.69,.067),(-amount-.44,.188),(-amount-.16,.161),(-.02,.215)],'bcb6df',9)
  gem(gold,p-U*(amount+.59),.131,1,7,4)
  for sign in [-1,1]:
   sweep(gold,lambda t:mix(a,b,.5+sign*(.5*t-.05*sin(t*tau)))+U*(amount*(cos(t*pi/2)-1)-.29*sin(t*pi)),.043,1,14,5)
def bridge(name,width,n,ramp):
 controls=[V((x,0,z)) for x,z in L[name]]
 end=.82 if not ramp else .926
 def pos(t):
  p=cr(controls,t);p.y=2.2*t*t*(3-2*t) if ramp else 0
  return p
 def side(t):return U.cross(pos(t+.001)-pos(t-.001)).normalized()
 def deck(t,x,h=0):return pos(t)+side(t)*x+U*h
 route[name]=[list(pos(t/120)) for t in range(121)]
 # Split at the masonry joints, place curbs and forged rails only until the island
 for j in range(n):
  a=j/n;b=(j+1)/n
  prism(stone,[deck(t,x,-.033) for t,x in [(a,width),(b,width),(b,-width),(a,-width)]],[deck(t,x,-.569) for t,x in [(a,width),(b,width),(b,-width),(a,-width)]],.54)
  for i in range(4):
   x=width*(i/2-1)+.008;l=x+width/2-.016
   corners=[deck(t,y) for t,y in [(a+.00022,x),(b-.00022,x),(b-.00022,l),(a+.00022,l)]]
   prism(stone,corners,[v-U*.056 for v in corners],rand(.68,1))
 if not ramp:
  for t in [.078,.227,.393,.552,.717]:paving(pos(t),1.21)
 for k in [-1,1]:
  w=width*k
  for h,th,m in [(-.52,.063,gold),(-.14,.076,stone),(.093,.102,stone),(.18,.034,brass),(1.027,.048,brass),(1.093,.036,gold)]:
   sweep(m,lambda t:deck(t*end,w,h),th,1,74,6)
  for j in range(5 if ramp else 6):
   runs=5 if ramp else 6
   a=j*end/runs;b=(j+1)*end/runs;p=deck(a,w);q=deck(b,w)
   archunder(p-U*.59,q-U*.59,2.27 if ramp else 1.75)
   lantern(p)
   if j==runs-1:lantern(q)
   for l in range(2):
    t=mix(a,b,.25+.5*l);center=deck(t,w)
    railmid(center,(deck(t+.001,w)-deck(t-.001,w)).normalized(),-k*side(t),(p-q).length/4,not ramp)
    if l==0:tube(brass,[deck((a+b)/2,w),deck((a+b)/2,w,1.05)],.044)
   if ramp or (k==-1 and j in [1,4]) or j>=4:
    seed(p+side(a)*k*.08,10,.32,1.17)
  for j in range(9):
   t=(.1+j)*end/9
   p=deck(t,w);q=deck(t,-w)
   sweep(stone,lambda f:mix(p,q,f)-U*(.56+.82*(2*f-1)**2),.123,.68,12)
 flush('BRIDGE_'+name,name.title())
def pot(p,scale=1):
 lathe(stone,p,[(a*scale,b*scale) for a,b in [(0,.37),(.13,.36),(.23,.21),(.37,.24),(.48,.44),(.69,.56),(.76,.58),(.83,.55)]],.95,18)
 for y,r in [(.15,.34),(.46,.427),(.77,.581)]:ring(gold,p+U*y*scale,r*scale,.027,1,20,5)
 for j in range(12):
  d=polar(j*tau/12)
  sweep(brass,lambda t:p+U*(.45+.32*t)*scale+d*(.415+.167*t**.66)*scale,.015,1,8,4)
 seed(p+U*(.77*scale),21,.46*scale,1.13*scale)
def landscaping():
 main=V();court=V((-5,.009,14.7));garden=V((-35.5,2.2,-8))
 islands=[(main,15.25,40),(court,5.95,14),(garden,4.2,12)]+[(V((x,.017,z)),r,14) for x,z,r in L['terraces']]
 def visible(p,i):
  for j,(c,r,n) in enumerate(islands):
   if j!=i and (p-c).length<r+.25:return False
  if i==1 and (p-V((-7.6,0,20))).length<2.98:return False
  if i==0 and (p-V((-15,0,-.6))).length<2.1:return False
  if i==2 and (p-V((-31.3,2.2,-8))).length<2:return False
  return True
 for i,(p,r,n) in enumerate(islands):
  disc(stone,p,r,.74,.84,n*4)
  for height,t,m in [(-.16,.071,gold),(-.57,.108,stone),(-.76,.058,gold)]:
   ring(m,p+U*height,r,t,1,n*4,6)
  for j in range(n):
   a=j*tau/n;d=polar(a);x=polar(a+pi/2)
   q=p+d*(r-.14);q2=p+polar(a+tau/n)*(r-.14)
   if not visible(q,i):continue
   if visible(q2,i):
    archunder(p+d*r-U*.79,p+polar(a+tau/n)*r-U*.79,rand(1.4,2.38))
    if i!=1:
     for h in [.16,1.04]:
      sweep(gold,lambda t:p+polar(a+t*tau/n)*(r-.14)+U*h,.049,1,7)
     ax=a+pi/n
     railmid(p+polar(ax)*(r-.22),polar(ax+pi/2),polar(ax),r*pi/n,False)
   if i!=1 and j%2:lantern(q)
   if i!=1 and not j%2:lathe(stone,q,[(0,.163),(.12,.17),(.24,.093),(.92,.102),(1.05,.16),(1.14,.14)],1,10)
   if i!=1 or j in [1,2,3,10,11,12]:
    for u in range(5):seed(q+x*rand(-1.2,1.2)-d*rand(.1,.84),rand(7,13),.47,rand(1.09,1.89))
   if i==1 and j in [1,2,3,4]:
    flower(q+d*.39-U*1.28,x,U,d,.38,glass)
  flush('LAND_Parterre','Terrace%d'%i)
 paving(court,4.125);paving(U*1.283,3.81);paving(garden,2.1)
 for k in [-1,1]:
  for x,z,y in [(3.6,9,1.28),(4.8,11.95,0),(7,6.89,1.28),(12.99,1.65,0)]:
   pot(V((x*k,y,z)),1.14)
  for j in range(13):
   p=polar(k*(.46+j*.17))*13.35
   if abs(p.z)<2:continue
   seed(p,25,.76,1.62)
  for j in range(7):
   p=V((k*(3.5+.24*j),max(0,1.28-j*.16),9.47+j*.39))
   seed(p,11,.35,1.1)
  for x,z,y in [(0,0,6.64),(0,0,11.08)]:
   rad=8.19 if y<9 else 5.67
   for j in range(12):
    a=k*(.235+j*.24)
    seed(polar(a)*rad+U*y,24,.35,1.51)
 for j in range(12):
  if not j%3:continue
  p=polar(j*tau/12)*8.57+U*1.28
  pot(p,.69)
 flush('PROP_Ornament','Urns')
 bridge('main',2.39,41,False);bridge('side',1.47,30,True)
 for j in range(8):
  a=j*tau/8;q=garden+polar(a+pi/8)*2.38;column(q,3.45,.168)
  arch(garden+polar(a)*2.21+U*2.36,polar(a+pi/2),polar(a),.923,1.03,.082,gold)
  if j not in (1,2,3):seed(q,11,.28,1.15)
 disc(stone,garden+U*3.52,2.84,.21)
 ring(gold,garden+U*3.47,2.85,.079)
 tube(gold,[garden+U*3.49,garden+U*2.72],.042);gem(light,garden+U*2.63,.228)
 flush('ARCH_Satellite','Gazebo')
 dome(garden+U*3.62,2.53,1.34,'Satellite')
 # Greenery around the landing at the near end, framing the path from either side
 disc(stone,V((-9.9,-.012,43)),4.45,.71)
 for j in range(24):
  a=j*tau/24
  if 3.02<a<4.38:continue
  p=V((-9.9,0,43))+polar(a)*3.93;seed(p,10,.48,1.39)
  if not j%4:pot(p)
 for j in range(7):
  q=V((-13.76+.15*j,0,37.23+.56*j))
  disc(stone,q+U*.44,.566,.69,.91,16)
  seed(q+U*.42,18,.51,1.88)
 flush('BRIDGE_main','Vestibule')

