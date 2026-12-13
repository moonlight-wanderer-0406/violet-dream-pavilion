def wings():
 for side in (-1,1):
  for small in (False,True):fan(side,small)
def fan(side,small):
 tag=('Left' if side<0 else 'Right')+('_Lower' if small else '_Upper')
 count=7 if small else 10
 root=V((side*8.6,5.53,6.05))
 rim=[(24.9,16.88),(25.04,16.28),(24.21,15.25),(23.52,14.1),(22.98,12.87),(22.4,11.78),(21.65,10.58),(20.72,9.55),(19.62,8.58),(18.26,7.96),(16.75,7.67)]
 if small:rim=[(14.66,7.29),(15,6.86),(15.01,6.36),(14.78,5.99),(14.34,5.73),(13.86,5.65),(13.26,5.83),(12.69,6.19)]
 rim=[V(a) for a in rim];a=V((8.6,5.53))
 def surface(u,v,d=0):
  q=cr(rim,v);wave=sin(pi*v*count)**2
  if abs(d)<.123*scale:q+=V((.10 if small else .22,-.09 if small else -.14))*wave
  b=V((8.94,8.97)).lerp(V((9.1,6.62)),v) if small else V((9.95,11.32)).lerp(V((9.75,7.53)),v)
  c=V((13.15,9.59)).lerp(V((10.96,6.95)),v) if small else V((19.02,17.64)).lerp(V((13.12,8.57)),v)
  t=sin(u*pi)
  x,y=bez(a,b,c,q,u)
  if small:z=6.05+t*(1.56+.71*v)-u*.56+v*u*.38
  if not small:z=6.05-(7.9+side*2.5)*u**1.6+3.45*v*u+1.52*t*(1+v)+.4*sin(v*pi)*u
  return V((x*side,y,z+d))
 def pt(u,v,d=0):return surface(u,v,d)-root
 # glazing follows the radial branching. Convex cross-ribs bow toward the root.
 levels=[.025,.4,.61,.79,.91,1] if small else [.021,.325,.565,.735,.858,.936,1]
 scale=.65 if small else 1
 def bend(u,v):
  return u-(.021+.026*sin(v*pi))*sin(pi*u)*abs(sin(pi*v*count))**.76+.056*sin(pi*u)*sin(8*v+u*2)
 for i in range(count):
  for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
   def param(x,y):
    v=(i+.009+.982*y)/count;u=bend(mix(lo+.0011,hi-.0011,x),v)
    return u,v
   def patch(x,y,face):
    u,v=param(x,y)
    return pt(u,v,face*(.022+.055*(1-u)+.024*sin(x*pi)*sin(y*pi)**2)*scale)
   colors=['2f4289','6bdcff','7550dc','9356dd','3765c5','14204b'] if not small else ['6846ab','98daff','926adc','5467c2','28366b']
   if j in [1,2,3] and i%4==0:colors[j]='7789e4'
   if j==len(levels)-3 and i>2:colors[j]=['b3cafa','9573df','a5d3fe'][i%3]
   c0=col(colors[j])*rand(.83,1.16)
   def hue(x,y):
    bright=sin(x*pi)*sin(y*pi)
    return mix(c0,col('f2e2ff'),bright**3* .17)*( .35+.72*sin(pi*y)+.17*x)
   for face in (-1,1):grid(wing,9,6,lambda x,y:patch(x,y,face),hue,uv=param)
   for end in [0,1]:
    grid(wing,9,1,lambda x,y:patch(x,end,2*y-1),c0*.46)
    grid(wing,6,1,lambda y,x:patch(end,y,2*x-1),c0*.46)
 flush('HERO_StainedGlass',tag,root)
 # Dominant spars and gilded lines on both faces
 for i in range(count+1):
  v=i/count
  heavy=i in [0,count]
  sweep(brass if heavy else gold,lambda t:pt(.015+.985*t,v),lambda t:scale*(.195-.105*t if heavy else .118-.072*t),1,43,9)
  for f in [-1,1]:
   sweep(gold if heavy or i%3==0 else pearl,lambda t:pt(.02+.98*t,v,f*scale*((.15 if heavy else .076)*(1-t)+(.072 if heavy else .024))),lambda t:scale*(.043-.027*t) if heavy else scale*(.022-.012*t),'fff2cf' if heavy else '403356',34,5)
  if i<count:
   for z in [-1,1]:
    for u in levels[1:-1]:
     sweep(gold if u>.81 else brass,lambda t:pt(bend(u,(i+t)/count),(i+t)/count,z*scale*(.091-.054*u)),scale*(.037 if u>.81 else .032),1,11,5)
    for u,l in [(.967,.021),(.894,.026)]:
     if small and u<.9:continue
     def jewel(t):
      w=.5+.43*sin(t*tau);v=(i+w)/count
      return pt(bend(u+l*cos(t*tau),v),v,z*.047*scale)
     sweep(pearl,jewel,.017*scale,'b6caff',15,5,True)
     gem(pearl,pt(bend(u,(i+.5)/count),(i+.5)/count,z*.052*scale),.069*scale,'c5f5ff',7,4)
    if not small:
     for u in [.41,.645]:
      sweep(pearl,lambda t:pt(bend(u-.066*cos(t*pi),(i+.95*t)/count),(i+.95*t)/count,z*(.078-.045*u)),.012,'8474bb',10,4)
  gem(gold,pt(1,v),(.084 if i%2 else .119)*scale,1,8,4)
 sweep(gold,lambda t:pt(1,t),.082*scale,1,140,9)
 for sign in [-1,1]:
  for s in [.992,.851]:
   sweep(pearl,lambda t:pt(bend(s,t),t,.054*sign*scale),.021*scale,'fff1bf',128,5)
  # Eye inlay and offset crescent
  uc,vc,du,dv=(.80,.48,.078,.157) if small else (.758,.221,.059,.096)
  def eye(t,r,offset=0,d=.15):
   return pt(uc+du*(r*cos(t*tau)+offset),vc+dv*r*sin(t*tau),d*sign*scale)
  for rad,color,offset,d in [(1,'483490',0,.13),(.76,'ffe6af',0,.154),(.61,'6169ce',-.13,.172),(.48,'363682',-.13,.19)]:
   grid(pearl,42,6,lambda x,y:eye(x,rad*(.009+.991*y),offset,d),lambda x,y:col(color)*(.87+.46*sin(x*tau)*y),True)
   sweep(gold,lambda t:eye(t,rad,offset,d+.004),.027*scale,1,44,6,True)
  gem(pearl,eye(.12,.19,0,.235),.081*scale,'fff2ec')
  if not small:
   for v in [.105,.74]:
    def leaf(t):
     u=.065+.485*(.5-.5*cos(t*tau))
     return pt(u,v+.093*sin(t*tau),sign*.123)
    sweep(gold,leaf,lambda t:.033+.025*sin(pi*t),1,42,6,True)
    for j in range(4):
     sweep(gold,lambda t:pt(.25+.067*j+.068*t,v+.064*sin(t*pi),sign*.114),.02,1,14,5)
 flush('HERO_WingFrames',tag+'Filigree',root)


