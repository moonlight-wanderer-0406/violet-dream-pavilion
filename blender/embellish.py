def enrich():
 # Extra carved returns and interior dressing
 for j in range(12):
  a=(j+.5)*tau/12;d=polar(a);x=polar(a+pi/2)
  p=d*5.2+U*4.04;b=polar(a+tau/12)*5.2+U*4.04
  for m,rh,th in [(stone,1.27,.115),(gold,1.15,.041)]:
   sweep(m,lambda t:mix(p,b,.5-.5*cos(t*pi))+U*rh*sin(pi*t),th,1,16)
  for k in [-1,1]:
   sweep(brass,lambda t:p+U*(t*1.19)+k*x*.75*t**2-d*.065,.035,1,14)
  gem(light,p+d*.194,(.076,.177,.081))
  if j%3:
   p=polar(tau*j/12)*7.32+U*1.28
   for k in [-1,1]:
    q=p+x*k*.69
    lathe(brass,q,[(0,.13),(.075,.13),(.13,.068),(.48,.055),(.52,.09)],1,8)
   prism(roof,[p+x*u+d*v+U*.59 for u,v in [(-1,-.26),(-1,.26),(1,.26),(1,-.26)]],[p+x*u+d*v+U*.52 for u,v in [(-1,-.26),(-1,.26),(1,.26),(1,-.26)]],'51447a')
 for r0,y,num in [(8.52,6.64,48),(6.02,11.08,36)]:
  for h in [-.052,-.39]:
   ring(gold,U*(y+h),r0+.03,.047,1,96)
  for j in range(num):
   d=polar(j*tau/num);x=U.cross(d)
   p=d*(r0+.07)+U*(y-.21)
   gem(gold,p,(.052,.117,.052),1,7,4)
   for k in [-1,1]:
    sweep(gold,lambda t:p+k*x*.52*t+U*.117*sin(t*pi*1.69),.022,1,9,5)
 for j in range(40):
  a=j*tau/40
  if min(abs(a-u*pi/2) for u in range(5))<.36:continue
  q=polar(a)*11.76+U*.48
  lathe(stone,q,[(0,.58),(.19,.63),(.326,.55)],.89,12)
  seed(q+U*.314,22,.46,1.24)
 for k in [-1,1]:
  for j in range(4):
   p=V((k*(3.34+.12*j),1.28-j*.32,9.13+.69*j))
   lathe(stone,p,[(0,.22),(.68,.186),(.78,.263)],1,12)
   gem(gold,p+U*.924,.126)
  for h,m,th in [(0,stone,.19),(.147,gold,.052),(-.18,gold,.043)]:
   sweep(m,lambda t:V((k*(3.32+.56*t*t),2.05-1.18*t+h,9.13+2.91*t)),th,1,26,8)
  for j in range(3):seed(V((k*(3.77+.23*j),.8-j*.23,10.51+.5*j)),15,.27,1.29)
 # Double scrolled glazing returns on the satellite bridge
 for j in range(1,5):
  p=V(route['side'][round(j*.926/5*120)])
  for k in [-1,1]:seed(p+Z*k*1.41,11,.36,1.02)
 flush('ARCH_Detail','Lotus')
def roots():
 # Small stone outcrops, crystal geodes and hanging prismatic talons on the exposed ledges.
 for center,r,depth in [(V(),15.03,8.82),(V((-5,0,14.7)),5.71,4.21),(V((13,0,3.6)),5.04,5.26),(V((-35.5,2.2,-8)),4.03,4.14)]:
  for j in range(int(2.9*r)):
   a=j*tau/int(2.9*r);d=polar(a);x=polar(a+pi/2)
   q=center+d*(r-.84)-U*.76;length=depth*rand(.37,.93)
   for k in range(3):
    sz=rand(.44,1.15)
    def rockwall(u,v):
     h=length*(1-.22*k);rad=sz*(1.24-.37*v-.78*v**3)*rand(.74,1.11)
     return q+x*(k-1)*.71-U*(v*h+rand(-.1,.14))+polar(tau*u)*rad-d*v*v*h*.21
    grid(rock,8,8,rockwall,lambda u,v:mix(col('32466b'),col('284c50'),rand(0,1))*rand(.6,1.4),True,False,closed=True)
   if j%2:continue
   p=q+d*.45-U*length*.56
   tube(rock,[p-d*1.66+U*.56,p-d*.25,p+d*.06],lambda t:.81-.57*t,'354464',7)
   for k in range(8):
    v=d*rand(.15,.7)+x*rand(-.53,.53)+U*rand(-1.23,.27)
    shard(p+x*rand(-.27,.27),v,rand(.068,.176),rng.choice(['a273fa','7e56fd','748cff']))
   gem(glass,p,.117,'ed9bff',7,3)
 flush('LAND_Crystals','Geodes')

def arbor():
 # The left edge of the starting garden is a growing trellis, anchored in its planter.
 p=V((-14.27,-.03,41.62));disc(stone,p+U*.51,.64,.85,.94,16)
 column(p,5.85,.185);gem(gold,p+U*5.91,.25)
 for j in range(4):
  c=p+U*5.69
  end=c+V((2.16+.51*j,1.14+j*.255,.76+j*.29))
  sweep(brass,lambda t:mix(c,end,t)+V((-.19*sin(t*pi),.27*sin(t*pi),.21*sin(t*pi))),lambda t:.125-.106*t,1,23,7)
  for i in range(9):
   t=.081+.084*i
   q=mix(c,end,t)+V((-.19*sin(t*pi),.27*sin(t*pi),.21*sin(t*pi)))
   for k in (-1,1):
    d=polar(rand(0,tau));start=q+d*.15-U*(.06+.16*(j==1))
    tube(flora,[q,start],.015,'354147',4)
    for z in range(3):
     v=polar(rand(0,tau))
     petal(flora,start,start-U*rand(.17,.44)+v*.26,U.cross(v)*.159,v*.106,'31504b',6,4)
    if not (i+j)%3 and k>0:flower(start,X,U,Z,.129,flora,'885cf3',False)
 for j in range(7):
  a=j*tau/7
  sweep(flora,lambda t:p+U*(5.66*t)+polar(a+t*5)*(.33+.08*cos(t*9)),.03,'374043',27,4)
 flush('FLORA_Bower','Pergola')
def lace():
 for k in [-1,1]:
  # Inner wing gallery with a radiating fan tracery
  a=V((k*8.6,5.43,6.05));b=V((k*15,5.49,5.48))
  for j in range(4):
   def arc(t):return mix(a,b,.5-.5*cos(t*pi))+U*((1.17-j*.124)*sin(t*pi)-.47)
   sweep(gold,arc,.046,1,24)
  for j in range(12):
   t=j/12
   sweep(brass,lambda u:mix(a,b,.5-.5*cos((t+u/12)*pi))+U*((.82+.33*sin(u*pi))*sin((t+u/12)*pi)-.48),.034,1,10,5)
  p=V((k*15.75,0,4.05));seed(p,25,.55,1.05)
 for i in range(15):
  q=V((-9.92+rand(-.46,.1),0,41.8))+V((rand(-2,-1.1),0,rand(.15,1.12)))
  seed(q,5,.33,1.67)
 flush('HERO_WingSockets','Curls')

