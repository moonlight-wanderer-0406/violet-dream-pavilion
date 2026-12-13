def support():
 for side in [-1,1]:
  a=V((side*8.6,5.53,6.05));b=V((side*15,5.56,5.48));c=V((side*16.7,5.11,2.6));d=V((side*11,4.52,-1))
  for j,p in enumerate([a,b,c,d]):
   start=1.28 if j==0 else .8 if j==3 else 0
   column(V((p.x,start,p.z)),p.y-start,.248 if j==0 else .198)
   for k in range(8):
    v=polar(k*pi/4)
    petal(gold,p-U*.48,p+v*.65+U*.35,polar(k*pi/4+pi/2)*.167,-U*.3)
   gem(gold,p,(.428,.31,.428))
   gem(pearl,p+Z*.39,(.158,.24,.08),'9272ff')
  for j,(v,w) in enumerate([(a,b),(b,c),(c,d),(d,a)]):
   y=[1.44,1.04,1.28,1.2][j]
   for k in range(3):
    sweep([gold,stone,brass][k],lambda t:mix(v,w,.5-.5*cos(pi*t))+U*((y-.14*k)*sin(pi*t)-.43),[.071,.142,.065][k],1,28,8)
   for k in [-1,1]:
    sweep(gold,lambda t:mix(v,w,.5-k*(.5*t-.043*sin(t*tau)))+U*(y-.43-.76*t+.14*sin(t*tau)),.041,1,18)
  for j,end in enumerate([V((side*14.9,6.08,5.56)),V((side*16.75,7.67,(1.60-side*2.5))),V((side*12.69,6.19,5.87))]):
   start=[b,c,d][j]
   sweep(gold,lambda t:mix(start,end,t)+X*side*.38*sin(t*pi),lambda t:.221-.128*t,1,17,8)
  flush('HERO_WingSockets','Socket'+str(side))

