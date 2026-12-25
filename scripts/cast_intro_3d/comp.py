"""Layers -> finished frames. python comp.py <outdir> <frames a-b[:step]>"""
import cv2,numpy as np,sys,os,math
from multiprocessing import Pool
cv2.setNumThreads(1); CUT=[0,45,89,134,178,221,288]; W,H=1920,1080
def rd(p):
    a=cv2.imread(p,-1)
    if a is None: return None
    if a.shape[1]!=W and 'ti/' not in p and 'logo' not in p: a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
    a=a.astype(np.float32)/255; return a
def pre(a): b=a.copy(); b[...,:3]*=b[...,3:]; return b
def over(d,s): return d*(1-s[...,3:])+s[...,:3]
def sm(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def seg(t,a,b): return min(1,max(0,(t-a)/(b-a)))
def back(x,k=2.2): x-=1; return x*x*((k+1)*x+k)+1
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def sway(img,f,amp,mode):
    """gentle leaf movement: mode top = canopy moves more, base = plants move above their roots"""
    w=np.clip((420-yy)/420,0,1)**1.2 if mode=='top' else np.clip((yy-330)/260,0,1)*np.clip((1000-yy)/330,0,1)
    dx=amp*w*(np.sin(xx/170+f*.13)+.5*np.sin(xx/71+yy/90-f*.19)); dy=amp*.45*w*np.sin(xx/120-f*.16+1)
    return cv2.remap(img,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
_c={}
def grade(c):
    c=np.clip(c*np.array([.84,1.0,1.10],np.float32),0,1); return np.clip(c**.93,0,1)
def gr4(a): a=a.copy(); a[...,:3]=grade(a[...,:3]); return a
def plate(s):
    if s not in _c:
        _c.clear(); bg=grade(rd(f'pl/bg{s}.png')[...,:3]); m=rd(f'pl/mid{s}.png'); fg=rd(f'pl/fg{s}.png'); _c[s]=(bg,None if m is None else pre(gr4(m)),pre(gr4(fg)))
    return _c[s]
def rays(f):
    g=np.zeros((H//4,W//4),np.float32); y,x=np.mgrid[0:H//4,0:W//4].astype(np.float32); a=np.arctan2(x-60,y+140)
    for k,(c,w,s) in enumerate(((.25,.035,.9),(.42,.05,1.),(.62,.03,.7),(.80,.06,1.),(1.0,.04,.6))): g+=s*(.75+.25*math.sin(f*.05+k*1.7))*np.exp(-((a-c-.01*math.sin(f*.03+k))/w)**2)
    g*=np.clip(1.15-np.hypot(x-60,y+140)/560,0,1); return cv2.resize(g,(W,H))[...,None]
TI=[(405,300,680,-1),(1430,310,760,-1),(1500,222,720,-1),(480,285,800,-1),(960,930,1040,-1)]; TS=[20,28,28,27,20]
LOGO=rd('logo.png')
def paste(d,im,cx,cy,w,ang=0):
    if w<4: return d
    k=w/im.shape[1]; M=cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),ang,1); src=im
    if k<.6: src=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); k=1
    M=cv2.getRotationMatrix2D((src.shape[1]/2,src.shape[0]/2),ang,k); M[0,2]+=cx-src.shape[1]/2; M[1,2]+=cy-src.shape[0]/2
    L=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR); sh=np.roll(cv2.resize(cv2.GaussianBlur(cv2.resize(L[...,3],(W//4,H//4)),(0,0),3),(W,H)),(12,6),(0,1))[...,None]*.30; d=d*(1-sh); return over(d,L)
COL=[(.25,.80,1.),(.75,.48,1.),(1.,.72,.35),(.35,.85,.5),(.3,.55,1.)]
def frame(f):
    s=max(i for i in range(6) if CUT[i]<=f); t=f-CUT[s]; bg,mid,fg=plate(s); d=sway(sway(bg,f,2.6,'top'),f+9,2.0,'base')
    c=rd(f'ch/c_{f:04d}.png')
    if c is None: c=np.zeros((H,W,4),np.float32)
    # pure shadow has no colour: drop the faint veil the shadow layer leaves over its whole box, keep the real shadow
    a=c[...,3]; dark=np.clip(1-c[...,:3].max(2)*8,0,1); a2=np.clip((a-.17)/.83,0,1)*1.12; c[...,3]=a*(1-dark)+a2*dark; c=pre(c)
    ch=lambda d:over(d,c)
    if s==3: d=ch(over(d,mid))
    elif mid is not None:
        hit=(4,9) if s==0 else (2,7); q=0
        for h in hit+((-2,) if s==0 else ()): 
            u=(t-h)/9.; q+=math.sin(u*14)*math.exp(-u*3)*12 if u>0 else 0
        w=np.clip((1000-yy)/420,0,1); m=cv2.remap(mid,xx+q*w*(1+.4*np.sin(xx/60)),yy+abs(q)*.35*w,cv2.INTER_LINEAR) if abs(q)>.3 else sway(mid,f,2.2,'base')
        front=t>=(10 if s==0 else 9); d=ch(over(d,m)) if front else over(ch(d),m)
    elif s==5:
        r=np.random.default_rng(4); L=np.zeros((H,W,4),np.float32)
        for i in range(70):
            t0=9+r.uniform(0,14); x0=r.uniform(60,1860); sp=r.uniform(4,8); ph=r.uniform(0,6); u=t-t0; col=COL[int(r.integers(5))]; sz=r.uniform(7,13)
            if u<0: continue
            y=-30+sp*u*2.1; x=x0+26*math.sin(u*.12+ph); e=((x,y),(sz*2,max(2,sz*2*abs(math.cos(u*.23+ph)))),math.degrees(u*.1+ph)); cv2.ellipse(L,tuple(map(lambda q:tuple(map(float,q)) if isinstance(q,tuple) else float(q),e)),(*col,1.),-1,cv2.LINE_AA)
        d=over(d,L)
        if LOGO is not None: u=seg(t,7,17); d=paste(d,pre(LOGO),960,200+(1-back(u,1.8))*-340,310,3*math.sin(t*.11))
        d=ch(d)
    else: d=ch(d)
    d=over(d,sway(fg,f*1.1,3,'base')); d=1-(1-d)*(1-rays(f)*np.array([.62,.95,1.])*.15)
    # slow push-in
    z=1+.035*sm(t/(CUT[s+1]-CUT[s])); M=np.array([[z,0,(1-z)*960],[0,z,(1-z)*620]],np.float32); d=cv2.warpAffine(d,M,(W,H),flags=cv2.INTER_LINEAR)
    b=cv2.resize(d,(W//8,H//8),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(np.clip(b-.78,0,1),(0,0),9),(W,H)); d=np.clip(d+b*.35,0,1)
    if s<5 and t>=TS[s]:
        k=t-TS[s]; n=len([x for x in os.listdir('ti') if x.startswith(f'n{s}_')]); im=rd(f'ti/n{s}_{min(k,n-1):02d}.png'); im[...,:3]=np.clip(im[...,:3]*1.08,0,1); x,y,w,_=TI[s]; d=paste(d,pre(im),x,y+4*math.sin(t*.2),w,-3 if s in(0,3) else 3 if s in(1,2) else 0)
    # leaf wipe over each cut
    for q in CUT[1:6]:
        k=f-(q-6)
        if 0<=k<12: 
            w=pre(rd(f'wi/w_{k:02d}.png'))
            if k in(5,6): d=d*0+np.array([.13,.42,.10])
            d=over(d,w)
    v=1-.13*np.clip(np.hypot((xx-960)/960,(yy-540)/540)-.75,0,1)[...,None]; d=d*v
    cv2.imwrite(f'{OUT}/f_{f:04d}.jpg',(np.clip(d,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,97])
OUT=sys.argv[1] if len(sys.argv)>1 else ''
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); F=[]
    for p in sys.argv[2].split(','):
        a,_,st=p.partition(':'); a,_,b=a.partition('-'); F+=range(int(a),int(b or a)+1,int(st or 1))
    with Pool(int(os.environ.get('P','4'))) as p: p.map(frame,F,chunksize=max(1,len(F)//24))
