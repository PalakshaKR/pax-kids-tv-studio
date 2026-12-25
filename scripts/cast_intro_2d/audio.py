import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt
SR=48000;D=12.0;n=int(SR*D);rg=np.random.default_rng(4)
mus=np.zeros((n,2));fx=np.zeros((n,2))
def put(b,x,t,g=1,p=0):
    i=int(t*SR);x=x[:max(0,n-i)];b[i:i+len(x),0]+=x*g*np.cos((p+1)*np.pi/4)*1.2;b[i:i+len(x),1]+=x*g*np.sin((p+1)*np.pi/4)*1.2
T=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def marimba(m,d=.7):
    t=T(d);f=hz(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*18)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*40))*np.minimum(1,t*600)
def pluck(m,d=.9):
    N=int(SR/hz(m));b=rg.uniform(-1,1,N);b=np.convolve(b,np.ones(5)/5,'same');k=int(d*SR);o=np.zeros(k)
    for i in range(0,k,N):
        s=b[:min(N,k-i)];o[i:i+len(s)]=s;b=.5*(b+np.roll(b,1))*.992
    return o*np.minimum(1,(k-np.arange(k))/2000)
def bass(m,d=.45):
    t=T(d);f=hz(m);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*4)*np.minimum(1,t*200)
def shaker(): t=T(.07);return bp(rg.normal(size=len(t)),5000,11000)*np.exp(-t*60)
def bongo(f): t=T(.22);return np.sin(2*np.pi*(f*t+18*(1-np.exp(-t*30))/10))*np.exp(-t*20)
B=.5
CH=[(48,[60,64,67]),(53,[60,65,69]),(55,[59,62,67]),(48,[60,64,67]),(53,[60,65,69]),(55,[59,62,67])]
MEL=[[72,None,76,79,None,76,79,84],[81,None,77,81,None,84,81,77],[79,None,74,79,83,None,79,74],[76,79,84,None,79,76,72,None],[77,81,84,None,86,84,81,77],[79,83,86,88]]
for b,(r,c) in enumerate(CH):
    t0=b*4*B; last=b==5
    for k in range(4):
        if last and k>1: break
        put(mus,bass(r-12 if k%2==0 else r-5),t0+k*B,.30)
        for j,m in enumerate(c): put(mus,pluck(m+0),t0+k*B+B/2+j*.012,.16,.3);
        put(mus,bongo(210 if k%2 else 150),t0+k*B,.22,-.3)
        if k%2: put(mus,bongo(290),t0+k*B+.25,.14,-.3)
    for k in range(4 if last else 8):
        put(mus,shaker(),t0+k*B/2,.10 if k%2 else .06,.4)
        m=MEL[b][k]
        if m: put(mus,marimba(m),t0+k*B/2,.30,-.15);put(mus,marimba(m-12),t0+k*B/2,.10,-.15)
for j,m in enumerate([48,60,64,67,72,76,84]): put(mus,marimba(m,1.0)+.6*pluck(m,1.0),11.0+j*.018,.24,(j-3)*.15)
# --- effects
def rustle(d=.35): t=T(d);return bp(rg.normal(size=len(t)),1800,7500)*np.sin(np.pi*t/d)**1.5*(.5+.5*np.abs(np.sin(t*70)))
def whoosh(d=.4): t=T(d);x=rg.normal(size=len(t));return (bp(x,400,1400)*(1-t/d)+bp(x,1200,4200)*(t/d))*np.sin(np.pi*t/d)**2
def boing(f=300,d=.28): t=T(d);return np.sin(2*np.pi*(f*t+ -f*.9*t*t))*np.exp(-t*12)
def thud(): t=T(.18);return np.sin(2*np.pi*(95*t-120*t*t))*np.exp(-t*24)
def bell(): t=T(.7);return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in[(3150,.6,7),(4720,.4,9),(6890,.3,13)])
def pop(): t=T(.09);return np.sin(2*np.pi*(480*t+3200*t*t))*np.exp(-t*30)
def spark(k): t=T(.4);return np.sin(2*np.pi*hz(88+[0,4,7,12,16,19][k%6])*t)*np.exp(-t*11)
def bark():
    t=T(.17);f=520*np.exp(-((t-.05)/.09)**2)+260;ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(ph*k)/k**.8 for k in range(1,16))+.5*rg.normal(size=len(t));x=1.0*bp(x,600,1300)+.6*bp(x,1700,2900)
    return x*np.minimum(1,t*150)*np.exp(-(t/.10)**3)*.8
def chirp(f,k):
    o=np.zeros(int(.5*SR))
    for i in range(k): t=T(.07);i0=int(i*.1*SR);o[i0:i0+len(t)]+=np.sin(2*np.pi*(f*t+f*1.6*t*t*(1 if i%2 else -1)))*np.sin(np.pi*t/.07)**2
    return o
fr=lambda f:f/24
amb=bp(rg.normal(size=n),300,2500)*.006;fx+=amb[:,None]
for t,f,k,p in[(.1,2900,3,.7),(2.0,3300,2,-.7),(3.4,2700,3,.5),(5.3,3100,2,-.6),(7.5,2900,4,.7),(10.4,3300,3,-.7)]: put(fx,chirp(f,k),t,.035,p)
for c in[45,89,134,178,221]: put(fx,rustle(.45),fr(c)-.24,.24);put(fx,whoosh(.42),fr(c)-.22,.12)
put(fx,rustle(.3),.0,.22,.3);put(fx,rustle(.35),fr(5),.3,.3);put(fx,whoosh(.45),fr(5),.22);put(fx,boing(330),fr(17),.12);put(fx,thud(),fr(17),.5)
for u in(45+7,45+15):put(fx,boing(420,.18),fr(u)-.02,.07);put(fx,thud(),fr(u),.3)
put(fx,whoosh(.5),fr(60),.2)
for k in range(6):put(fx,spark(k),fr(61)+k*.07,.05)
put(fx,rustle(.3),fr(89),.25,-.4);put(fx,whoosh(.4),fr(95),.2);put(fx,thud(),fr(106),.32)
for k in range(5):put(fx,bell(),fr(107)+k*.13,.09*(1-.13*k),.1)
for u in(3,7):put(fx,thud(),fr(134+u),.3,-.4)
put(fx,whoosh(.4),fr(142),.22);put(fx,thud(),fr(154),.5,.2);put(fx,bark(),fr(158)-.38,.33,.2);put(fx,bark(),fr(158)-.14,.38,.2)
for k in range(12):put(fx,spark(k),fr(180)+k*.075,.045,(k%3-1)*.5)
for k,u in enumerate((221,223,225,226,227)):put(fx,pop(),fr(u+3),.12,(k-2)*.3)
for k in range(8):put(fx,spark(k),fr(231)+k*.06,.05,(k%3-1)*.5)
put(fx,whoosh(.4),fr(247),.13);put(fx,thud(),fr(260),.35)
# --- narrator, cut line by line onto the shots
vo=np.frombuffer(subprocess.run('ffmpeg -v error -i audio/vo.mp3 -af loudnorm=I=-16:TP=-2 -ar 48000 -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32)
V=np.zeros(n)
for a,b,t in[(.04,1.42,.36),(1.49,2.70,2.17),(2.77,4.28,3.86),(4.36,5.80,6.03),(5.88,7.72,7.55),(7.80,10.03,9.50)]:
    s=vo[int(a*SR):int(b*SR)].copy();k=int(.012*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int(t*SR);V[i:i+len(s)]+=s[:n-i]
env=np.sqrt(np.convolve(V**2,np.ones(4800)/4800,'same'));duck=1-.5*np.clip(env/.05,0,1)
mix=mus*.62*duck[:,None]+fx*.85+V[:,None]*1.05
fo=int(.35*SR);mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix=np.tanh(mix*.95);mix=mix/np.abs(mix).max()*.8
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i - -af loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000 -t 12 audio/mix.wav'.split(),input=mix.astype(np.float32).tobytes())
