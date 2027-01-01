"""Synthesizes the soundtrack of film 2 with numpy. Writes sci/out/a.wav."""
import numpy as np, wave
import film_science
from film_general import SC
sr=44100; D=[s[2] for s in SC]; N=sum(round(d*30) for d in D)/30; st={}; t=0
for n,_,d in SC: st[n]=t; t+=round(d*30)/30
a=np.zeros(int(N*sr)+sr); r=np.random.default_rng(2)
def add(x,t,g): i=int(t*sr); e=min(len(a),i+len(x)); a[i:e]+=g*x[:max(0,e-i)]
def note(f,d,dec=5): x=np.arange(int(d*sr))/sr; return (np.sin(2*np.pi*f*x)+.25*np.sin(4*np.pi*f*x)*np.exp(-6*x)+.1*np.sin(8*np.pi*f*x)*np.exp(-12*x))*np.exp(-dec*x/d)*np.minimum(1,x/.006)
def pad(f,d): x=np.arange(int(d*sr))/sr; e=np.minimum(1,np.minimum(x/1.2,(d-x)/1.4)); return sum(np.sin(2*np.pi*f*k*x+i) for i,k in enumerate((1,1.003,.997)))*e
m=lambda n:440*2**((n-69)/12)
ch=[(48,55,64,71),(45,52,60,67),(41,48,57,64),(43,50,59,62)]
bar=4.0; i=0
while i*bar<N:
    c=ch[i%4]
    for n in c: add(pad(m(n),min(bar+1.4,N-i*bar+.5)),i*bar,.018)
    for j in range(8):
        if r.random()<.62: add(note(m(c[r.integers(1,4)]+12),1.3),i*bar+j*.5,.05)
    i+=1
def whoosh(): 
    n=int(.7*sr); x=np.convolve(r.normal(size=n),np.ones(24)/24,'same'); return x*np.sin(np.linspace(0,np.pi,n))**2
def thud(f=75): x=np.arange(int(.35*sr))/sr; return np.sin(2*np.pi*f*np.exp(-3*x)*x)*np.exp(-13*x)
for n,o in (('xi',1.0),('ankle',1.6),('tau',2.5),('step',1.6),('split',1.4)): add(whoosh(),st[n]+o,.42)
for n,o,g in (('step',7.5,.4),('split',5.8,.35),('split',7.0,.35),('split',8.1,.5)): add(thud(),st[n]+o,g)
add(note(m(76),1.5),st['step']+11.2,.13); add(note(m(83),1.8),st['step']+11.4,.13)
a=a[:int(N*sr)]; f=int(2*sr); a[-f:]*=np.linspace(1,0,f); a*=.6/abs(a).max()
w=wave.open('sci/out/a.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes()); print(N)
