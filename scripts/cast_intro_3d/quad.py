"""Kitten and puppy built from the approved 3D sheets. Facing -Y, feet at z=0, metres."""
import sys; from px import *
from PIL import Image
LEGS=('FL','FR','BL','BR')
C=dict(cat=dict(base='#8D92A8',cream='#F6F3EF',dark='#565E7E',blush='#EF9A92',pink='#F0817A'),
       dog=dict(base='#DE9C55',cream='#F6E3C8',dark='#5E2C18',blush='#EE8F78',pink='#F0817A'))
def build(kind):
    cat=kind=='cat'; c={k:lin(v) for k,v in C[kind].items()}; rng=np.random.default_rng(3); T='CHR_Cat' if cat else 'CHR_Dog'
    if cat:
        HC=np.array([0,-.075,.345]); hr=(.140,.118,.110); nk=np.array([0,-.052,.228]); hipy,chy=.085,-.045; bz=.155; br=(.074,.066,.066)
        lx=dict(F=.050,B=.055); ly=dict(F=-.062,B=.098); pr=(.037,.047,.028); lr=.034
        eye=dict(x=.060,z=-.010,rx=.044,rz=.050)
    else:
        HC=np.array([0,-.115,.420]); hr=(.146,.132,.140); nk=np.array([0,-.088,.292]); hipy,chy=.120,-.070; bz=.197; br=(.100,.095,.088)
        lx=dict(F=.070,B=.074); ly=dict(F=-.090,B=.140); pr=(.050,.062,.036); lr=.047
        eye=dict(x=.066,z=.016,rx=.044,rz=.050)
    # ---------- bones
    B={'root':((0,.15,0),(0,.05,0),None),'hip':((0,hipy,bz),(0,hipy-.06,bz),'root'),'chest':((0,.01,bz),(0,chy-.02,bz+.02),'hip'),'head':(tuple(nk),tuple(HC),'chest')}
    for l in LEGS:
        s=1 if l[1]=='R' else -1; k=l[0]; x=s*lx[k]; y=ly[k]; top=bz-.01 if k=='F' else bz-.025; my=y+(.012 if k=='F' else -.012); mz=top*.48
        B[l+'up']=((x,y,top),(x,my,mz),'chest' if k=='F' else 'hip'); B[l+'lo']=((x,my,mz),(x,y,pr[2]),l+'up'); B[l+'paw']=((x,y,pr[2]),(x,y-.04,pr[2]),l+'lo')
    tl=[(0,.150,.165),(-.035,.195,.180),(-.055,.222,.225),(-.058,.222,.275),(-.075,.205,.320),(-.105,.195,.335)] if cat else [(0,.205,.245),(0,.245,.275),(0,.262,.315),(0,.258,.355),(0,.240,.385)]
    for i in range(len(tl)-1): B[f'tail{i}']=(tl[i],tl[i+1],f'tail{i-1}' if i else 'hip')
    e0=np.array([.082,.005,.062]) if cat else np.array([.122,.018,.078]); e1=np.array([.132,-.002,.172]) if cat else np.array([.196,-.006,-.034])
    for s,n in((-1,'earL'),(1,'earR')): B[n]=(tuple(HC+e0*(s,1,1)),tuple(HC+e1*(s,1,1)),'head')
    arm=armature(T+'_Rig',B); bn=list(B); ix={b:i for i,b in enumerate(bn)}
    def W(n,d):
        w=np.zeros((n,len(bn)))
        for k,v in d.items(): w[:,ix[k]]=v
        return w
    P=Part(); st=np.array
    # ---------- torso
    if cat: tor=union([ell((0,chy,bz+.012),br),ell((0,.02,bz-.004),(.066,.085,.057)),ell((0,hipy,bz-.002),(.070,.066,.064)),cone((0,-.045,.19),nk+(0,.002,.012),.055,.046)],[.04,.04,.04])
    else: tor=union([ell((0,chy,bz+.012),br),ell((0,.03,bz),(.088,.12,.078)),ell((0,hipy,bz+.003),(.094,.088,.084)),cone((0,-.07,.24),nk+(0,.004,.012),.074,.060)],[.05,.05,.05])
    ctop=nk[2]-.005
    def pt(p,n):
        x,y,z=p.T; col=np.tile(c['base'],(len(p),1)); col=col*(1-.16*ss(bz,bz-.07,z))[:,None]
        if cat:
            u=y+.35*np.abs(x)**1.2; st_=ss(.25,.75,.5+.5*np.sin((u-.012)*2*np.pi/.062))*ss(bz+.0,bz+.045,z)*ss(-.045,-.01,y)*ss(.085,.05,np.abs(x)); col=mixc(col,c['dark'],st_*.85)
        jag=.010*np.sin(z*210)+.006*np.sin(z*470+1)
        ch=ss(.060 if cat else .078,.040 if cat else .058,np.abs(x)+jag*1.0+.35*np.maximum(0,ctop-.075-z))*ss(-.03,-.06,y)*ss(bz-.075,bz-.05,z) if cat else ss(.076,.056,np.abs(x)+jag+.3*np.maximum(0,ctop-.10-z))*ss(-.04,-.08,y)
        col=mixc(col,c['cream'],ch); return mixc(col,c['cream'],ss(-.55,-.85,n[:,2])*.9)
    def wt(p): h=ss(.055,-.025,p[:,1]); return W(len(p),{'hip':1-h,'chest':h})
    v,t,n=surface(P,tor,.0045,pt,wt)
    fl=lambda p,m:np.stack([p[:,0]*1.5,np.where(p[:,1]<chy-.02,.15,1.),np.full(len(p),-.55)-(p[:,1]<chy-.02)*.7],1)
    Ls=1. if cat else 1.1
    fur(P,v,t,n,pt,wt,fl,22000 if cat else 28000,lambda p:(.020+.012*ss(-.03,-.08,p[:,1])*ss(.04,0,np.abs(p[:,0])))*Ls,.0050*Ls,.24,rng,var=.05)
    # ---------- legs
    for l in LEGS:
        s=1 if l[1]=='R' else -1; k=l[0]; h,m_,_=B[l+'up']; h=st(h);m_=st(m_); a=st(B[l+'lo'][1]); paw=a+(0,-.35*pr[1],0); fs=[cone(h,m_,lr*1.28 if k=='F' else lr*1.18,lr*1.04),cone(m_,a+(0,0,.012),lr*1.04,lr*.98),ell(paw+(0,0,0),pr)]
        ks=[.02,.022]
        if k=='B': fs.append(ell(h+(0,-.004,-.012),(lr*1.35,lr*1.75,lr*1.75))); ks.append(.03)
        for q in(-1.05,-.36,.36,1.05): fs.append(ell(paw+(q*pr[0]*.62,-pr[1]*(.80-.16*abs(q)),-pr[2]*.12),(pr[0]*.33,pr[1]*.36,pr[2]*.74))); ks.append(.0045)
        leg=union(fs,ks); f0=leg
        def leg(p,f0=f0): return np.maximum(f0(p),-p[:,2]+.0)      # flat sole
        leg.box=f0.box; sock=(.074 if cat else .078)
        def pl(p,n,sock=sock):
            z=p[:,2]+.006*np.sin(np.arctan2(p[:,1]-a[1],p[:,0]-a[0])*7)+.003*np.sin(np.arctan2(p[:,1]-a[1],p[:,0]-a[0])*17); w=ss(sock+.006,sock-.006,z); g=ss(.0,-.8,n[:,2])
            return mixc(np.tile(c['base'],(len(p),1))*(1-.10*ss(bz,.05,p[:,2]))[:,None],c['cream'],w)
        def wl(p,l=l,k=k,h=h,m_=m_):
            z=p[:,2]; up=ss(m_[2]-.022,m_[2]+.022,z); pw=ss(pr[2]+.022,pr[2]-.004,z); return W(len(p),{l+'up':up,l+'lo':(1-up)*(1-pw),l+'paw':(1-up)*pw})
        v,t,n=surface(P,leg,.0036,pl,wl)
        fur(P,v,t,n,pl,wl,lambda p,m:np.stack([p[:,0]*0,p[:,1]*0+.12,p[:,2]*0-1],1),9500,.0165*Ls,.0043*Ls,.22,rng,mask=lambda p:ss(pr[2]*1.15,pr[2]*1.9,p[:,2]),var=.05)
        # pads under the paw
        for q,(dx,dy,r) in enumerate([(0,.16,.42),(-.56,-.38,.19),(-.2,-.62,.20),(.2,-.62,.20),(.56,-.38,.19)]):
            o=ball(f'{T}_Pad{l}{q}',paw+(dx*pr[0],dy*pr[1],-pr[2]*1.0+.0035),(pr[0]*r*(1.25 if q==0 else 1),pr[1]*r*.9,.0048),MAT(T+'_Pad','#F08A80' if cat else '#6B3A28',.6),seg=20); rigid(o,arm,l+'paw')
    # ---------- tail
    tp=st(tl); rr=[.024,.029,.034,.037,.034,.020] if cat else [.030,.036,.034,.026,.010]
    tail=union([cone(tp[i],tp[i+1],rr[i],rr[i+1]) for i in range(len(tp)-1)],[.012]*(len(tp)-2)); seg=np.linalg.norm(np.diff(tp,axis=0),axis=1); cum=np.r_[0,np.cumsum(seg)]
    def tpar(p):
        d=[];tt=[]
        for i in range(len(tp)-1):
            e=tp[i+1]-tp[i]; u=np.clip(((p-tp[i])@e)/(e@e),0,1); d.append(np.linalg.norm(p-tp[i]-u[:,None]*e,axis=1)); tt.append(i+u)
        j=np.argmin(d,0); return np.array(tt)[j,np.arange(len(p))]
    tn=len(tp)-1; tc0=3.35 if cat else 2.35
    def ptl(p,n): u=tpar(p)+.14*np.sin(np.arctan2(p[:,1]-.2,p[:,0])*9+p[:,2]*300); col=np.tile(c['base'],(len(p),1)); return mixc(col,c['cream'],ss(tc0-.12,tc0+.12,u))
    def wtl(p):
        u=tpar(p); w=np.zeros((len(p),len(bn)))
        for i in range(tn): w[:,ix[f'tail{i}']]=np.clip(1-np.abs(np.clip(u,.5,tn-.5)-(i+.5)),0,1)
        return w
    tdir=np.gradient(tp,axis=0)
    def ftl(p,m): u=tpar(p); return np.stack([np.interp(u,np.arange(len(tp)),tdir[:,i]) for i in range(3)],1)*20
    v,t,n=surface(P,tail,.004,ptl,wtl); fur(P,v,t,n,ptl,wtl,ftl,8500 if cat else 6500,.034 if cat else .028,.0060,.38,rng,var=.05)
    # ---------- head
    H=HC; E=[]
    if cat: hf=[ell(H,hr),ell(H+(-.066,-.030,-.042),(.066,.070,.052)),ell(H+(.066,-.030,-.042),(.066,.070,.052)),ell(H+(0,-.098,-.044),(.040,.030,.028)),ell(H+(0,-.060,-.070),(.052,.046,.034))]; hk=[.045,.045,.03,.03]
    else: hf=[ell(H,hr),ell(H+(-.064,-.030,-.055),(.074,.078,.060)),ell(H+(.064,-.030,-.055),(.074,.078,.060)),ell(H+(0,-.128,-.046),(.062,.052,.038)),ell(H+(0,-.085,-.092),(.062,.058,.042))]; hk=[.05,.05,.04,.035]
    skull=union(hf,hk)
    mz_=-.052 if cat else -.066; mw=.034 if cat else .066; mh=.040 if cat else .050
    def mout(s_,o):
        x=mw*s_*(1 if o else .8); top=mz_+(.012 if cat else .020)*np.abs(s_)**1.8-(.004*np.exp(-(s_/.16)**2)); bot=top-(mh*(1-np.abs(s_)**2.6)**.62 if o else .0022*(1-s_**4)+.0004)
        return x+H[0],top+H[2],bot+H[2]
    def inm(p):   # inside the open mouth
        s_=np.clip((p[:,0]-H[0])/mw,-1,1); _,a_,b_=mout(s_,1); return (np.abs(p[:,0])<mw)*(p[:,1]<H[1]-.05)*ss(b_-.004,b_+.002,p[:,2])*ss(a_+.003,a_-.003,p[:,2])
    ex,ez,erx,erz=eye['x'],eye['z'],eye['rx'],eye['rz']
    def eyed(p): return np.minimum(*[np.hypot((p[:,0]-s*ex)/erx,(p[:,2]-H[2]-ez)/erz)+(p[:,1]>H[1]-.02)*9 for s in(-1,1)])
    def phd(p,n,furry=False):
        x,y,z=(p-H).T; ax=np.abs(x); col=np.tile(c['base'],(len(p),1)); j=.004*np.sin(x*260)+.003*np.sin(x*590+z*300)
        fr=ss(-.01,-.05,y)
        if cat:
            col=col*(1+.10*ss(.02,.09,z)*fr)[:,None]
            # white lower face, rising between the eyes
            low=ss(-.012,-.034,z+j-.25*np.maximum(0,.055-ax)*1.2+.30*np.maximum(0,ax-.085)); br_=ss(.020,.008,ax+.10*np.maximum(0,z+.02)+j)*ss(.035,-.01,z)
            col=mixc(col,c['cream'],np.maximum(low,br_*.9)*ss(.0,-.035,y)); 
            f_=ss(-.02,-.05,y)+ss(.0,.05,z)*(y>-.06)
            for x0,w0,z0,z1,sl in((0,.0085,.052,.125,0),(.027,.0085,.048,.120,.16),(-.027,.0085,.048,.120,.16)):
                xx=x-np.sign(x0)*(np.abs(x0)+sl*(z-.05)); ww=w0*np.clip((z-z0)/.03,0,1)*1.0; col=mixc(col,c['dark'],ss(ww+.0025,ww-.0025,np.abs(xx)+j*.4)*ss(z0-.004,z0+.004,z)*(y>-.13)*(y<.06)*.8)
            bl=np.exp(-(((ax-.094)/.024)**2+((z+.047)/.017)**2))*ss(.02,-.02,y)
        else:
            low=ss(-.020,-.046,z+j-.42*np.maximum(0,.060-ax)+.35*np.maximum(0,ax-.075)); br_=ss(.016,.006,ax+j)*0
            pa=ss(1.12,1.0,np.hypot((x-.070)/.052,(z-.040)/.070)+j*6)*fr; col=mixc(col,c['dark']*1.35,pa)
            col=mixc(col,c['cream'],low*ss(.02,-.02,y)); bl=np.exp(-(((ax-.098)/.026)**2+((z+.040)/.019)**2))*ss(.02,-.02,y)
        col=mixc(col,c['blush'],np.clip(bl*.95,0,.85)); return col if furry else mixc(col,lin('#5A1210'),inm(p))
    def wh(p): return W(len(p),{'head':1.})
    def fh(p,m):
        q=p-H-(0,-.13,-.03); d=q.copy(); d[:,2]*=np.where(q[:,2]>0,1.4,.7); d[:,0]*=1.3; back=ss(-.03,.05,p[:,1]-H[1]); d[:,2]=d[:,2]*(1-back)-.12*back; return d*12
    v,t,n=surface(P,skull,.0040,phd,wh)
    clear=lambda p:ss(1.02,1.14,eyed(p))*(1-inm(p))*(1-inm(p+(0,0,-.006)))*ss(.020,.034 if cat else .046,np.hypot(p[:,0],(p[:,2]-H[2]-(-.030 if cat else -.028)))+(p[:,1]>H[1]-.05)*9)
    def cheek(p): q=p-H; return ss(.06,.115,np.abs(q[:,0]))*ss(.01,-.04,q[:,2])*ss(.07,.0,q[:,1])
    fur(P,v,t,n,lambda p,n:phd(p,n,True),wh,fh,30000,lambda p:(.012+.004*ss(-.06,.03,p[:,1]-H[1])+(.016 if cat else .004)*cheek(p))*Ls,lambda p:(.0036+.002*cheek(p))*Ls,.20,rng,mask=clear,var=.045)
    if cat: fur(P,v,t,n,lambda p,n:phd(p,n,True),wh,lambda p,m:np.stack([np.sign(p[:,0])*1.,p[:,1]*0+.25,p[:,2]*0-.55],1),900,.036,.010,.38,rng,mask=lambda p:cheek(p)*.5*clear(p),var=.04)
    # forelock
    def lock(base,dirs,L,w,col,bone='head',curl=0):
        for (bx,by,bz_),(dx,dy,dz),l_ in zip(base,dirs,L):
            b=H+st((bx,by,bz_)); d=st((dx,dy,dz),float); d/=np.linalg.norm(d); f=cone(b,b+d*l_*.55,w,w*.72); g=cone(b+d*l_*.55,b+d*l_+st((np.sign(dx)*.25*l_,-.1*l_,-.08*l_)),w*.72,w*.10); q=union([f,g],[.004]); cc=lin(col)
            surface(P,q,.0024,lambda p,n:np.tile(cc,(len(p),1))*(1+1.6*np.clip((p-b)@d,0,1))[:,None],lambda p:W(len(p),{bone:1.}))
    if cat: lock([(-.022,-.035,.098),(-.008,-.045,.100),(.008,-.045,.100),(.022,-.035,.098),(0,-.02,.105)],[(-.7,-.5,.75),(-.25,-.7,.9),(.3,-.7,.9),(.8,-.4,.7),(.35,-.2,1)],[.034,.040,.044,.036,.040],.0085,'#767F9C')
    else: lock([(-.030,-.035,.125),(-.012,-.045,.128),(.010,-.045,.128),(.028,-.035,.125),(.004,-.015,.132)],[(-.8,-.4,.55),(-.35,-.5,.95),(.35,-.5,1.),(.95,-.4,.7),(.5,-.1,1.1)],[.058,.074,.086,.074,.080],.0145,'#E29A48')
    # ---------- ears
    for s,nm in((-1,'earL'),(1,'earR')):
        a=H+e0*(s,1,1); b=H+e1*(s,1,1); d=(b-a)/np.linalg.norm(b-a)
        if cat:
            fw=st([s*.30,-1,.12]); fw=fw-d*(fw@d); fw/=np.linalg.norm(fw); L_=np.linalg.norm(b-a)
            ear=cut(cone(a-d*.012,b,.068,.013,(fw,.38)),cone(a-d*.004+fw*.026,b-d*.022+fw*.010,.056,.0075,(fw,.55)),.004)
            def pe(p,n,a=a,b=b,fw=fw,d=d):
                q=p-a; u=(q@d)/L_; r=np.linalg.norm(q-np.outer(q@d,d)-np.outer(q@fw,fw),axis=1); lim=(.056+(.0075-.056)*np.clip((u*L_+.004)/(L_-.014),0,1)); inn=ss(lim*1.04,lim*.93,r)*((n@fw)>.12)*(u<.93)
                return mixc(np.tile(c['base'],(len(p),1)),c['pink'],inn)
        else:
            sd=np.cross(d,(0,1,0)); sd/=np.linalg.norm(sd); ear=union([cone(a+d*.0,a+(b-a)*.45,.038,.072,(sd,.50)),cone(a+(b-a)*.45,b,.072,.086,(sd,.46)),],[.03])
            def pe(p,n,a=a,d=d,sd=sd): u=(p-a)@d; return np.tile(c['dark']*1.12,(len(p),1))*(1+.28*ss(.05,.2,u))[:,None]
        def we(p,a=a,d=d,nm=nm): u=ss(-.005,.05,(p-a)@d); return W(len(p),{'head':1-u,nm:u})
        v,t,n=surface(P,ear,.0032,pe,we)
        if cat:
            fur(P,v,t,n,pe,we,lambda p,m,d=d:np.tile(d,(len(p),1)),4200,.013,.0042,.14,rng,mask=lambda p,pe=pe:(pe(p,np.tile(fw,(len(p),1)))[:,0]<.3)*1.,var=.04)
            # pale fluff at the inner edge
            for q in range(9):
                bp=a+st([-s*(.034-.004*q),0,.0])*1+d*(.004+.006*q)+fw*.010; dd=st([s*(.5+.05*q),0,.75])+fw*.45; dd/=np.linalg.norm(dd); surface(P,cone(bp,bp+dd*(.034-.0015*q),.0046,.0006),.0016,lambda p,n:np.tile(lin('#C9CBD8'),(len(p),1)),lambda p:W(len(p),{'head':.6,nm:.4}))
        else: fur(P,v,t,n,pe,we,lambda p,m,d=d:np.tile(d,(len(p),1)),9000,.028,.0062,.15,rng,var=.07)
    body=finish(P,T+'_Body',mat_vcol(T+'_Fur',.85,.12,.25),arm,bn)
    # ---------- face
    em=[]
    for s in(-1,1):
        p=st([[s*ex,-1.,H[2]+ez]]); 
        for _ in range(80): p[:,1]+=np.maximum(skull(p),-.01)*.8
        g=st([(skull(p+np.eye(3)[i]*.02)-skull(p-np.eye(3)[i]*.02))[0] for i in range(3)]); g/=np.linalg.norm(g); yaw=math.atan2(g[0],-g[1])*.80; pit=-math.asin(np.clip(g[2],-1,1))*.6
        R=np.array(Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(pit,3,'X')); m=eye_mat(f'{T}_Eye{"L" if s<0 else "R"}',*(('#B4660F','#FBB327','#5A2E08') if cat else ('#4A2210','#8A4A22','#1E0D06')),lid=('#8089A8' if cat else ('#D9954A' if s<0 else '#6E3820')),line='#1B1412',ir=.70 if cat else .66,pr=.50 if cat else .48,liner=.80)
        th=.022; o=ball(f'{T}_Eye{"L" if s<0 else "R"}',p[0]-R@st([0,-1,0])*(th*.42),(erx,th,erz),m,R,64,True); rigid(o,arm,'head'); em.append(m)
        # brow
        bz_=ez+erz+(.013 if cat else .012); pts=st([[s*(ex-.026),-1,H[2]+bz_+.002],[s*(ex-.004),-1,H[2]+bz_+.013],[s*(ex+.022),-1,H[2]+bz_+.004]])
        for _ in range(80): pts[:,1]+=np.maximum(skull(pts),-.01)*.8
        o=tube(f'{T}_Brow{"L" if s<0 else "R"}',pts-(0,.0035,0),[.0035,.0068,.0030],MAT(T+'_Brow','#474E6B' if cat else '#6A3416',.85)); rigid(o,arm,'head')
    def onface(x,z): 
        p=st([[x,-1.,H[2]+z]])
        for _ in range(80): p[:,1]+=np.maximum(skull(p),-.01)*.8
        return p[0]
    nz=-.032 if cat else -.030; p=onface(0,nz); nr=(.0135,.009,.0095) if cat else (.034,.024,.021)
    o=ball(T+'_Nose',p+(0,.001,0),nr,MAT(T+'_Nose','#EE7F78' if cat else '#4A2418',.35 if cat else .28,.5),seg=32); rigid(o,arm,'head')
    if cat:   # small V under the nose
        o=tube(T+'_Lip',[p+(0,.002,-.008),onface(0,mz_+.002)-(0,.001,0)],.0014,MAT(T+'_Lip','#8A4A4A',.7)); rigid(o,arm,'head')
    mo=patch(T+'_Mouth',skull,mout,MAT(T+'_MouthIn','#6E1512' if cat else '#45120E',.55),off=.0022); mo.vertex_groups.new(name='head').add(range(len(mo.data.vertices)),1,'REPLACE'); attach(mo,arm)
    # tongue
    def ton(s_,o): w_=mw*(.62 if cat else .40); x=w_*s_; bot=mz_-mh*(.95 if cat else 1.0)*(1-np.abs(s_*.5)**2.6)**.62; hh=(.018 if cat else .030)*(np.sqrt(np.clip(1-s_**2,0,1))); b_=np.minimum(bot+.0035,bot+.0035); return x,(b_+hh*o+.0005)+H[2],b_+H[2]
    tg=patch(T+'_Tongue',skull,ton,MAT(T+'_TongueM','#F07A78',.4,.4),off=.0040); tg.vertex_groups.new(name='head').add(range(len(tg.data.vertices)),1,'REPLACE'); attach(tg,arm)
    if not cat:
        p=onface(0,mz_-.036); tt=ball(T+'_TongueOut',p+(0,-.004,-.020),(.0235,.0085,.040),MAT(T+'_TongueM','#F07A78',.4,.4),np.array(Matrix.Rotation(math.radians(-10),3,'X'))); rigid(tt,arm,'head')
        tl_=tube(T+'_TongueLine',[p+(0,-.0128,.008),p+(0,-.0145,-.018),p+(0,-.0165,-.034)],.0011,MAT(T+'_TLine','#D65A5C',.6)); rigid(tl_,arm,'head')
        ln=tube(T+'_SmileTop',[onface(x,mz_+.020*abs(x/mw)**1.8-.004*math.exp(-(x/mw/.16)**2))-(0,.0052,0) for x in np.linspace(-mw*1.10,mw*1.10,15)],.0021,MAT(T+'_Lip','#3A150C',.7),sub=3); rigid(ln,arm,'head')
        o=tube(T+'_Lip2',[onface(0,nz-.018)-(0,.001,0),onface(0,mz_)-(0,.002,0)],.0017,MAT(T+'_Lip','#3A150C',.7)); rigid(o,arm,'head')
    if cat:
        for s in(-1,1):
            for q in range(3): p=onface(s*.078,-.042-.012*q); o=tube(f'{T}_Whisk{s}{q}',[p,p+(s*.045,-.012,.012-.010*q),p+(s*.090,-.004,.006-.022*q)],[.0008,.0006,.0003],MAT(T+'_Whisk','#F4F4F8',.5),6); rigid(o,arm,'head')
    # ---------- collar and bell or tag
    rc=.0545 if cat else .073; a_=np.linspace(0,2*np.pi,49)[:-1]; tilt=.20; cc=nk+(0,.0,-.004 if cat else .0); hc=.0085 if cat else .012; pf=[(-1,.0),(-.8,.005),(0,.0065),(.8,.005),(1,.0),(1,-.008),(-1,-.008)]
    V=[];Q=[]
    for i,an in enumerate(a_):
        for (h_,o_) in pf: r=rc+o_; V.append(cc+(r*math.cos(an)*(1.05),r*math.sin(an)*(1.0),h_*hc+r*math.sin(an)*tilt))
    k=len(pf)
    for i in range(48):
        for j in range(k): j2=(j+1)%k;i2=(i+1)%48; Q.append((i*k+j,i2*k+j,i2*k+j2,i*k+j2))
    o=mesh(T+'_Collar',st(V),st(Q),[MAT(T+'_CollarM','#6B2F92' if cat else '#1F6FD0',.5,.4)]); co=o
    rigid(o,arm,'chest'); bp=cc+(0,-rc-.012,-rc*tilt-hc-(.013 if cat else .022))
    if cat:
        gd=MAT(T+'_Bell','#E8A414',.28,.6,metal=.55); rigid(ball(T+'_BellBall',bp,(.0185,.0185,.0185),gd),arm,'chest'); rigid(tube(T+'_BellRim',[bp+(.0188*math.cos(q),.0188*math.sin(q),-.001) for q in np.linspace(0,2*math.pi,17)],.0016,gd,8,4),arm,'chest')
        dk=MAT(T+'_BellHole','#3A2205',.6); rigid(ball(T+'_BellH',bp+(0,-.0165,-.005),(.0036,.003,.0036),dk,seg=16),arm,'chest'); rigid(ball(T+'_BellS',bp+(0,-.0145,-.0115),(.0014,.004,.0070),dk,seg=16),arm,'chest')
    else:
        gd=MAT(T+'_Tag','#FFD21A',.25,.6,metal=.15,coat=.5); rigid(ball(T+'_TagD',bp,(.0215,.0085,.0215),gd),arm,'chest'); rigid(tube(T+'_TagRing',[bp+(.007*math.cos(q),0,.024+.008*math.sin(q)) for q in np.linspace(0,2*math.pi,13)],.0022,gd,8,3),arm,'chest')
    A=dict(arm=arm,eyes=em,mouth=mo,tongue=tg,B={k:(st(v[0]),st(v[1]),v[2]) for k,v in B.items()},pr=pr,H=HC,nk=nk,bz=bz,hipy=hipy,kind=kind)
    return A
_m={}
def MAT(n,*a,**k):
    if n not in _m: _m[n]=mat(n,*a,**k)
    return _m[n]

# ---------------- posing
def Tr(v): return Matrix.Translation(Vector(v))
def Rx(a): return Matrix.Rotation(a,4,'X')
def Ry(a): return Matrix.Rotation(a,4,'Y')
def Rz(a): return Matrix.Rotation(a,4,'Z')
def about(p,R): return Tr(p)@R@Tr(-Vector(p))
def aim(h,t,h2,t2,keep=.55):
    """Matrix moving bone h->t onto h2->t2, stretching along the bone and slimming a little."""
    h,t,h2,t2=map(Vector,(h,t,h2,t2)); a=t-h;b=t2-h2; s=b.length/a.length; q=a.rotation_difference(b).to_matrix().to_4x4()
    u=a.normalized(); S=Matrix.Scale(s,4,u); w=max(.75,min(1.3,s**(-keep*.5))); 
    S=S@Matrix.Scale(w,4)@Matrix.Scale(1/w,4,u); return Tr(h2)@q@S@Tr(-h)
def pose(A,at=(0,0,0),yaw=0,pitch=0,roll=0,bend=0,sit=0,lift=0,squash=1,head=(0,0,0),headoff=(0,0,0),feet=None,tail=(0,0),ears=(0,0),pawrot=None,knee=None):
    """sit 0..1 blends standing to sitting. head=(yaw,pitch,roll) radians. feet: leg -> foot position in body space.
    pitch>0 raises the chest. bend curves the spine. ears=(swing out, back)."""
    B=A['B']; M={}; s=sit; dog=A['kind']=='dog'; k=1.32 if dog else 1.
    root=Tr(at)@Rz(yaw)@Matrix.Diagonal((squash**-.5,squash**-.5,squash,1)); M['root']=root
    hip=Vector(B['hip'][0]); P=pitch+s*math.radians(50); body=Tr((0,-.015*k*s,lift-s*.070*k))@about(hip,Ry(roll)@Rx(-P)); M['hip']=root@body
    ch=Vector(B['chest'][0]); body2=body@about(ch,Rx(-bend-s*math.radians(14))); M['chest']=root@body2
    nk=Vector(A['nk']); yw,pt,rl=head; np_=body2@nk; hd=Tr(np_+Vector(headoff)+Vector((0,-.01*k*s,.004*k*s)))@Rz(yw)@Rx(pt)@Ry(rl)@Tr(-nk); M['head']=root@hd
    for n,sg in(('earL',-1),('earR',1)): M[n]=M['head']@about(B[n][0],Ry(sg*-ears[0])@Rx(ears[1]))
    F=dict(feet or {}); pr=A['pr']
    for l in LEGS:
        sg=1 if l[1]=='R' else -1; h,m,_=B[l+'up']; a=Vector(B[l+'lo'][1]); top=(body2 if l[0]=='F' else body)@Vector(h); st0=Vector(a)
        if l[0]=='F': sp=Vector((a.x*.86,-.075*k,pr[2]))
        else: sp=Vector((sg*.088*k,-.028*k,pr[2]))
        ft=st0.lerp(sp,s)
        if l in F and F[l] is not None: ft=Vector(F[l])
        if l[0]=='B' and s>0: top=top.lerp(Vector((sg*.066*k,.060*k,.066*k)),s)
        L1=(Vector(m)-Vector(h)).length;L2=(a-Vector(m)).length; d=(ft-top); D=d.length
        if D<L1+L2: # bend the joint
            c=(L1*L1-L2*L2+D*D)/(2*D*1.0001); hh=math.sqrt(max(0,L1*L1-c*c)); fw=Vector((0,.9 if l[0]=='F' else -1,.05)) ; 
            if l[0]=='B' and s>.5: fw=Vector((sg*.35,-.8,.8))
            if knee and l in knee: fw=Vector(knee[l])
            u=d/D; fw=(fw-u*fw.dot(u)).normalized(); md=top+u*c+fw*hh
        else: md=top+d*(L1/(L1+L2))
        M[l+'up']=root@aim(h,m,top,md); M[l+'lo']=root@aim(m,a,md,ft); R=(pawrot or {}).get(l,Matrix()); M[l+'paw']=root@Tr(ft)@R@Tr(-a)
    side,up=tail; cur=M['hip']@about(B['tail0'][0],Rx(s*math.radians(28 if not dog else 34)+up)@Rz(side)) ; n=sum(k_.startswith('tail') for k_ in B)
    M['tail0']=cur
    for i in range(1,n): cur=cur@about(B[f'tail{i}'][0],Rz(side*.55)@Ry(side*.35)@Rx(up*.35)); M[f'tail{i}']=cur
    setbones(A['arm'],M)
def face(A,gx=0,gz=0,lid=0,happy=0,mouth=1):
    for m in A['eyes']: eyeset(m,gx,gz,lid,happy)
    for o in(A['mouth'],A['tongue']): o.data.shape_keys.key_blocks['closed'].value=1-mouth
