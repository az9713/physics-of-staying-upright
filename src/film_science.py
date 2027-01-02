"""Film 2, 'The physics of staying upright'. Reuses the character and physics of film_general.py
and adds a small equation typesetter. Same usage as film_general.py."""
import film_general as F0
from film_general import *
mtf=skia.Typeface.MakeFromFile(os.environ.get('MATH_FONT','/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf'))
GOLD=0xFF9A6A00; TEAL=0xFF00857A; CRIM=0xFFC2185B; SIG=0xFF8B4A2B; LINE=0xFFCDBFA4; PANEL=0xFFFFFBF3
SYM={'x':CG,'v':CG,'ξ':CAP,'p':COP,'b':GOLD,'τ':TEAL,'T':CRIM,'t':CRIM,'σ':SIG}
# ---- small equation typesetter ----
def group(s,i):
    d=0
    for j in range(i,len(s)):
        d+=(s[j]=='{')-(s[j]=='}')
        if d==0: return s[i+1:j],j+1
def parse(s):
    out=[];i=0
    while i<len(s):
        ch=s[i]
        if ch in '^_': g,i=group(s,i+1); out.append((ch,parse(g)))
        elif ch=='\\':
            k=s[i+1]; g,i=group(s,i+2)
            if k=='f': h,i=group(s,i); out.append(('f',parse(g),parse(h)))
            elif k=='m': out.append(('m',g))
            else: out.append((k,parse(g)))
        else: out.append(('c',ch)); i+=1
    return out
def gl(ch):
    o=ord(ch)
    if ch=='h': return '\u210e'
    if 'a'<=ch<='z': return chr(0x1D44E+o-97)
    if 'A'<=ch<='Z': return chr(0x1D434+o-65)
    if 'α'<=ch<='ω': return chr(0x1D6FC+o-0x3b1)
    return ch
def tw(s,size,t=mtf): return skia.Font(t,size).measureText(s)
def draw(c,nodes,x,y,z,a,col=None):
    """draws (if c) and returns width"""
    x0=x; i=0
    while i<len(nodes):
        n=nodes[i]; k=n[0]
        if k=='c':
            ch=n[1]
            if ch==' ': x+=z*.14
            else:
                op=ch in '=+·≈<>×÷∝' or (ch=='−' and i>0)
                if op: x+=z*.2
                g=gl(ch)
                if c: ft=skia.Font(mtf,z); ft.setSubpixel(True); c.drawString(g,x,y,ft,P(col or (INK if ch=='t' and not(i+1<len(nodes) and nodes[i+1][0]=='_') else SYM.get(ch,INK)),a=a))
                x+=tw(g,z)+(z*.2 if op else z*.02)
        elif k in '^_':
            dy=-z*.4 if k=='^' else z*.18; wd=draw(c,n[1],x,y+dy,z*.66,a,col or (INK if k=='_' else None))
            if i+1<len(nodes) and nodes[i+1][0] in '^_' : 
                m=nodes[i+1]; wd=max(wd,draw(c,m[1],x,y+(-z*.4 if m[0]=='^' else z*.18),z*.66,a,col)); i+=1
            x+=wd+z*.04
        elif k=='f':
            x+=z*.06; q=z*.78; A=draw(None,n[1],0,0,q,a); Bw=draw(None,n[2],0,0,q,a); wd=max(A,Bw)+z*.16
            draw(c,n[1],x+(wd-A)/2,y-z*.42,q,a,col); draw(c,n[2],x+(wd-Bw)/2,y+z*.5,q,a,col)
            if c: line(c,[(x,y-z*.25),(x+wd,y-z*.25)],INK,z*.045,a)
            x+=wd+z*.08
        elif k=='r':
            wd=draw(None,n[1],0,0,z,a); 
            if c: line(c,[(x+z*.04,y-z*.2),(x+z*.14,y-z*.25),(x+z*.26,y+z*.5),(x+z*.42,y-z*1.12),(x+z*.5+wd,y-z*1.12)],INK,z*.05,a)
            draw(c,n[1],x+z*.46,y,z,a,col); x+=wd+z*.56
        elif k in 'dD':
            wd=draw(c,n[1],x,y,z,a,col); ch=n[1][0][1]; cl=SYM.get(ch,INK); top=y-z*(.62 if ch!='ξ' else .86)
            if c:
                for o in ((0,) if k=='d' else (-.11,.11)): c.drawCircle(x+wd*.55+o*z,top,z*.05,P(cl,a=a))
            x+=wd
        elif k=='m':
            if c: text(c,n[1],x,y,z*.72,INK,'m',a=a)
            x+=tw(n[1],z*.72,tf['m'])
        i+=1
    return x-x0
def eq(c,s,x,y,z=64,a=1,box=False,al='l'):
    if a<=0: return 0
    n=parse(s); wd=draw(None,n,0,0,z,a)
    if al=='c': x-=wd/2
    if box:
        frac='\\f' in s or '\\r' in s; r=skia.Rect.MakeLTRB(x-26,y-z*(1.3 if frac else 1.12),x+wd+26,y+z*(.85 if frac else .5)); c.drawRoundRect(r,18,18,P(0xFFEDE7FF,a=a)); c.drawRoundRect(r,18,18,P(CAP,4,a))
    draw(c,n,x,y,z,a); return wd
def note(c,s,x,y,a,size=35,col=MUTE): 
    if a>0: text(c,s,x,y,size,col,'m',a=a)
def ghost(c,fn,a):
    c.saveLayerAlpha(None,int(255*a)); r=fn(); c.restore(); return r
def pend(c,X,x,a=1,Hc=342):
    th=math.asin(x/Hc) if abs(x)<Hc else 1.2; cx,cy=X+x,AY-Hc*math.cos(th); line(c,[(X,G),(cx,cy)],INK,8,a); c.drawCircle(cx,cy,34,P(0xFFFFFFFF,a=a)); c.drawCircle(cx,cy,29,P(CG,a=a)); return cx,cy
def dim(c,x0,x1,y,s,col,a,z=46,dy=None):
    if a<=0 or abs(x1-x0)<3: return
    line(c,[(x0,y),(x1,y)],col,5,a)
    for q in(x0,x1): line(c,[(q,y-10),(q,y+10)],col,5,a)
    eq(c,s,(x0+x1)/2,y+(dy or 48),z,a,al='c')
def axes(c,r,xl,yl,a):
    line(c,[(r[0],r[1]),(r[0],r[3]),(r[2],r[3])],INK,4,a); text(c,xl,r[2],r[3]+48,32,MUTE,'m','r',a); text(c,yl,r[0]+4,r[1]-20,32,MUTE,'m',a=a)
# ---- scenes ----
def title(c,t):
    old=F0.text; F0.text=lambda *k,**q:0
    try: F0.s_title(c,t)
    finally: F0.text=old
    a=ramp(t,.6,1.3)
    text(c,'The physics of',1010,410,100,INK,'b',a=a); text(c,'staying upright',1010,522,100,INK,'b',a=a); text(c,'From nerve and muscle to fall risk',1014,604,44,MUTE,'m',a=ramp(t,1.3,2))
def s_pend(c,t):
    bg(c); X=420; x=95*ramp(t,2.2,4); g=ramp(t,3.2,4.6)
    ghost(c,lambda:stand(c,X,x,t=t),lerp(1,.25,g)); p=18
    if g>0:
        cx,cy=pend(c,X,x,g); eq(c,'m',cx+46,cy+4,58,ramp(t,5,5.5))
        a=ramp(t,7,7.5); line(c,[(X-75,cy),(X-75,G)],INK,5,a); [line(c,[(X-87,q),(X-63,q)],INK,5,a) for q in(cy,G)]; eq(c,'h',X-132,(cy+G)/2+16,58,a)
        a=ramp(t,9,9.5); line(c,[(cx,cy+34),(cx,G)],CG,4,a,(12,10)); dim(c,X,cx,G+24,'x',CG,a)
        a=ramp(t,11,11.5); arrow(c,cx+40,cy-50,cx+150,cy-50,CG,9,a); eq(c,'v',cx+168,cy-38,58,a)
    for i,(t0,s,d) in enumerate(((5,'m','mass, as one point at the center of gravity (CG)'),(7,'h','height of the CG, about 1 meter'),(9,'x','position of the CG, measured forward from the ankle'),(11,'v','velocity of the CG: how fast x is changing'))):
        a=ramp(t,t0,t0+.5); y=300+i*112; eq(c,s,900,y,72,a); note(c,d,985,y-4,a,35,INK)
    card(c,'The model','Your body as an upside-down pendulum',INK,ramp(t,.4,.9))
    caps(c,t,[(1,4.6,'Seen from the side, a standing body can tip like a pole.'),(4.9,13.5,'So shrink all its weight to one point, on a stiff leg.')])
def s_ruler(c,t):
    bg(c); X=330; x=8; p=3+7*ramp(t,16.5,18.5); u=8.5
    ghost(c,lambda:stand(c,X,x*u,t=t),.4); cx,cy=pend(c,X,x*u)
    a=ramp(t,5,5.5); line(c,[(cx,cy+34),(cx,G)],CG,4,a,(12,10)); tri(c,X+p*u,.9,ramp(t,8.7,9.2))
    a=ramp(t,20.4,20.9); sg=1 if x>p else -1; arrow(c,cx+sg*40,cy,cx+sg*(40+55+12*abs(x-p)),cy,CAP,13,a)
    line(c,[(X+120,G-30),(760,700)],LINE,4,1,(10,12))
    O,Z,gy=960,46,500; XX=lambda q:O+q*Z
    R=skia.Rect.MakeLTRB(760,236,1810,850); rr=skia.RRect.MakeRectXY(R,34,34); c.save(); c.clipRRect(rr,True); c.drawRRect(rr,P(PANEL)); c.drawRect(skia.Rect.MakeLTRB(760,gy,1810,850),P(0xFFF1E8D6))
    k=Z/u; c.save(); c.translate(O,gy-22*k); c.scale(k,k); line(c,[(0,-8),(8,-60)],PANT,42); shoe(c,0,0,0,SHOE); c.restore()
    a=ramp(t,1.2,1.8); yr=gy+92; line(c,[(XX(-3),yr),(XX(16),yr)],INK,5,a)
    for q in range(-2,17):
        big=q%5==0; line(c,[(XX(q),yr-(18 if big else 9)),(XX(q),yr)],INK,4 if big else 2.5,a)
        if big and q>=0: text(c,str(q)+(' cm' if q==15 else ''),XX(q),yr+40,34,INK,'m','c',a)
    line(c,[(XX(0),gy-40),(XX(0),yr)],INK,4,a,(8,8)); text(c,'ankle = 0',XX(0)-16,gy+46,32,INK,'m','r',a)
    a=ramp(t,5,5.5); line(c,[(XX(x),270),(XX(x),yr)],CG,6,a,(16,12)); text(c,'below the CG',XX(x)+20,300,34,CG,'m',a=a); c.drawCircle(XX(x),yr,12,P(CG,a=a))
    a=ramp(t,8.7,9.2); tri(c,XX(p),.95,a,gy-2); c.drawCircle(XX(p),yr,12,P(COP,a=a))
    def row(y,s0,x0,x1,col,a,val):
        if a<=0: return
        eq(c,s0,O-34-draw(None,parse(s0),0,0,56,1),y+16,56,a)
        if abs(x1-x0)>.25: arrow(c,XX(x0),y,XX(x1),y,col,9,a)
        line(c,[(XX(x0),y-13),(XX(x0),y+13)],col,5,a); text(c,val,1620,y+14,42,col,'b',a=a)
    f=lambda q:('−' if round(q)<0 else '')+str(abs(round(q)))+' cm'
    row(678,'x',0,x,CG,ramp(t,5.4,5.9),f(x)); row(738,'p',0,p,COP,ramp(t,9.1,9.6),f(p)); row(798,'x − p',p,x,CAP,ramp(t,12.4,12.9),f(x-p))
    c.restore(); c.drawRRect(rr,P(LINE,5))
    card(c,'Two positions, one ruler','x and p are both measured forward from the ankle',INK,ramp(t,.3,.8))
    caps(c,t,[(1,4.7,'Lay a ruler on the floor, with zero at the ankle.'),(5,8.4,'x is the mark directly below your center of gravity.'),(8.7,12.1,'p is the mark where the ground’s push is centered.'),(12.4,16.1,'x − p is the gap between them: 8 − 3 = 5 cm.'),(16.4,20,'Press with your toes. p slides past x, and the gap turns negative.'),(20.3,25,'Positive gap: you tip forward. Negative gap: you are pushed back.')])
def s_force(c,t):
    bg(c); X=400; x=140; p=50; ghost(c,lambda:stand(c,X,x,t=t),.22); th=math.asin(x/342); cx,cy=X+x,AY-342*math.cos(th); bx=X+p
    line(c,[(X,G),(cx,cy)],INK,6,.35)
    a=ramp(t,2.2,2.8); line(c,[(bx,G),(cx,cy)],COP,6,a,(14,12)); dx,dy=cx-bx,cy-G; d=math.hypot(dx,dy); K=205; ex,ey=cx+dx/d*K,cy+dy/d*K
    c.drawCircle(cx,cy,34,P(0xFFFFFFFF)); c.drawCircle(cx,cy,29,P(CG))
    a1=ramp(t,1,1.5); arrow(c,cx,cy,cx,cy+185,INK,12,a1); eq(c,'mg',cx+24,cy+118,54,a1)
    arrow(c,cx,cy,ex,ey,COP,13,a); note(c,'ground force',ex+92,ey+2,a,35,COP); tri(c,bx,.5,a)
    a=ramp(t,7,7.6); line(c,[(cx,cy),(cx,ey),(ex,ey)],COP,5,ramp(t,3.2,3.7),(10,10)); line(c,[(cx,cy),(cx,G)],MUTE,4,a,(12,10)); dim(c,bx,cx,G+62,' ',CAP,a); eq(c,'x − p',cx+18,G+76,46,a); eq(c,'h',cx+20,G-60,54,a)
    eq(c,'F_{y}',cx-64,(cy+ey)/2+10,44,ramp(t,3.2,3.7)); eq(c,'F_{x}',cx-4,ey-18,44,ramp(t,3.2,3.7))
    text(c,'p',bx+34,G+40,40,COP,'m','c',ramp(t,2.2,2.8)); line(c,[(X,G),(X,G+18)],INK,4,a); text(c,'ankle = 0',X-14,G+46,29,INK,'m','r',a)
    a=ramp(t,11,11.6); arrow(c,cx+36,cy,cx+141,cy,CAP,13,a); note(c,'net push',cx+155,cy+12,a,35,CAP)
    R=930
    def df(t0,y,sy,d): a=ramp(t,t0,t0+.5); wd=eq(c,sy,R,y,50,a); note(c,d,R+wd+18,y-3,a,34,INK)
    df(1,252,'mg','your weight: mass × gravity, g = 9.8 m/s²')
    df(3.2,316,'F_{y}, F_{x}','upward and sideways parts of the ground force')
    a=ramp(t,5,5.5); note(c,'The ground holds you up:',R,392,a); eq(c,'F_{y} = mg',R+445,396,54,a)
    a=ramp(t,7,7.5); note(c,'It points from p to the CG, so the slopes match:',R,458,a); eq(c,r'\f{F_{x}}{F_{y}} = \f{x − p}{h}',R+26,536,54,a)
    a=ramp(t,11,11.5); wd=eq(c,r'\D{x}',R,622,50,a); note(c,'= acceleration of x. Force = mass × acceleration:',R+wd+18,619,a,33,INK)
    eq(c,r'm\D{x} = F_{x} = mg\f{x − p}{h}',R+26,684,52,ramp(t,12.2,12.7))
    a=ramp(t,15,15.5); eq(c,r'ω = \r{\f{g}{h}}',R+520,790,52,a); note(c,'“omega”, the',R+720,772,a,33,INK); note(c,'tipping rate',R+720,812,a,33,INK)
    eq(c,r'\D{x} = ω^{2}(x − p)',R+26,802,60,ramp(t,17.5,18.1),True)
    card(c,'Why the gap tips you over','Two forces, slightly out of line',INK,ramp(t,.3,.8))
    caps(c,t,[(.8,6.7,'Gravity pulls down. The ground pushes back, from p toward the CG.'),(7,10.7,'If x is ahead of p, the two forces do not cancel.'),(11,14.7,'What is left over speeds you up in the direction of the gap.'),(15,17.3,'Group gravity and height into one number, ω.'),(17.6,24,'For a 1 meter CG height, ω is about 3.1 per second.')])
def plot(c,r,f,x1,ymax,u,col,a=1,wd=7,dash=None,x0=0):
    n=max(2,int(90*max(0,u-x0)/x1)); pts=[(r[0]+(x0+(u-x0)*i/n)/x1*(r[2]-r[0]), r[3]-max(-.1,min(1.02,f(x0+(u-x0)*i/n)/ymax))*(r[3]-r[1])) for i in range(n+1)]
    if u>x0: line(c,pts,col,wd,a,dash); return pts[-1]
def s_grow(c,t):
    bg(c); X=420; u=.62*max(0,min(1,(t-3)/9)); x=27*math.exp(w*u); ghost(c,lambda:stand(c,X,x,1 if u>.15 else 0,t),.35); cx,cy=pend(c,X,x); tri(c,X,.9); eq(c,'p = 0',X-190,G+52,46); text(c,'pressure at the ankle',X-350,G+92,29,COP,'m'); line(c,[(cx,cy+30),(cx,G)],CG,4,1,(12,10)); dim(c,X,cx,G-30,' ',CG,1); eq(c,'x',cx+20,G-20,50)
    r=(980,370,1740,790); axes(c,r,'time (s)','size of the lean x, compared with the start',ramp(t,1.5,2)); eq(c,r'x(t) ∝ e^{ωt}'.replace('t)','t)'),980,300,62,ramp(t,1.5,2))
    for k in(.2,.4,.6): text(c,f'{k:.1f}',r[0]+k/.62*760,r[3]+44,30,MUTE,'m','c',ramp(t,1.5,2)) if k<.6 else None
    e=plot(c,r,lambda s:math.exp(w*s),.62,7,u,CG)
    for k,l in((.221,'2× in 0.22 s'),(.5,'4.8× in 0.5 s')):
        if u>=k:
            px,py=r[0]+k/.62*760,r[3]-math.exp(w*k)/7*420; a=ramp(u,k,k+.03); c.drawCircle(px,py,13,P(INK,a=a)); text(c,l,px-22,py-14,38,INK,'m','r',a)
    if e: c.drawCircle(*e,15,P(CG))
    card(c,'Exponential growth','What happens if nothing corrects you',CG,ramp(t,.3,.8))
    caps(c,t,[(1,4.8,'Leaning pushes you over, which makes you lean more.'),(5.1,9.3,'That feedback doubles the lean about every 0.22 seconds.'),(9.6,14,'So every millisecond of delay costs more than the last.')])
def s_xi(c,t):
    bg(c); X=400; u=.22*ramp(t,1.4,4) if t<17 else .22+.17*ramp(t,17,20.5); x,q,_=at(S1,u); ghost(c,lambda:stand(c,X,x,1,t),.35); cx,cy=pend(c,X,x); wind(c,X,t-1)
    if t>1.4:
        gp=q-x; line(c,[(cx,cy+30),(cx,G)],CG,4,1,(12,10)); arrow(c,cx+36,cy,cx+36+gp*1.3,cy,CG,11); eq(c,'v',cx+52+gp*1.3,cy+14,54); a=ramp(t,4.4,5)
        dim(c,X,cx,G+34,'x',CG,a,44); dim(c,cx,X+q,G+34,' ',CG,a); eq(c,'v/ω',cx+18,G+82,42,a); ring(c,X+q,1.25,a)
        if t>16.5: tri(c,X,.9,ramp(t,16.5,17)) if t<1 else arrow(c,X+q+34,G-4,X+q+34+120*ramp(t,16.8,18),G-4,CAP,12)
    R=960
    a=ramp(t,4.4,5); eq(c,r'ξ = x + \f{v}{ω}',R+26,330,76,a,True); note(c,'where you are, plus where your speed takes you',R,440,a)
    a=ramp(t,8.4,8.9); note(c,'v/ω really is a distance:',R,540,a,36,INK); note(c,'(meters per second) ÷ (1 per second) = meters',R,592,a,36,INK)
    note(c,'Standing still, v = 0, so ξ is simply x.',R,680,ramp(t,11.2,11.7),36,INK)
    card(c,'Capture point, ξ (“ksi”)','Put your foot pressure here and you come to rest',CAP,ramp(t,4.4,5))
    caps(c,t,[(.8,4.1,'Position alone cannot tell you if you will fall. Speed counts too.'),(4.5,8.3,'The capture point adds them together.'),(8.6,14,'The faster you move, the farther ahead it sits.')])
def s_deriv(c,t):
    bg(c); X=360; u=.22+.17*ramp(t,26.5,30); x,q,_=at(S1,u); ghost(c,lambda:stand(c,X,x,1,t),.35); cx,cy=pend(c,X,x); gp=q-x
    line(c,[(cx,cy+30),(cx,G)],CG,4,1,(12,10)); arrow(c,cx+36,cy,cx+36+gp*1.3,cy,CG,11); eq(c,'v',cx+52+gp*1.3,cy+14,54)
    m=ramp(t,15.5,17); dim(c,X,cx,G+34,' ',CG,1-m); dim(c,cx,X+q,G+34,' ',CG,1-m); eq(c,'x',X+x/2,G+80,42,1-m,al='c'); eq(c,'v/ω',cx+12,G+80,42,1-m); dim(c,X,X+q,G+34,'ξ',CAP,m,46); ring(c,X+q,1.25)
    if t>26.3: arrow(c,X+q+34,G-4,X+q+154,G-4,CAP,12,ramp(t,26.3,27.2))
    R=800; z=54
    def step(t0,y,n,d,e,**k):
        a=ramp(t,t0,t0+.5); text(c,n,R,y,38,CAP,'b',a=a); note(c,d,R+44,y,a,35,INK); return a
    step(1,258,'1','Start from the definition',0); eq(c,r'ξ = x + \f{v}{ω}',1400,262,z,ramp(t,1,1.5))
    step(4,366,'2','Take the rate of change of each part',0); a=ramp(t,4.6,5.1); eq(c,r'\d{ξ} = v + \f{\D{x}}{ω}',R+44,446,z,a); note(c,'x changes at rate v; v changes at rate ẍ'.replace('ẍ','x with two dots') if False else 'x changes at rate v, and v at the acceleration',R+400,440,a,32)
    step(8.6,540,'3','Put in the pendulum equation for that acceleration',0); eq(c,r'\d{ξ} = v + ω(x − p)',R+44,604,z,ramp(t,9.4,9.9))
    step(12.4,690,'4','Pull ω outside. Dividing v by ω gives v/ω',0); a=ramp(t,13.2,13.7)
    w1=draw(None,parse(r'\d{ξ} = ω('),0,0,z,1); w2=draw(None,parse(r'x + \f{v}{ω}'),0,0,z,1); x1=R+44+w1; h=ramp(t,15.5,16)
    c.drawRoundRect(skia.Rect.MakeLTRB(x1-6,716,x1+w2+4,818),12,12,P(0xFFDAD2FA,a=h)); eq(c,r'\d{ξ} = ω(x + \f{v}{ω} − p)',R+44,774,z,a); text(c,'this is ξ',x1+w2/2,846,32,CAP,'b','c',h)
    eq(c,r'\d{ξ} = ω(ξ − p)',1420,776,60,ramp(t,18.6,19.2),True)
    card(c,'How ξ moves','Where does v go?',CAP,ramp(t,.3,.8))
    caps(c,t,[(1,8.3,'A dot over a symbol means its rate of change.'),(8.6,15.2,'So far, v is still there on its own.'),(15.5,18.3,'But x plus v/ω is exactly what we named ξ.'),(18.6,22.2,'v is not zero, and it did not cancel. It is packed inside ξ.'),(22.5,26,'You can always unpack it: v = ω(ξ − x).'),(26.3,31,'ξ runs away from p, and a wider gap makes it run faster.')])
def s_ankle(c,t):
    bg(c); X=330; u=max(0,min(.95,(t-2)/16)); x,q,p=at(S2,u); stand(c,X,x,1 if .05<u<.5 else 0,t); wind(c,X,t-1.6)
    c.save(); c.restore(); R1=skia.Rect.MakeXYWH(560,500,420,310)
    def z(k): stand(k,X,x,0,t); edges(k,X,.7); tri(k,X+p,.62); ring(k,X+q,.62,ramp(t,1.9,2.3))
    line(c,[(X+100,G-40),(560,700)],LINE,4,1,(10,12)); inset(c,z,R1,X+20,G-4,2.4); eq(c,r'\d{ξ} = ω(ξ − p)',560,440,58)
    r=(1120,300,1780,760); axes(c,r,'time after push (s)','position ahead of ankle',1); yb=r[3]-B/100*460; line(c,[(r[0],yb),(r[2],yb)],GOLD,5,1,(16,12)); eq(c,'b',r[2]+14,yb+16,56); text(c,'b = toe edge, the farthest p can go',r[2],yb-16,32,GOLD,'m','r')
    for k in(.2,.4,.6,.8): text(c,f'{k:.1f}',r[0]+k/.95*660,r[3]+42,30,MUTE,'m','c') if k<.4 else None
    for idx,col,s in((2,COP,'p'),(1,CAP,'ξ')):
        e=plot(c,r,lambda s_,i=idx:at(S2,s_)[i],.95,100,u,col)
        if e: c.drawCircle(*e,13,P(col)); eq(c,s,e[0]+(20 if idx==1 else 22),e[1]+(40 if idx==1 and u>.3 else -12 if idx==2 else 0),54) if t>2.4 else None
    card(c,'First defense: the ankle','Slide the pressure ahead of the capture point',COP,ramp(t,.3,.8))
    caps(c,t,[(1,4.2,'After a small push, ξ jumps ahead and keeps moving.'),(4.5,7,'While p is behind ξ, the fall grows.'),(7.3,12.3,'Once p is ahead, the same equation pulls ξ back.'),(12.6,18,'But p stops at the toe edge, b. Beyond b, ankles cannot win.')])
def route(c,X,x,k,t):
    th=math.asin(x/338); px,py=X+302*math.sin(th),AY-302*math.cos(th); hx,hy=px+math.sin(th)*260,py-math.cos(th)*260; rt=[(lerp(X,px,.2),lerp(AY,py,.2)),(px,py),(hx,hy),(px,py),(lerp(X,px,.2),lerp(AY,py,.2))]; seg=[240,260,260,240]
    def pos(d):
        i=0
        while i<3 and d>seg[i]: d-=seg[i]; i+=1
        f=max(0,min(1,d/seg[i])); return lerp(rt[i][0],rt[i+1][0],f),lerp(rt[i][1],rt[i+1][1],f)
    line(c,rt[:3],0xFFFFFFFF,7,.8)
    if 0<k<1:
        for j in range(12): c.drawCircle(*pos(max(0,k*1000-j*9)),18-j*1.2,P(0xFF00A08F,a=1-j/12))
        c.drawCircle(*pos(k*1000),9,P(0xFFFFFFFF))
    if k>=1: c.drawCircle(*rt[0],44+5*math.sin(t*9),P(0xFF00A08F,8))
def s_tau(c,t):
    bg(c); X=400; u=.15*max(0,min(1,(t-3)/11.5)); x=60*math.sinh(w*u); q=60*math.exp(w*u); stand(c,X,x,1 if t>3 else 0,t); wind(c,X,t-2.5)
    kk=0.02 if t<5.8 else lerp(.02,.5,ramp(t,5.8,8.2)) if t<8.6 else .5 if t<10.8 else lerp(.5,1,ramp(t,10.8,13.2)); route(c,X,x,kk if t>3 else 0,t)
    if t>3: ring(c,X+q,1.25); tri(c,X,.9); eq(c,'ξ_{0}' if u<.02 else 'ξ',X+q+34,G+50,48)
    for i,(t0,h,s) in enumerate(((3.2,'Sense','Stretch sensors in muscle, hair cells in the inner ear'),(5.8,'Conduct','Fast, myelinated nerve fibers carry it up'),(8.4,'Decide','Brainstem and cortex choose a response'),(10.8,'Return','Motor neurons carry the order to the calf'))):
        a=ramp(t,t0,t0+.4); y=285+i*108; on=t0<=t<t0+2.5; c.drawCircle(900,y-14,26,P(0xFF00A08F if on else TEAL,a=a)); text(c,str(i+1),900,y-1,36,0xFFFFFFFF,'b','c',a); text(c,h,950,y,44,TEAL,'b',a=a); text(c,s,950,y+42,34,INK,'m',a=a)
    a=ramp(t,14,14.6); eq(c,r'ξ(τ) = ξ_{0} e^{ωτ}',900,782,66,a,True); note(c,'τ = 0.15 s: ξ grows 1.6×',1345,776,a,35,INK)
    card(c,'Reaction delay, τ (“tau”)','Time before any correction begins',TEAL,ramp(t,.4,.9))
    caps(c,t,[(1,5.4,'ξ₀ is the capture point right after the push. Now the clock runs.'),(5.7,10.4,'For this whole trip, the foot pressure has not moved.'),(10.7,13.8,'And ξ has been running the entire time.'),(14,20,'Delay turns straight into distance, exponentially.')])
CA=0xFF1976D2; STORE=0xFFCFE3F5; CABLE=0xFF4A5A78; LATCH=0xFF8B4A2B; BEAD=0xFFE3B341
def hs(i,j): v=math.sin(i*127.1+j*311.7)*43758.5453; return v-math.floor(v)
def sarco(c,x0,y0,u,ca=0,att=0,slide=0,t=0,frame_=True):
    """one sarcomere in a 640 x 270 box scaled by u. ca: calcium released 0..1, att: share of heads gripping, slide: px per side"""
    X=lambda x:x0+x*u; Y=lambda y:y0+y*u; L_=lambda a,b,d,e,col,wd:line(c,[(X(a),Y(b)),(X(d),Y(e))],col,wd*u); z=270-slide
    if frame_: c.drawRoundRect(skia.Rect.MakeLTRB(X(0),Y(0),X(640),Y(270)),16*u,16*u,P(PANEL)); c.drawRoundRect(skia.Rect.MakeLTRB(X(0),Y(0),X(640),Y(270)),16*u,16*u,P(LINE,5))
    for y in(12,232): c.drawRoundRect(skia.Rect.MakeLTRB(X(22),Y(y),X(618),Y(y+26)),13*u,13*u,P(STORE))
    for s in(-1,1): L_(320+s*z,56,320+s*z,214,INK,6)
    for r in range(3):
        y=80+r*55
        for s in(-1,1):
            for d in(-19,19): L_(320+s*z,y+d,320+s*(z-196),y+d,GOLD,4)
            for j in range(7):
                for d in(-1,1):
                    x=32+j*21; on=x>z-196 and hs(r*20+j+(s+1)*3,d+2)<att; a=-3+9*(.5+.5*math.sin(t*6+j*2.1+r+d)) if on else 9
                    L_(320+s*x,y+d*5,320+s*(x+a),y+d*(17 if on else 11),CRIM,3.5)
        L_(152,y,488,y,CRIM,11)
    for i in range(32):
        top=i%2; sx=40+hs(i,1)*560; sy=25 if top else 245; ty=62+hs(i,5)*146; yy=lerp(sy,ty,ease(ca)); c.drawCircle(X(sx),Y(yy),5.4*u,P(0xFFFFFFFF)); c.drawCircle(X(sx),Y(yy),4.5*u,P(CA))
def s_zoom(c,t):
    bg(c); X=300; stand(c,X,18,t=t); a=ramp(t,1,1.5); c.drawCircle(X+6,752,58+3*math.sin(t*4),P(CRIM,8,a))
    R=[(600,1),(1030,4),(1460,6.6)]; yt,yb,wd=300,600,350
    for i,(x,t0) in enumerate(R):
        a=ramp(t,t0+.4,t0+.9); px=(X+64,752-10,752+10) if i==0 else (R[i-1][0]+wd,410,490)
        for q,e in((px[1],yt+14),(px[2],yb-14)): line(c,[(px[0],q),(x,e)],MUTE,3,a*.7,(8,10))
        if a<=0: continue
        c.saveLayerAlpha(None,int(255*a)); rr=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x,yt,x+wd,yb),26,26)
        if i==0:
            c.drawRRect(rr,P(0xFFF0C4CB)); [line(c,[(x+24,yt+38+k*45),(x+wd-24,yt+38+k*45)],0xFFC77884 if k!=3 else CRIM,18) for k in range(6)]
        elif i==1:
            c.drawRRect(rr,P(0xFFFBEEF0))
            for k in range(6):
                zx=x+25+k*60; line(c,[(zx,yt+30),(zx,yb-30)],INK,6)
                if k<5: [line(c,[(zx+15,yt+75+m*75),(zx+45,yt+75+m*75)],CRIM,9) for m in range(3)]
            if t>6.6: c.drawRoundRect(skia.Rect.MakeLTRB(x+136,yt+18,x+214,yb-18),10,10,P(CRIM,5,ramp(t,6.6,7)))
        else: c.drawRRect(rr,P(PANEL)); sarco(c,x+10,yt+80,.515,frame_=False)
        c.drawRRect(rr,P(LINE,5)); c.restore()
        h,s1=(('Muscle fiber','one long cell, hair-thin'),('Myofibril','a strand inside the fiber'),('Sarcomere','one link: 0.0025 mm'))[i]
        text(c,h,x+wd/2,yb+62,46,INK,'b','c',a); text(c,s1,x+wd/2,yb+108,34,MUTE,'m','c',a)
    card(c,'Inside the calf','The order has arrived. What happens now?',CRIM,ramp(t,.3,.8))
    caps(c,t,[(1.2,3.9,'A muscle is a bundle of long cells, called fibers.'),(4.1,6.5,'Each fiber is packed with strands.'),(6.8,11.5,'Each strand is a chain of links: sarcomeres. They do the pulling.')])
def s_parts(c,t):
    bg(c); x0,y0,u=420,232,1.69; k=ramp(t,13.6,16.6); sarco(c,x0,y0,u,ramp(t,12.9,13.3),.6*ramp(t,13.3,14),40*k,t)
    X=lambda x:x0+x*u; Y=lambda y:y0+y*u
    for t0,t1,side,ly,h,s1,pt,col in((1.3,13,0,330,'Z-disc','end wall',(50,76),INK),(3.7,13,0,470,'Actin','rope',(90,118),GOLD),(6.1,13,1,470,'Myosin','motor bundle',(488,135),CRIM),(8.5,13,1,610,'Heads','the motors',(456,201),CRIM),(10.7,13,1,290,'Calcium','in its store',(600,25),CA)):
        a=ramp(t,t0,t0+.4)*(1-ramp(t,t1,t1+.4)); hi=t0<=t<t0+2.3
        lx=390 if side==0 else 1532; text(c,h,lx,ly,46,col,'b','r' if side==0 else 'l',a); text(c,s1,lx,ly+42,34,INK,'m','r' if side==0 else 'l',a)
        line(c,[(lx+(12 if side==0 else -10),ly-12),(X(pt[0]),Y(pt[1]))],col,4,a); c.drawCircle(X(pt[0]),Y(pt[1]),10,P(col,a=a))
        if hi: c.drawCircle(X(pt[0]),Y(pt[1]),22+4*math.sin(t*7),P(col,5,a))
    a=ramp(t,14.2,14.7)
    for s in(-1,1): arrow(c,X(320+s*345)+s*60,Y(135),X(320+s*345)-s*4,Y(135),INK,10,a)
    card(c,'One sarcomere','Its parts are proteins: big molecules that do jobs',CRIM,ramp(t,.3,.8))
    caps(c,t,[(1.2,3.5,'Walls at each end, shared with the next link.'),(3.7,5.9,'Ropes of actin, tied to the walls.'),(6.1,8.3,'Between them, bundles of myosin.'),(8.5,10.5,'Myosin’s heads are the motors. They point away from the middle.'),(10.7,12.9,'And calcium, the “go” message, locked in its store.'),(13.2,17.5,'Nothing shrinks. The ropes slide inward, and the walls follow.')])
def s_lock(c,t):
    bg(c); x0,y0,u=216,236,2.06; X=lambda x:x0+x*u; Y=lambda y:y0+y*u; on=ramp(t,7.4,8.4); g=ramp(t,9.6,10.4); bind=ramp(t,5,6.9)
    for i in range(14): c.drawCircle(X(62+i*46),Y(70),25*u,P(BEAD)); c.drawCircle(X(62+i*46),Y(70),25*u,P(GOLD,3))
    for i in range(14): c.drawCircle(X(62+i*46),Y(80),6*u,P(INK))
    a=ramp(t,2.6,3.1); yc=lerp(80,50,on); b=skia.Path(); b.moveTo(X(36),Y(yc))
    for i in range(1,67): b.lineTo(X(36+i*10),Y(yc+2.5*math.sin(i*.9)))
    c.drawPath(b,P(CABLE,20*u,a))
    for m,x in enumerate((177,499)):
        yy=lerp(34,20,on); c.drawRoundRect(skia.Rect.MakeLTRB(X(x-24),Y(yy-12),X(x+24),Y(yy+18)),13*u,13*u,P(LATCH,a=a))
        for s in(-1,1):
            k=ease(bind*1.3-.3*hs(m,s)); c.drawCircle(X(lerp(x+s*70,x+s*10,k)),Y(lerp(-60,yy+3,k)),7.5*u,P(0xFFFFFFFF,a=ramp(t,4.9,5.1))); c.drawCircle(X(lerp(x+s*70,x+s*10,k)),Y(lerp(-60,yy+3,k)),6*u,P(CA,a=ramp(t,4.9,5.1)))
    line(c,[(X(40),Y(212)),(X(680),Y(212))],CRIM,14*u)
    for i,x in enumerate((108,246,384,522,614)):
        k=ease(g*1.6-.15*i) if g>0 else 0; top=lerp(150+2*math.sin(t*3+i),101,k); line(c,[(X(x+26),Y(207)),(X(x+8),Y(top+12))],CRIM,8*u); c.drawOval(skia.Rect.MakeLTRB(X(x-13),Y(top-10),X(x+13),Y(top+24)),P(CRIM))
    lx=216
    for t0,col,s in((1.2,BEAD,'actin'),(1.2,INK,'gripping spots'),(1.2,CRIM,'myosin heads'),(2.8,CABLE,'cable: tropomyosin'),(2.8,LATCH,'latch: troponin'),(5,CA,'calcium')): 
        a=ramp(t,t0,t0+.4); c.drawCircle(lx+12,808,12,P(col,a=a)); lx+=36+text(c,s,lx+34,820,34,INK,'m',a=a)+34
    card(c,'The lock','At rest, a cable covers the gripping spots on actin',CRIM,ramp(t,.3,.8))
    caps(c,t,[(1.2,4.7,'The heads are ready, but the spots are covered.'),(4.9,7.2,'Calcium arrives and binds to the latch.'),(7.4,9.3,'The cable shifts aside.'),(9.5,13.5,'Now the heads can grip. Calcium unlocks. It does not pull.')])
def s_pull(c,t):
    bg(c); x0,y0,u=70,262,1.72; X=lambda x:x0+x*u; Y=lambda y:y0+y*u; gr=ramp(t,4.9,5.4); pl=ramp(t,8.2,9.2); lg=ramp(t,11.7,12.2); rc=ramp(t,13.2,14)
    for i in range(0,16):
        x=40+i*46-46*pl
        if 20<x<680: c.drawCircle(X(x),Y(62),24*u,P(0xFFF0913A if i==9 else BEAD)); c.drawCircle(X(x),Y(62),24*u,P(GOLD,3)); c.drawCircle(X(x),Y(76),6*u,P(INK))
    hx=lerp(lerp(454,408,pl),454,rc); hy=lerp(lerp(126,104,gr),126,lg); line(c,[(X(431),Y(216)),(X(hx+lerp(lerp(-4,4,pl),-4,rc)),Y(hy+18))],CRIM,12*u); line(c,[(X(40),Y(222)),(X(680),Y(222))],CRIM,18*u); c.drawOval(skia.Rect.MakeLTRB(X(hx-24),Y(hy-21),X(hx+24),Y(hy+21)),P(CRIM))
    def tag(x,y,s,col,a):
        wd=skia.Font(tf['b'],32).measureText(s); c.drawRoundRect(skia.Rect.MakeXYWH(x,y-34,wd+40,50),25,25,P(col,a=a)); text(c,s,x+20,y,32,0xFFFFFFFF,'b',a=a)
    d=ramp(t,8,9.2); tag(X(488),Y(132),'split fuel',INK,ramp(t,1.5,2)*(1-ramp(t,8,8.6))); tag(X(450)+60*d,Y(132),'fuel fragment leaves',COP,ramp(t,8.1,8.5)*(1-ramp(t,10.8,11.3))); tag(X(446),Y(132),'new ATP',CA,ramp(t,11.6,12)*(1-ramp(t,13.2,13.6))); tag(X(488),Y(132),'split fuel',INK,ramp(t,13.6,14))
    text(c,'actin',X(40),Y(118),40,GOLD,'b'); text(c,'myosin',X(40),Y(200),40,CRIM,'b'); a=ramp(t,1.2,1.7); arrow(c,X(160),Y(154),X(44),Y(154),INK,6,a); text(c,'to the middle',X(172),Y(160),34,INK,'m',a=a)
    for i,(t0,h,s1) in enumerate(((1.4,'Reach','Splitting fuel cocks the head'),(4.9,'Grip','It attaches to an open spot'),(8,'Pull','It swings and drags the rope'),(11.5,'Let go','Fresh fuel makes it release'))):
        a=ramp(t,t0,t0+.4); nx=(4.9,8,11.5,14.6)[i]; act=t0<=t<nx; y=330+i*112; c.drawCircle(1330,y-14,28,P(CRIM if act else 0xFFD9A3B6,a=a)); text(c,str(i+1),1330,y,36,0xFFFFFFFF,'b','c',a); text(c,h,1380,y,46,CRIM if act else INK,'b',a=a); text(c,s1,1380,y+44,34,INK,'m',a=a)
    a=ramp(t,15,15.5); text(c,'One pull: about 6 millionths of a millimeter, and 6 trillionths of a newton.',X(40),822,40,INK,'m',a=a)
    card(c,'The pull','What one myosin head does, over and over',CRIM,ramp(t,.3,.8))
    caps(c,t,[(1.4,4.7,'ATP is the cell’s fuel. Splitting it cocks the head like a spring.'),(4.9,7.8,'The head grips the rope.'),(8,11.3,'The spring lets go. The rope moves one step.'),(11.5,14.7,'Without fresh fuel, the head would stay stuck.'),(15,19,'So force needs huge numbers: hundreds of trillions of heads, pulling together.')])
def s_why(c,t):
    bg(c); x0,x1=150,1770; X=lambda ms:lerp(x0,x1,ms/200); a=ramp(t,1,1.5); c.drawRoundRect(skia.Rect.MakeLTRB(x0,262,x1,318),12,12,P(0xFFF3C6D5,a=a)); c.drawRect(skia.Rect.MakeLTRB(x0,262,X(1.5),318),P(CA,a=ramp(t,2.2,2.6)))
    text(c,'T = 0.2 s = 200 milliseconds (ms)',(x0+x1)/2,303,42,CRIM,'b','c',a); q=ramp(t,2.2,2.6); line(c,[(X(.75),324),(X(.75),352)],CA,4,q); text(c,'calcium release: 1 to 2 ms (measured in mice)',x0,388,36,CA,'m',a=q)
    for i,(t0,h,s1) in enumerate(((5.2,'Call up fibers','nerves switch on group after group'),(7.9,'Find a grip','heads attach a few at a time'),(10.4,'Stretch the tendon','it gives before it passes on the pull'))):
        a=ramp(t,t0,t0+.5); x=150+i*555; k=ramp(t,t0+.4,t0+4)
        if a<=0: continue
        c.saveLayerAlpha(None,int(255*a)); r=skia.Rect.MakeXYWH(x,430,510,270); c.drawRoundRect(r,24,24,P(PANEL)); c.drawRoundRect(r,24,24,P(LINE,5))
        if i==0:
            for m in range(24): 
                cx,cy=x+75+(m%8)*52,505+(m//8)*62; lit=hs(m//3,7)*.9<k*1.0; c.drawCircle(cx,cy,23,P(CRIM if lit else 0xFFEBD3DA))
        elif i==1:
            line(c,[(x+40,470),(x+470,470)],GOLD,12); line(c,[(x+40,660),(x+470,660)],CRIM,26)
            for m in range(8): on=hs(m,3)<k; hx=x+70+m*52; top=490 if on else 560+5*math.sin(t*5+m); line(c,[(hx+20,655),(hx,top+12)],CRIM,13); c.drawOval(skia.Rect.MakeLTRB(hx-17,top-12,hx+17,top+30),P(CRIM))
        else:
            e=lerp(300,410,k); n=14; pts=[(x+50,565)]+[(x+50+e*(.12+.76*j/n),565+(38 if j%2 else -38)*(1-.35*k)*(0 if j in(0,n) else 1)) for j in range(n+1)]+[(x+50+e,565)]; line(c,pts,0xFF8A8FA0,10); c.drawCircle(x+50,565,16,P(INK)); arrow(c,x+50+e-20,565,x+50+e+40,565,CRIM,14)
        c.restore(); text(c,h,x+255,755,44,INK,'b','c',a); text(c,s1,x+255,800,31,INK,'m','c',a)
    card(c,'Why is T so long?','Calcium is not the slow part',CRIM,ramp(t,.3,.8))
    caps(c,t,[(1.2,4.9,'Calcium floods in almost at once. That is under 1% of T.'),(5.2,7.7,'The rest: calling up enough fibers,'),(7.9,10.2,'letting the heads find their grip,'),(10.4,13,'and stretching the springy tendon.'),(13.3,18,'With age, fast fibers shrink and dwindle. Their motors seem to stay fast.')])
def s_muscle(c,t):
    bg(c); ca=ramp(t,2.8,3.1); f=max(0,min(1,(t-4)/8)); sarco(c,110,270,1.125,ca,.55*f,13*f,t)
    c.drawCircle(130,640,9,P(0xFF1976D2)); text(c,'calcium',150,652,34,INK,'m'); line(c,[(318,640),(350,640)],CRIM,14); text(c,'myosin',366,652,34,INK,'m'); line(c,[(520,640),(556,640)],GOLD,8); text(c,'actin',572,652,34,INK,'m')
    g=(980,290,1720,590); axes(c,g,'time','foot pressure p',ramp(t,.8,1.2)); a=ramp(t,.8,1.2); X=lambda s:g[0]+s/.5*740
    yb=g[3]-.85*300; line(c,[(g[0],yb),(g[2],yb)],GOLD,5,a,(16,12)); eq(c,'b',g[2]+14,yb+16,54,a); u=.15*ramp(t,1.3,2.8) if t<4 else .15+.2*f if t<12 else .35+.13*ramp(t,12,13)
    plot(c,g,lambda s:.85*max(0,min(1,(s-.15)/.2)),.5,1,u,COP,a,8); dim(c,X(0),X(.15),g[3]+30,'τ',TEAL,ramp(t,4.6,5),50); dim(c,X(.15),X(.35),g[3]+30,'T',CRIM,ramp(t,5.5,6),50)
    a=ramp(t,15.4,16); eq(c,r'ξ_{\m{ankle}} = b · e^{−ωτ} · \f{1 − e^{−ωT}}{ωT}',940,775,60,a,True)
    a=ramp(t,13.2,13.7); wd=eq(c,r'ξ_{\m{ankle}}',110,772,50,a); text(c,'= the largest starting ξ₀',110+wd+14,770,34,INK,'m',a=a); text(c,'that your ankle can still pull back',110,818,34,INK,'m',a=a)
    card(c,'Force rise time, T','Time for the muscle to build full force',CRIM,ramp(t,.3,.8))
    caps(c,t,[(1.2,3.9,'The signal arrives after τ, and calcium floods in at once.'),(4.2,9,'Heads grip and pull, in more and more fibers.'),(9.3,13.1,'Pull by pull, force builds, and p slides toward the toes.'),(13.3,15.3,'Together, these set your ankle’s limit.'),(15.5,18.6,'Three things set it: foot, nerve delay and muscle speed.'),(18.8,22.5,'Example: b = 10 cm, τ = 0.15 s and T = 0.2 s give about 4.6 cm.')])
def s_step2(c,t):
    bg(c); X=260; u=max(0,min(.5,(t-2)/11)) if t<7.5 else .5+.0*(t) if t<14.5 else .5+(t-14.5)/3.2
    q,p,cg=stepper(c,X,u,.5,SQ); wind(c,X,t-1.6)
    if t>2: ring(c,X+q,1.25)
    a=ramp(t,7.5,8)*(1-ramp(t,14.3,14.8)); dim(c,X,X+230,G+44,'L',INK,a,48); dim(c,X+230,X+230+B,G+44,'b',GOLD,a,48)
    R=880
    def df(t0,y,sy,d): a=ramp(t,t0,t0+.5); wd=eq(c,sy,R,y,50,a); note(c,d,R+wd+18,y-3,a,35,INK)
    df(2,282,'t_{s}','swing time: lifting the foot until it lands'); a=ramp(t,3.2,3.7); eq(c,r'τ + t_{s} ≈ 0.5 \m{ s}',R+26,350,54,a); note(c,'delay, then swing',R+440,346,a)
    a=ramp(t,5.2,5.7); note(c,'By landing, ξ has grown from its start, ξ₀:',R,430,a); eq(c,r'ξ = ξ_{0} e^{ω(τ + t_{s})} ≈ 4.8 ξ_{0}',R+26,500,54,a)
    df(8,582,'L, b','step length, and ankle to toe edge'); a=ramp(t,9.2,9.7); note(c,'Caught if',R,650,a); eq(c,r'ξ < L + b',R+175,654,54,a)
    df(11,716,r'ξ_{\m{step}}','the largest ξ₀ that a step can still catch'); a=ramp(t,12.4,13); eq(c,r'ξ_{\m{step}} = (L + b) e^{−ω(τ + t_{s})}',R+26,808,58,a,True)
    a=ramp(t,14.5,15); text(c,'70 cm ÷ 4.8',1590,780,36,INK,'m',a=a); text(c,'≈ 14.6 cm',1590,828,40,CAP,'b',a=a)
    card(c,'Second defense: the step','Move the whole foot under the fall',INK,ramp(t,.3,.8))
    caps(c,t,[(1,5,'A bigger push. ξ passes the toes, so the ankle has lost.'),(5.3,7.8,'The leg swings while ξ keeps running.'),(8.1,10.9,'L is your step length. b is ankle to toe.'),(11.1,14.3,'Set the two equal to find your limit.'),(14.6,20,'With a 60 cm step and a 10 cm foot, about 15 cm.')])
def quiet(fn,c,t,cp=None):
    a,b=F0.caps,F0.card; F0.caps=lambda *k:None
    if cp: F0.card=cp
    try: fn(c,t)
    finally: F0.caps,F0.card=a,b
def s_split2(c,t):
    quiet(F0.s_split,c,t); a=ramp(t,3.9,4.4)
    for x0,s in((500,r'e^{ω · 0.50} = 4.8'),(1460,r'e^{ω · 0.65} = 7.7')): eq(c,s,x0,142,52,a)
    a=ramp(t,7.6,8.1); text(c,'within reach',500,200,36,CG,'m',a=a); text(c,'out of reach',1460,200,36,COP,'m',a=a)
    caps(c,t,[(.6,3.6,'Same push, same step length, same foot.'),(3.9,7.3,'One step takes 0.15 seconds longer.'),(7.6,12,'Here the foot can reach 5.3 times the starting ξ₀, and no more.')])
def s_map(c,t):
    bg(c); rows=((1,'Senses','Hair cells and ear crystals are lost','σ','more sway noise',SIG),(5,'Nerves','Myelin thins, large axons drop out','τ','longer delay',TEAL),(9,'Muscle','Fast fibers shrink, motor units die','T, t_{s}','slower push and step',CRIM),(13,'Foot','Toe and calf strength fade','b','less room for p',GOLD))
    for i,(t0,h,s,y_,m,col) in enumerate(rows):
        a=ramp(t,t0,t0+.5); k=ramp(t,t0+.8,t0+3); y=300+i*152
        if a<=0: continue
        r=skia.Rect.MakeXYWH(110,y-62,260,128); c.drawRoundRect(r,20,20,P(PANEL,a=a)); c.save(); c.clipRect(r,True)
        if i==0:
            for j in range(7):
                xx=145+j*32; g=1 if j not in(1,4,6) else 1-k; c.drawRoundRect(skia.Rect.MakeXYWH(xx-9,y+8,18,52),9,9,P(SIG,a=a*(.15+.85*g))); line(c,[(xx,y+8),(xx+4*math.sin(t*3+j),y-18)],SIG,4,a*g); 
                if j%2==0 or k<.6: c.drawRect(skia.Rect.MakeXYWH(xx-8,y-44+(j%3)*4,13,13),P(0xFF9AA7B8,a=a*(1 if j%2==0 else 1-k)))
        elif i==1:
            line(c,[(110,y),(370,y)],0xFF7FCFC6,12,a); th=lerp(46,20,k)
            for j in range(5): c.drawRoundRect(skia.Rect.MakeXYWH(118+j*52,y-th/2,40,th),12,12,P(0xFFE8D9A8,a=a)); c.drawRoundRect(skia.Rect.MakeXYWH(118+j*52,y-th/2,40,th),12,12,P(0xFFB99B45,3,a))
            c.drawCircle(110+((t*lerp(230,90,k))%260),y,11,P(TEAL,a=a))
        elif i==2:
            for j in range(10):
                fast=j in(1,3,4,7,8); rad=lerp(27,13 if j!=4 else 2,k) if fast else 25; c.drawCircle(144+(j%5)*49,y-30+(j//5)*58,rad,P(CRIM if fast else 0xFFE9B7C6,a=a))
        else:
            c.save(); c.translate(220,y+28); shoe(c,0,0,0,SHOE); c.restore(); hw=lerp(62,34,k); line(c,[(240-hw,y-30),(240+hw,y-30)],GOLD,9,a); [line(c,[(q,y-42),(q,y-18)],GOLD,9,a) for q in(240-hw,240+hw)]
        c.restore(); c.drawRoundRect(r,20,20,P(LINE,4,a)); text(c,h,410,y-10,48,INK,'b',a=a); text(c,s,410,y+38,35,INK,'m',a=a)
        arrow(c,1085,y,1185,y,col,9,a); wd=eq(c,y_,1230,y+20,70,a); down=i==3; arrow(c,1230+wd+34,y+(-26 if down else 26),1230+wd+34,y+(26 if down else -26),col,9,a); text(c,m,1470,y+13,36,col,'m',a=a)
    card(c,'What aging changes','Each tissue feeds one symbol',INK,ramp(t,.2,.7))
    caps(c,t,[(.9,4.8,'In the inner ear, fewer working sensors means more noise.'),(5,8.8,'In nerves, thinner insulation slows the message.'),(9,12.8,'In muscle, the fastest fibers are lost first.'),(13,18,'Biology turns into physics, one symbol at a time.')])
def model(f):
    tau=.04/f+.11/f; T=.2/f; b=10*f; an=b*math.exp(-w*tau)*(1-math.exp(-w*T))/(w*T); st=(60+b)*math.exp(-w*(tau+.35*f**(-1/3))); sg=.5*f**-.5*math.exp(4.9*(tau-.15)); return an,st,math.exp(-st/2.5+sg*sg/12.5)
def mini(c,x,a,fn):
    c.save(); c.translate(x,508); c.scale(.36,.36); c.translate(0,-G); c.saveLayerAlpha(None,int(255*a)); fn(); c.restore(); c.restore()
def s_risk(c,t):
    bg(c); f=1-.3*ramp(t,16.5,20.5); an,st,P_=model(f); r=(150,530,990,800); X=lambda s:r[0]+s/20*840; Y=lambda q:r[1]+(-math.log10(max(q,1e-9)))/3.1*270
    a=ramp(t,.8,1.3)
    for x0,x1,col,l in((0,an,0xFFF6CDBB,'ankle'),(an,st,0xFFDAD2FA,'step'),(st,20,0xFFF2A3A3,'fall')):
        c.drawRect(skia.Rect.MakeLTRB(X(x0),r[1],X(x1),r[3]),P(col,a=a)); text(c,l,(X(x0)+X(x1))/2,r[3]-18 if l!='fall' else r[1]+44,34,INK,'m','c',a)
    for q,l in((1,'100%'),(.1,'10%'),(.01,'1%'),(.001,'0.1%')): text(c,l,r[0]-12,Y(q)+10,28,MUTE,'m','r',a)
    text(c,'Across: size of disturbance (cm). Line: share at least this big.',r[0],r[3]+90,31,MUTE,'m',a=a); [text(c,str(q),X(q),r[3]+42,28,MUTE,'m','c',a) for q in(0,5,20)]
    mini(c,X(an/2)-10,a,lambda:stand(c,0,30*math.sin(t*1.7),t=t)); mini(c,X((an+st)/2)-50,a,lambda:stepper(c,0,1.1,.5,SQ)); mini(c,X((st+20)/2)-95,a,lambda:stepper(c,0,2.0,.65,SS,fall=True))
    k=ramp(t,4.2,6.5); line(c,[(X(0),Y(1)),(X(17.8*k),Y(math.exp(-17.8*k/2.5)))],INK,6,ramp(t,4.1,4.3))
    a=ramp(t,7.6,8.1); yq=Y(math.exp(-st/2.5)); line(c,[(X(st),yq),(r[0],yq)],COP,4,a,(10,10)); c.drawCircle(X(st),yq,14,P(COP,a=a)); eq(c,r'ξ_{\m{step}}',X(st)-20,r[1]+58 if False else r[3]+50,40,a)
    R=1060
    for t0,y,e,s in((1.6,270,r'λ','disturbances per year: trips, slips, bumps'),(4.2,345,r's','typical size: how far one throws ξ')): 
        q=ramp(t,t0,t0+.5); eq(c,e,R,y,60,q); note(c,s,R+66,y-4,q,35,INK)
    q=ramp(t,7.6,8.1); note(c,'Share too big for a step:',R,430,q); eq(c,r'e^{−ξ_{\m{step}} / s}',R+430,440,62,q)
    q=ramp(t,10.4,10.9); note(c,'Falls per year:',R,530,q); q2=ramp(t,12.6,13.1); eq(c,r'λ e^{−ξ_{\m{step}} / s + σ^{2} / 2s^{2}}' if t>=13.4 else r'λ e^{−ξ_{\m{step}} / s}',R+26,625,72,q,True)
    note(c,'σ = sway noise. It uses up part of the margin.',R,712,q2,35,SIG)
    q=ramp(t,16.4,16.9); text(c,f'Body at {round(f*100)}%',R,790,42,INK,'b',a=q); text(c,f'Falls: × {P_/model(1)[2]:.1f}',R+340,790,48,COP,'b',a=q)
    card(c,'Fall risk','How often does the world beat your limit?',COP,ramp(t,.3,.8))
    caps(c,t,[(1,4,'Small disturbances, ankle. Medium, step. Too big, fall.'),(4.3,7.4,'Small ones are common. Big ones are rare.'),(7.7,10.2,'Falls live in the tail, beyond your step limit.'),(10.5,16.2,'Multiply by how often the world disturbs you.'),(16.5,24,'Lose 30% everywhere, and modeled falls rise nearly sevenfold.')])
def s_help2(c,t):
    i=int(min(2,t//4.4)); h=(('Practice balance','Targets sway noise, σ, and the step response'),('Train quick legs','Targets force rise time, T, and step time'),('Clear the path','Lowers λ and s: fewer, smaller disturbances'))[i]
    quiet(F0.s_help,c,t,lambda c_,a_,b_,col,a:card(c_,h[0],h[1],CG,a)); k=t-i*4.4
    caps(c,k,[[(.4,4.3,'You cannot train gravity. You can train most of the rest.')],[(.4,4.3,'Faster legs shrink the exponent, where it counts most.')],[(.4,4.8,'Removing hazards helps before any muscle has to work.')]][i])
def s_end2(c,t):
    bg(c); X=360; x=5*math.sin(t*1.6); g=ramp(t,.5,1.3); ghost(c,lambda:stand(c,X,x,t=t),lerp(1,.55,g)); pend(c,X,x,g*.9); ring(c,X+x,1.25,g)
    text(c,'One chain, from cell to fall',760,215,64,INK,'b',a=ramp(t,.3,.8))
    for i,(e,s) in enumerate(((r'\d{ξ} = ω(ξ − p)','gravity runs the race'),(r'ξ_{\m{step}} = (L + b) e^{−ω(τ + t_{s})}','nerve and muscle: your limit'),(r'\m{falls} = λ e^{−ξ_{\m{step}} / s + σ^{2} / 2s^{2}}','the world tests it'))):
        a=ramp(t,1.2+i*1.5,1.7+i*1.5); y=325+i*125; eq(c,e,780,y,58,a); note(c,s,1400,y-4,a,31)
    a=ramp(t,6,6.5); note(c,'Assumes a point mass, constant CG height, small angles and a single step.',640,715,a,32); note(c,'Numbers are illustrative, and feet are drawn oversized. Not medical advice.',640,760,a,32); note(c,'Capture point: Pratt 2006. Also called extrapolated center of mass: Hof 2005.',640,805,a,32)
    caps(c,t,[(6,12,'Slow the clock, or reach farther. That is balance.')])
SC2=[('title',title,6),('pend',s_pend,13.5),('ruler',s_ruler,25),('force',s_force,24),('grow',s_grow,14),('xi',s_xi,14),('deriv',s_deriv,31.5),('ankle',s_ankle,18),('tau',s_tau,20),('zoom',s_zoom,11.8),('parts',s_parts,17.8),('lock',s_lock,13.8),('pull',s_pull,19.2),('muscle',s_muscle,22.5),('why',s_why,18.2),('step',s_step2,20),('split',s_split2,12),('map',s_map,18),('risk',s_risk,24),('help',s_help2,13.6),('end',s_end2,12)]
F0.SC[:]=SC2
if __name__=='__main__':
    os.makedirs('sci/out',exist_ok=True)
    if sys.argv[1]=='sheet':
        from PIL import Image
        ims=[]
        for a in sys.argv[3:]:
            n,t=a.split(':'); _,f,d=next(s for s in SC2 if s[0]==n); arr,s=surf()
            with s as c: frame(c,f,d,float(t))
            ims.append(Image.fromarray(arr[:,:,[2,1,0]]).resize((960,540),Image.LANCZOS))
        sh=Image.new('RGB',(1930,550*((len(ims)+1)//2)))
        for i,m in enumerate(ims): sh.paste(m,((i%2)*970,(i//2)*550))
        sh.save(sys.argv[2])
    else:
        os.chdir('sci'); [render(n) for n in sys.argv[1:]]
