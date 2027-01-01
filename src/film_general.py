"""Film 1, 'The race to stay upright'. Draws each scene with Skia and pipes it to ffmpeg.
The capture point and foot pressure follow the linear inverted pendulum; joint poses are drawn for clarity.
Usage: python film_general.py SCENE [SCENE ...]   or   python film_general.py sheet out.png scene:seconds ..."""
import skia, numpy as np, math, subprocess, sys, os
W,H,FPS=1920,1080,30
G=860; AY=836; L=152; w=math.sqrt(9.81); B=85; HEEL=-40
F=os.environ.get('INTER_DIR','/usr/share/fonts/opentype/inter/').rstrip('/')+'/'
tf={k:skia.Typeface.MakeFromFile(F+v) for k,v in dict(r='Inter-Regular.otf',m='Inter-Medium.otf',b='InterDisplay-Bold.otf').items()}
INK=0xFF22283A; CG=0xFF1F9D68; CAP=0xFF6A45E0; COP=0xFFE5531F; BG=0xFFF7F2E8; FLOOR=0xFFEADFCB; MUTE=0xFF5B6072
SKIN=0xFFE9B48F; SKIN2=0xFFD79F7A; SHIRT=0xFFF0B63C; SHIRT2=0xFFD39A24; PANT=0xFF35507E; PANT2=0xFF283E64; SHOE=0xFF2A2E3B; HAIR=0xFFD5D8DE
def P(col,stroke=0,a=1.0,dash=None):
    p=skia.Paint(AntiAlias=True,Color=col); p.setAlphaf(p.getAlphaf()*max(0,min(1,a)))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash),0))
    return p
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,k): return a+(b-a)*k
def ramp(t,a,b): return ease((t-a)/(b-a))
def text(c,s,x,y,size,col=INK,f='m',al='l',a=1):
    ft=skia.Font(tf[f],size); ft.setSubpixel(True); wd=ft.measureText(s)
    c.drawString(s,x-(wd/2 if al=='c' else wd if al=='r' else 0),y,ft,P(col,a=a)); return wd
def line(c,pts,col,wd,a=1,dash=None):
    b=skia.Path(); b.moveTo(*pts[0]); [b.lineTo(*q) for q in pts[1:]]; c.drawPath(b,P(col,wd,a,dash))
def arrow(c,x0,y0,x1,y1,col,wd=8,a=1):
    an=math.atan2(y1-y0,x1-x0); d=math.hypot(x1-x0,y1-y0)
    if d<6: return
    h=min(wd*3,d); ex,ey=x1-math.cos(an)*h*.8,y1-math.sin(an)*h*.8; line(c,[(x0,y0),(ex,ey)],col,wd,a)
    b=skia.Path(); b.moveTo(x1,y1)
    for s in(1,-1): b.lineTo(x1-math.cos(an+s*.5)*h*1.1,y1-math.sin(an+s*.5)*h*1.1)
    b.close(); c.drawPath(b,P(col,a=a))
def knee(hx,hy,ax,ay):
    dx,dy=ax-hx,ay-hy; d=min(math.hypot(dx,dy),2*L-.5); d=max(d,40); th=math.atan2(dy,dx); k=math.acos(d/(2*L))
    return hx+L*math.cos(th-k),hy+L*math.sin(th-k)
def shoe(c,x,y,r,col):
    c.save(); c.translate(x,y); c.rotate(math.degrees(r)); b=skia.Path(); b.moveTo(-36,22); b.lineTo(-36,-6); b.quadTo(-30,-22,0,-22); b.quadTo(22,-16,44,0); b.quadTo(84,2,84,22); b.close()
    c.drawPath(b,P(col)); c.restore()
def person(c,px,py,ta,feet,arms=((.12,.25),(-.12,.25)),mood=0,blink=False,look=0):
    ux,uy=math.sin(ta),-math.cos(ta); nx,ny=px+ux*200,py+uy*200; sx,sy=px+ux*172,py+uy*172
    def arm(a,cs,ch):
        s,e=a; t=ta*-1+s  # angle from straight down, forward positive
        ex,ey=sx+92*math.sin(t),sy+92*math.cos(t); hx,hy=ex+88*math.sin(t+e),ey+88*math.cos(t+e)
        line(c,[(sx,sy),(ex,ey),(hx,hy)],ch,24); line(c,[(sx,sy),(ex,ey),(lerp(ex,hx,.35),lerp(ey,hy,.35))],cs,38); c.drawCircle(hx,hy,16,P(ch))
    def leg(f,cp,cs):
        ax,ay,r=f; kx,ky=knee(px,py,ax,ay); line(c,[(px,py),(kx,ky)],cp,56); line(c,[(kx,ky),(ax,ay-8)],cp,42); shoe(c,ax,ay,r,cs)
    arm(arms[1],SHIRT2,SKIN2); leg(feet[1],PANT2,0xFF1E212B)
    leg(feet[0],PANT,SHOE)
    line(c,[(nx-ux*14,ny-uy*14),(nx+ux*22,ny+uy*22)],SKIN2,34)
    line(c,[(px+ux*14,py+uy*14),(px+ux*158,py+uy*158)],SHIRT,92)
    line(c,[(px+ux*-4,py+uy*-4),(px+ux*6,py+uy*6)],PANT,74)
    arm(arms[0],0xFFE2A52C,SKIN)
    c.save(); c.translate(nx+ux*64,ny+uy*64); c.rotate(math.degrees(ta*.8)+look)
    c.drawCircle(-9,-7,55,P(HAIR)); c.drawOval(skia.Rect.MakeLTRB(-38,-46,50,52),P(SKIN))
    b=skia.Path(); b.moveTo(-52,2); b.quadTo(-50,-62,8,-60); b.quadTo(44,-56,46,-26); b.quadTo(10,-38,-14,-22); b.quadTo(-22,0,-26,14); b.close(); c.drawPath(b,P(HAIR))
    c.drawCircle(-14,6,10,P(SKIN2)); c.drawOval(skia.Rect.MakeLTRB(42,0,60,18),P(SKIN))
    if blink: line(c,[(22,-4),(34,-4)],INK,4)
    else: c.drawCircle(29,-5,5.5,P(INK))
    c.drawCircle(29,-4,15,P(INK,3.5)); line(c,[(14,-5),(-14,-2)],INK,3.5)
    if mood==0: b=skia.Path(); b.moveTo(22,26); b.quadTo(32,35,43,25); c.drawPath(b,P(INK,4))
    elif mood==1: c.drawOval(skia.Rect.MakeLTRB(28,21,42,37),P(0xFF8A3B2E))
    else: line(c,[(24,30),(40,28)],INK,4)
    c.restore()
    return px+ux*40,py+uy*40
def stand(c,X,x,mood=0,t=0,arms=None,feet=None):
    th=math.asin(max(-.9,min(.9,x/338))); a=-x/85
    arms=arms or((.12-a*.5,.25+abs(a)*.5),(-.1+a*.7,.25+abs(a)*.5))
    return person(c,X+302*math.sin(th),AY-302*math.cos(th),th,feet or[(X,AY,0),(X-8,AY,0)],arms,mood,blink=(t%3.7)<.12)
def bg(c,deco=True,X0=0,X1=W):
    c.clear(BG) if X0==0 and X1==W else c.drawRect(skia.Rect.MakeLTRB(X0,0,X1,H),P(BG))
    c.drawRect(skia.Rect.MakeLTRB(X0,G,X1,H),P(FLOOR)); c.drawRect(skia.Rect.MakeLTRB(X0,G-3,X1,G),P(0xFFD3C3A6))
def ring(c,x,s=1,a=1,y=G): c.drawCircle(x,y,21*s,P(0xFFFFFFFF,a=.9*a)); c.drawCircle(x,y,21*s,P(CAP,8*s,a)); c.drawCircle(x,y,6*s,P(CAP,a=a))
def tri(c,x,s=1,a=1,y=G):
    b=skia.Path(); b.moveTo(x,y+12*s); b.lineTo(x+26*s,y+44*s); b.lineTo(x+9*s,y+44*s); b.lineTo(x+9*s,y+80*s); b.lineTo(x-9*s,y+80*s); b.lineTo(x-9*s,y+44*s); b.lineTo(x-26*s,y+44*s); b.close()
    c.drawPath(b,P(0xFFFFFFFF,10*s,a)); c.drawPath(b,P(COP,a=a))
def cgdot(c,x,y,a=1,drop=True,gx=None):
    if drop: line(c,[(x,y),(x,G)],CG,4,a,(12,10)); c.drawCircle(x,G,11,P(0xFFFFFFFF,a=a)); c.drawCircle(x,G,8,P(CG,a=a))
    c.drawCircle(x,y,22,P(0xFFFFFFFF,a=a)); c.drawCircle(x,y,17,P(CG,a=a))
def card(c,term,dfn,col,a):
    if a<=0: return
    c.drawRoundRect(skia.Rect.MakeXYWH(110,82,12,112),6,6,P(col,a=a)); text(c,term,148,132,64,col,'b',a=a); text(c,dfn,148,188,39,INK,'m',a=a)
def caps(c,t,cs):
    for a,b,s in cs:
        if a<=t<b: text(c,s,W/2,1002,46,INK,'m','c',min(ramp(t,a,a+.3),1-ramp(t,b-.25,b)))
def inset(c,draw,r,cx,cy,z):
    rr=skia.RRect.MakeRectXY(r,36,36); c.save(); c.clipRRect(rr,True); c.drawRRect(rr,P(0xFFFFFBF3)); c.translate(r.centerX(),r.centerY()); c.scale(z,z); c.translate(-cx,-cy)
    c.drawRect(skia.Rect.MakeLTRB(cx-900,G,cx+900,G+600),P(FLOOR)); draw(c); c.restore(); c.drawRRect(rr,P(0xFFCDBFA4,5))
dt=.001
def simA(x0,tau=.15,T=.2,end=2.2,ctrl=True):
    x,v=0,x0*w; R=[]
    for i in range(int(end/dt)):
        q=x+v/w; p=max(0,min(B*max(0,min(1,(i*dt-tau)/T)),1.3*q)) if ctrl else 0; R.append((x,q,p)); v+=w*w*(x-p)*dt; x+=v*dt
    return R
def simS(x0,tl,S,end=2.6):
    x,v=0,x0*w; R=[]
    for i in range(int(end/dt)):
        t=i*dt; q=x+v/w; p=0
        if t>=tl: p=max(0,min(S+B,q+.45*(q-S*.55)))
        R.append((x,q,p)); v+=w*w*(x-p)*dt; x+=v*dt
    return R
def at(R,u): return R[max(0,min(len(R)-1,int(u/dt)))]
def wind(c,X,t):
    for i,(y,l) in enumerate(((430,150),(490,210),(550,130))):
        k=(t-i*.06)/.55
        if 0<k<1: x=X-420+k*260; line(c,[(x,y),(x+l*math.sin(math.pi*k),y)],0xFF8FA6C4,9,math.sin(math.pi*k))
S1=simA(60,ctrl=False); S2=simA(34); SQ=simS(60,.5,230); SS=simS(60,.65,230)
def stepper(c,X,u,tl,R,S=230,fall=False):
    x,q,p=at(R,u); t0=tl-.32; k=max(0,min(1,(u-t0)/.32)); ke=ease(k)
    if fall: x=min(x,at(R,tl)[0]+60)
    front=(X+S*ke,AY-62*math.sin(math.pi*k),-.35*math.sin(math.pi*k)*(1 if k<.5 else -.4))
    hk=ramp(u,tl-.2,tl+.15); back=(X-8+22*hk,AY-34*hk,.55*hk)
    px=X+x*.95
    def hgt(f): d=abs(px-f[0]); return f[1]-math.sqrt(max(900,302**2-min(d,290)**2))
    py=max(hgt(back),hgt(front) if k>=1 else -9)
    ta=.25*math.sin(min(1,u/tl)*1.57)*(1-ramp(u,tl+.1,tl+1))+.02
    ar=ramp(u,.1,.35)*(1-ramp(u,tl+.3,tl+1.1)); arms=((.12+1.25*ar,.25+.3*ar),(-.12-.9*ar,.25+.2*ar)); mood=0 if u<.06 or u>tl+.8 else 1
    if fall and u>=tl:
        f=max(0,min(1,(u-tl)/.5)); f=f**1.7
        px=lerp(px,X+262,f); py=lerp(py,G-178,f); ta=lerp(ta,1.32,f); g=ease(f); arms=((lerp(arms[0][0],1.36,g),lerp(.5,-.05,g)),(lerp(arms[1][0],1.5,g),-.1*g)); mood=1 if f<1 else 2
        front=(X+S-118*f,lerp(AY,AY-34,f),.9*f); back=(lerp(back[0],X+96,f),lerp(back[1],AY-34,f),lerp(back[2],.9,f))
    cg=person(c,px,py,ta,[front,back],arms,mood); return q,p,cg
# ---------- scenes ----------
def s_title(c,t):
    bg(c); T=1.15; S=180; v=2*S/T; stop=3.1; td=min(t,stop); px=-120+v*td
    if t<stop:
        ph=td/T; fs=[]
        for o in(0,.5):
            f=(ph+o)%1
            if f<.5: fs.append((px+S/2-2*S*f,AY,0))
            else: k=(f-.5)*2; fs.append((px-S/2+S*ease(k),AY-46*math.sin(math.pi*k),.35*math.cos(math.pi*k)))
        sw=math.sin(2*math.pi*ph+1.57); person(c,px,AY-286,.04,fs,((-.5*sw,.35),(.5*sw,.35)))
    else:
        k=ramp(t,stop,stop+.35); ph=stop/T; fs=[]
        for o in(0,.5):
            f=(ph+o)%1; x=S/2-2*S*f if f<.5 else -S/2+S*ease((f-.5)*2); fs.append((px+lerp(x,0 if o==0 else -8,k),AY,0))
        wv=ramp(t,3.5,3.9)*(1-ramp(t,5,5.4)); person(c,px,AY-lerp(286,302,k),.04*(1-k),fs,((.12+2.5*wv,.25+(.35+.3*math.sin(t*11))*wv),(-.12,.25)))
    a=ramp(t,.6,1.3); text(c,'The race to',1010,410,104,INK,'b',a=a); text(c,'stay upright',1010,525,104,INK,'b',a=a); text(c,'How your body catches a fall',1014,605,46,MUTE,'m',a=ramp(t,1.3,2))
def s_cg(c,t):
    bg(c); X=960; x=26*math.sin((t-4.6)*1.9)*ramp(t,4.6,5.6); cx,cy=stand(c,X,x,t=t); a=ramp(t,.9,1.5); cgdot(c,cx,cy,a)
    card(c,'Center of gravity','The middle of your body\u2019s weight',CG,ramp(t,.5,1))
    caps(c,t,[(1.4,4.8,'Standing still, it stays right above your feet.'),(5,9,'You always sway a little. That is normal.')])
def s_cap(c,t):
    bg(c); X=820; u=.35*max(0,min(1,(t-2.3)/3)); x,q,_=at(S1,u); cx,cy=stand(c,X,x,1 if 2.3<t else 0,t); wind(c,X,t-1.9)
    if t>2.3:
        gap=q-x
        if t>9: gap=99+75*math.sin((t-9)*2.1)
        cgdot(c,cx,cy); gx=cx; q2=gx+gap; a=ramp(t,2.3,2.8)
        line(c,[(gx,G),(q2,G)],CAP,7,a*.7); ring(c,q2,1.25,a); arrow(c,cx+26,cy,cx+26+gap*1.25,cy,CG,11,a)
        if t>9: text(c,'speed',cx+50+gap*1.25,cy+14,38,CG,'m',a=ramp(t,9,9.5))
    card(c,'Capture point','Where your fall is heading',CAP,ramp(t,5,5.5))
    caps(c,t,[(.5,2.9,'Then something gives you a shove.'),(3.1,5.2,'You start to tip. Slow it down.'),(5.5,8.8,'If you keep going, this is the spot you must catch.'),(9,12.5,'Move faster, and it jumps farther ahead.')])
R_IN=skia.Rect.MakeXYWH(930,250,860,560)
def duo(c,draw,X=500):
    bg(c); draw(c,False); line(c,[(X+110,G-60),(930,700)],0xFFCDBFA4,4,1,(10,12)); inset(c,lambda k:draw(k,True),R_IN,X+22,G-28,3.3)
def edges(c,X,a): 
    for e in(HEEL+4,B-1): line(c,[(X+e,G-34),(X+e,G+34)],INK,2.2,a,(5,5))
def s_cop(c,t):
    X=500; x=58*(ramp(t,1.6,3)-ramp(t,4,5.2))-26*(ramp(t,5.2,6.2)-ramp(t,7.2,8.2)); p=max(HEEL+6,min(B-4,x*1.3))
    def d(k,z):
        stand(k,X,x,t=t)
        if z: edges(k,X,ramp(t,7.6,8.1)); tri(k,X+p,.62,ramp(t,.7,1.2))
        else: tri(k,X+p,.9,ramp(t,.7,1.2))
    duo(c,d); card(c,'Foot pressure','Where the ground pushes up on you',COP,ramp(t,.4,.9))
    caps(c,t,[(1.3,4.1,'Lean forward, and it slides to your toes.'),(4.5,7.3,'Lean back, and it slides to your heel.'),(7.6,10.5,'You steer it with your ankles, but it can never leave your foot.')])
def s_chase(c,t):
    X=500; u=max(0,(t-2)/14); x,q,p=at(S2,u)
    def d(k,z):
        cx,cy=stand(k,X,x,1 if .05<u<.5 else 0,t); s=.62 if z else .8
        if z: edges(k,X,.6)
        a=ramp(t,1.9,2.3); tri(k,X+p,s,1); ring(k,X+q,s,a)
    duo(c,d); wind(c,X,t-1.6)
    a=ramp(t,.3,.8); card(c,'The chase','To stop a fall, the pressure must get in front',INK,a)
    c.drawCircle(1222,212,15,P(CAP,7)); text(c,'Capture point',1250,225,36,CAP,'m'); arrow(c,1522,230,1522,194,COP,8); text(c,'Foot pressure',1544,225,36,COP,'m')
    caps(c,t,[(1,3.9,'A small push. The fall heads for your toes.'),(4.1,6.4,'Your ankle presses down. The pressure gives chase.'),(6.7,13.5,'Once it gets in front, it drives the fall back.')])
def s_delay(c,t):
    bg(c); X=700; u=.36*max(0,min(1,(t-1.8)/8)); x=45*math.sinh(w*u); q=45*math.exp(w*u); th=math.asin(x/338); cx,cy=stand(c,X,x,1 if t>2 else 0,t); wind(c,X,t-1.4)
    px,py=X+302*math.sin(th),AY-302*math.cos(th); hx,hy=px+math.sin(th)*260,py-math.cos(th)*260
    route=[(X,AY),(px,py),(hx,hy),(px,py),(lerp(px,X,.8),lerp(py,AY,.8))]
    k=(t-2)/5.4
    if 0<k<1:
        seg=[302,260,260,238]; tot=sum(seg); dd=k*tot
        def pos(d):
            i=0
            while i<3 and d>seg[i]: d-=seg[i]; i+=1
            f=max(0,min(1,d/seg[i])); return lerp(route[i][0],route[i+1][0],f),lerp(route[i][1],route[i+1][1],f)
        line(c,[(X,AY),(px,py),(hx,hy)],0xFFFFFFFF,7,.75)
        for j in range(12): c.drawCircle(*pos(max(0,dd-j*9)),18-j*1.2,P(0xFF00A08F,a=1-j/12))
        c.drawCircle(*pos(dd),9,P(0xFFFFFFFF))
    if k>=1: c.drawCircle(*route[4],46+6*math.sin(t*9),P(0xFF00A08F,8,.9))
    if t>1.8:
        for j in range(1,7):
            uj=j*.06
            if uj<u: ring(c,X+45*math.exp(w*uj),.8,.22)
        ring(c,X+q,1.25); tri(c,X,.9)
    # bar
    bx,by,bw=1120,470,640; a=ramp(t,1.2,1.7); text(c,'Message to brain and back',bx,by-22,38,0xFF00756B,'m',a=a); c.drawRoundRect(skia.Rect.MakeXYWH(bx,by,bw,30),15,15,P(0xFFE3D8C3,a=a)); f=max(0,min(1,k))
    if f>.03: c.drawRoundRect(skia.Rect.MakeXYWH(bx,by,bw*f,30),15,15,P(0xFF00A08F,a=a))
    text(c,'Distance the fall has run',bx,by+118,38,CAP,'m',a=a); c.drawRoundRect(skia.Rect.MakeXYWH(bx,by+140,bw,30),15,15,P(0xFFE3D8C3,a=a)); g=q/45/3.1
    if t>1.8: c.drawRoundRect(skia.Rect.MakeXYWH(bx,by+140,bw*min(1,g),30),15,15,P(CAP,a=a))
    card(c,'Reaction time','The moment before your body can respond',0xFF00756B,ramp(t,.4,.9))
    caps(c,t,[(1,4.4,'You sense the fall. A message races to your brain.'),(4.6,7.3,'Then it runs back down to your muscles.'),(7.5,11.5,'All that time, the fall is speeding up.')])
def s_step(c,t):
    bg(c); X=700; u=max(0,min(.5,(t-2)/9)) if t<6.5 else .5+(t-6.5)/3
    q,p,cg=stepper(c,X,u,.5,SQ); wind(c,X,t-1.6)
    if t>2: ring(c,X+q,1.25)
    tri(c,X+p,.9)
    toe=1-ramp(t,5,5.6); line(c,[(X+B,G-50),(X+B,G+50)],INK,4,toe*ramp(t,1,1.5),(8,8)); text(c,'toes',X+B,G+84,32,INK,'m','c',a=toe*ramp(t,1,1.5)*(1 if t<2 else 0 if q>40 else 1))
    card(c,'The catching step','Put a foot where the fall is heading',INK,ramp(t,.4,.9))
    caps(c,t,[(1.2,4.3,'A bigger push. The capture point passes your toes.'),(4.5,6.9,'Ankles cannot save you now, so you step.'),(7.1,11,'Foot under the fall. Caught.')])
def s_split(c,t):
    bg(c); u=max(0,(t-1.8)/8) if t<7.0 else .65+(t-7.0)/2.2
    for i,(R,tl,fall,lab,col) in enumerate(((SQ,.5,False,'Quick step',CG),(SS,.65,True,'Slow step',COP))):
        x0=i*960; c.save(); c.clipRect(skia.Rect.MakeXYWH(x0,0,960,H)); X=x0+250
        c.drawRoundRect(skia.Rect.MakeLTRB(x0+390,G-8,x0+890,G+14),10,10,P(0xFF8FB3D9))
        q,p,cg=stepper(c,X,u,tl,R,fall=fall); wind(c,X,t-1.4)
        if t>1.8 and not(fall and u>.9): ring(c,min(X+q,x0+930),1.1)
        text(c,lab,x0+90,140,64,col,'b',a=ramp(t,.3,.8)); c.restore()
    line(c,[(960,70),(960,G-20)],0xFFD3C3A6,5)
    caps(c,t,[(.6,3.6,'The same push, twice.'),(3.9,7.3,'One step lands a split second later.'),(7.9,12,'The fall outran the foot.')])
def s_age(c,t):
    bg(c); X=640; c.save(); stand(c,X,8*math.sin(t*1.5),t=t); c.restore(); x=8*math.sin(t*1.5)
    it=[(1.2,'Senses','The inner ear and joints send a fuzzier signal',(X+x*1.6+8,280),CAP),(3.2,'Nerves','Messages travel more slowly',(X+x*1.3,455),0xFF00A08F),(5.2,'Muscles','The fast fibers shrink, so force builds late',(X+x*.3,745),COP),(7.2,'Feet','Weaker toes give you less to push with',(X+30,848),0xFFB07A10)]
    for i,(t0,h,s,(hx,hy),col) in enumerate(it):
        a=ramp(t,t0,t0+.5)
        if a<=0: continue
        y=275+i*150; c.drawCircle(hx,hy,36+5*math.sin(t*4+i),P(col,8,a)); line(c,[(hx+46,hy),(930,y-14)],col,3.5,a*.7); c.drawCircle(950,y-14,12,P(col,a=a)); text(c,h,985,y,54,col,'b',a=a); text(c,s,985,y+50,36,INK,'m',a=a)
    caps(c,t,[(.5,7.4,'With age, every part of this relay can slow a little.'),(7.9,12,'Each delay is small. Together, they decide the race.')])
def s_help(c,t):
    bg(c); i=int(min(2,t//4.4)); k=t-i*4.4; fade=ramp(k,0,.35)*(1-(ramp(k,4.05,4.4) if i<2 else 0))
    if i==0:
        X=900; c.drawRoundRect(skia.Rect.MakeLTRB(1110,560,1610,G),8,8,P(0xFFC9A77C)); c.drawRoundRect(skia.Rect.MakeLTRB(1090,535,1630,567),8,8,P(0xFF9B7B55)); l=ramp(k,.5,1.3); x=7*math.sin(k*3)*l
        person(c,X+x,AY-302,.01*x/4,[(X,AY,0),(X-8+70*l,AY-120*l,.25*l)],((.12+.85*l,.25+.35*l),(-.12-.3*l,.3)),0)
        h=('Practice balance','Stand on one leg, next to a counter')
    elif i==1:
        X=940; ph=(k-.5)%1.75; r=(1-(1-min(1,ph/.38))**2) if ph<.9 and k>.5 else 1-ease((ph-.9)/.8) if k>.5 else 0
        line(c,[(X-235,G-4),(X-235,500)],0xFF9B7B55,18); line(c,[(X-235,705),(X-60,705)],0xFF9B7B55,22); line(c,[(X-70,705),(X-70,G-4)],0xFF9B7B55,18)
        px=lerp(X-150,X,r); py=lerp(660,AY-302,r); ta=.75*math.sin(math.pi*min(1,r*1.0))*.75+.02
        person(c,px,py,ta,[(X,AY,0),(X-8,AY,0)],((.9-.75*r,.7-.4*r),(.7-.8*r,.6)),0)
        h=('Train quick legs','Stand up fast, sit down slowly')
    else:
        on=ramp(k,1.0,1.3); lx=1390; b=skia.Path(); b.moveTo(lx-60,330); b.lineTo(lx+60,330); b.lineTo(lx+420,G); b.lineTo(lx-620,G); b.close(); c.drawPath(b,P(0xFFFFE08A,a=.5*on))
        line(c,[(lx,0),(lx,250)],0xFF6B6F7C,6); b=skia.Path(); b.moveTo(lx-34,250); b.lineTo(lx+34,250); b.lineTo(lx+74,332); b.lineTo(lx-74,332); b.close(); c.drawPath(b,P(0xFF4E5568)); c.drawCircle(lx,338,22,P(0xFFFFF1B8 if on>.5 else 0xFFB9BBC2))
        rx=1120+900*ramp(k,1.3,2.1); c.drawRoundRect(skia.Rect.MakeLTRB(rx,G-12,rx+250,G+6),6,6,P(0xFFB3504A)); line(c,[(rx+6,G-8),(rx-14,G-32),(rx-4,G-44)],0xFFB3504A,9)
        T=1.15;S=170; tw=max(0,k-1.7); px=640+2*S/T*tw; fs=[]; am=ramp(k,1.5,1.9); ph=tw/T+.25
        for o in(0,.5):
            f=(ph+o)%1
            if f<.5: fs.append((px+(S/2-2*S*f)*am,AY,0))
            else: z=(f-.5)*2; fs.append((px+(-S/2+S*ease(z))*am,AY-46*math.sin(math.pi*z)*am,.3*math.cos(math.pi*z)*am))
        sw=math.sin(2*math.pi*ph+1.57)*am; person(c,px,AY-lerp(302,286,am),.03*am,fs,((.1-.5*sw,.35),(-.1+.5*sw,.35)))
        h=('Clear the path','Fewer trips means fewer races to win')
    if fade<1: c.drawRect(skia.Rect.MakeWH(W,G+20 if False else H),P(BG,a=1-fade))
    card(c,h[0],h[1],CG,fade); 
    if i<1: caps(c,k,[(.4,4.3,'You can tip the race in your favor.')])
    elif i==1: caps(c,k,[(.4,4.3,'Quick, strong legs land the step in time.')])
    else: caps(c,k,[(.4,4.8,'Good light and clear floors prevent the push.')])
def s_end(c,t):
    bg(c); X=560; wv=ramp(t,1,1.5); stand(c,X,5*math.sin(t*1.6),t=t,arms=((.12+2.5*wv,.25+(.35+.3*math.sin(t*9))*wv),(-.12,.25)))
    text(c,'Staying upright',900,420,100,INK,'b',a=ramp(t,.3,.9)); text(c,'is a race.',900,530,100,INK,'b',a=ramp(t,.3,.9)); text(c,'You can train for it.',904,630,60,CG,'b',a=ramp(t,1.6,2.2))
    a=ramp(t,2.4,3); text(c,'A simplified teaching model, not medical advice.',W/2,965,34,MUTE,'m','c',a=a); text(c,'Had a fall, or newly unsteady? See a clinician.',W/2,1018,38,INK,'m','c',a=a)
SC=[('title',s_title,6),('cg',s_cg,9),('cap',s_cap,12.5),('cop',s_cop,10.5),('chase',s_chase,13.5),('delay',s_delay,11.5),('step',s_step,11),('split',s_split,12),('age',s_age,12),('help',s_help,13.6),('end',s_end,7)]
def frame(c,f,d,t):
    f(c,t); a=max(1-ramp(t,0,.3),ramp(t,d-.3,d))
    if a>0: c.drawRect(skia.Rect.MakeWH(W,H),P(BG,a=a))
def surf():
    arr=np.zeros((H,W,4),np.uint8); return arr,skia.Surface(arr,colorType=skia.kBGRA_8888_ColorType)
def render(name):
    _,f,d=next(s for s in SC if s[0]==name); arr,s=surf(); tmp=f'out/tmp_{name}.mp4'
    pr=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    with s as c:
        for i in range(round(d*FPS)): frame(c,f,d,i/FPS); s.flushAndSubmit() if hasattr(s,'flushAndSubmit') else None; pr.stdin.write(arr.tobytes())
    pr.stdin.close()
    if pr.wait()==0: os.rename(tmp,f'out/{name}.mp4')
    else: sys.exit('ffmpeg failed '+name)
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    if sys.argv[1]=='sheet':
        from PIL import Image
        ims=[]
        for a in sys.argv[3:]:
            n,t=a.split(':'); _,f,d=next(s for s in SC if s[0]==n); arr,s=surf()
            with s as c: frame(c,f,d,float(t))
            ims.append(Image.fromarray(arr[:,:,[2,1,0]]).resize((960,540),Image.LANCZOS))
        sh=Image.new('RGB',(1930,550*((len(ims)+1)//2)))
        for i,m in enumerate(ims): sh.paste(m,((i%2)*970,(i//2)*550))
        sh.save(sys.argv[2])
    else: [render(n) for n in sys.argv[1:]]
