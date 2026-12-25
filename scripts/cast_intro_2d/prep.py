# split sprites into layers, fill what moving parts uncover, paint blink variants
import cv2,numpy as np,json,os
os.makedirs('lay',exist_ok=True)
def L(n): return cv2.imread(f'spr/{n}.png',-1)
def S(n,i):
    k,l,st,_=cv2.connectedComponentsWithStats((i[...,3]>60).astype(np.uint8)); big=1+np.argmax(st[1:,4]); keep=(l==big)
    for j in range(1,k):
        if st[j,4]>4000: keep|=(l==j)
    i=i.copy(); i[...,3][cv2.dilate(keep.astype(np.uint8),np.ones((5,5)))==0]=0
    cv2.imwrite(f'lay/{n}.png',i)
def mask(sh,p,grow=0):
    m=np.zeros(sh[:2],np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],255,cv2.LINE_AA)
    return m
def part(im,p):
    o=im.copy(); o[...,3]=(o[...,3].astype(int)*mask(im.shape,p)//255).astype(np.uint8); return o
def fill(im,removed,fills=(),edges=()):
    """erase polygon `removed`, repaint flat colours and ink edge lines inside it"""
    m0=mask(im.shape,removed); m=m0/255.; o=im.astype(float); a=o[...,3]*(1-m)
    def paint(k,col):
        nonlocal a
        k=k*m; 
        for c in range(3): o[...,c]=np.where(a+k*255>0,(o[...,c]*a*(1-k)+col[2-c]*255*k)/np.maximum(a*(1-k)+255*k,1e-3),o[...,c])
        a=a*(1-k)+255*k
    for poly,col in fills: paint(mask(im.shape,poly)/255.,col)
    for e in edges:
        ln=np.zeros(m.shape,np.uint8); cv2.polylines(ln,[np.array(e,np.int32)],False,255,9,cv2.LINE_AA); paint(ln/255.,(8,6,8))
    o[...,3]=a; return np.clip(o,0,255).astype(np.uint8)
def blink(im,eyes,skin=None):
    o=im.copy(); h=np.zeros(im.shape[:2],np.uint8)
    for (cx,cy,rx,ry,ang) in eyes: cv2.ellipse(h,((cx,cy),(2*rx+22,2*ry+22),ang),255,-1)
    sm=cv2.inpaint(o[...,:3],h,9,cv2.INPAINT_TELEA); sm=cv2.GaussianBlur(sm,(0,0),7)
    if skin:
        h[:]=0
        for (cx,cy,rx,ry,ang) in eyes: cv2.ellipse(h,((cx,cy-2),(2*rx+17,2*ry+17),ang),255,-1)
        sm[:]=np.median(im[skin[1]-6:skin[1]+6,skin[0]-6:skin[0]+6,:3].reshape(-1,3),0)
    w=cv2.GaussianBlur(h,(0,0),2)[...,None]/255.; o[...,:3]=(o[...,:3]*(1-w)+sm*w).astype(np.uint8)
    for (cx,cy,rx,ry,ang) in eyes:
        t=np.linspace(.1*np.pi,.9*np.pi,24); r=np.deg2rad(ang); x=np.cos(t)*rx; y=np.sin(t)*ry*.42+ry*.1
        cv2.polylines(o,[np.c_[cx+x*np.cos(r)-y*np.sin(r),cy+x*np.sin(r)+y*np.cos(r)].astype(np.int32)],False,(14,10,12,255),9,cv2.LINE_AA)
    return o
P=L('Paxy_6'); arm=[(0,95),(100,95),(105,150),(114,160),(125,149),(144,151),(143,168),(131,190),(128,215),(134,222),(138,240),(151,248),(164,280),(173,305),(193,330),(204,350),(205,376),(192,410),(173,436),(160,445),(90,360),(50,260),(0,225)]
S('paxy_arm',part(P,arm))
S('paxy_base',fill(P,arm,[([(108,138),(110,165),(118,200),(128,228),(150,250),(172,300),(215,300),(215,138)],(62,24,20)),([(138,232),(146,262),(166,300),(195,340),(215,345),(215,250)],(255,190,140)),([(150,450),(172,395),(188,345),(215,345),(215,450)],(222,20,18))],[[(110,138),(110,165),(118,200),(130,230),(148,268),(172,308),(196,338)],[(188,342),(172,395),(158,436)]]))
S('paxy_blink',blink(cv2.imread('lay/paxy_base.png',-1),[(243,243,40,46,-12),(369,267,36,42,-8)],(300,215)))
P=L('Prag_6'); arm=[(0,155),(78,155),(93,200),(100,202),(108,186),(122,190),(119,215),(115,238),(146,284),(166,303),(177,308),(190,328),(208,346),(213,380),(210,425),(186,428),(150,402),(118,382),(119,350),(70,285),(45,262),(0,260)]
S('prag_arm',part(P,arm))
S('prag_base',fill(P,arm,[([(106,160),(72,215),(44,262),(20,310),(60,430),(230,430),(200,330),(150,160)],(66,34,24)),([(130,215),(120,245),(180,320),(215,350),(215,250)],(250,180,130)),([(160,335),(150,400),(190,440),(220,440),(215,345),(185,322)],(240,40,160))],[[(104,170),(76,222),(46,262)]]))
S('prag_blink',blink(cv2.imread('lay/prag_base.png',-1),[(247,247,42,46,-8),(381,262,36,43,-4)],(315,235)))
P=L('Cat_7'); arm=[(60,220),(150,222),(180,226),(206,243),(214,270),(213,300),(205,320),(213,335),(241,380),(273,418),(292,432),(286,475),(265,505),(245,512),(222,508),(190,478),(172,455),(150,428),(112,372),(60,330)]
S('cat_arm',part(P,arm))
S('cat_base',fill(P,arm,[([(186,226),(196,290),(300,290),(300,220)],(133,146,178)),([(196,288),(202,325),(236,380),(280,425),(300,420),(300,288)],(250,247,244)),([(270,420),(235,440),(214,500),(230,520),(300,520),(300,430)],(120,133,166))],[[(190,228),(196,290),(203,325),(240,380),(275,420),(292,432)],[(262,425),(232,450),(214,495)]]))
S('cat_blink',blink(cv2.imread('lay/cat_base.png',-1),[(309,256,52,58,-8),(508,291,54,60,-8)]))
P=L('Dog_11'); arm=[(0,335),(112,340),(150,352),(166,368),(178,385),(190,372),(205,400),(206,470),(205,525),(178,534),(150,538),(100,500),(20,460)]
S('dog_arm',part(P,arm))
S('dog_base',fill(P,arm,[([(150,352),(172,430),(168,540),(215,540),(215,360)],(233,146,52))],[[(152,358),(170,420),(170,480),(176,536)]]))
S('dog_blink',blink(cv2.imread('lay/dog_base.png',-1),[(238,190,42,46,8),(412,237,42,50,6)]))
# butterfly front
P=L('Butterfly_0')
def ell(cx,cy,rx,ry,a=0): 
    return cv2.ellipse2Poly((int(cx),int(cy)),(int(rx),int(ry)),int(a),0,360,6).tolist()
polys=[ell(394,331,146,136),ell(394,545,70,124),[(235,0),(380,0),(400,220),(345,220),(300,100),(235,95)],[(400,0),(570,0),(570,95),(490,95),(445,220),(400,220)],[(333,640),(450,640),(450,735),(333,735)],
 [(338,462),(332,512),(300,548),(262,552),(240,528),(245,498),(285,482),(330,455)],[(450,455),(500,482),(540,498),(545,528),(522,552),(490,552),(450,512)]]
def body(P,polys,arms,ant):
    m=np.zeros(P.shape[:2],np.uint8)
    for p in polys: m=np.maximum(m,mask(P.shape,p))
    o=P.copy(); o[...,3]=(o[...,3].astype(int)*m//255).astype(np.uint8)
    w=P.copy(); h=np.zeros(m.shape,np.uint8)
    for p in arms: h=np.maximum(h,mask(P.shape,p))
    h=cv2.dilate((h>20).astype(np.uint8)*255,np.ones((9,9)))
    h[P[...,3]<250]=0
    w[...,:3]=cv2.inpaint(w[...,:3],h,7,cv2.INPAINT_TELEA)
    for p in ant: w[...,3][mask(P.shape,p)>0]=0
    return o,w
o,w=body(P,polys,polys[5:7],polys[2:5]); S('bf0_body',o); S('bf0_wings',w)
P=L('Butterfly_5')
arm=[(148,275),(230,285),(232,318),(222,352),(262,408),(282,425),(272,448),(245,446),(192,400),(172,366),(132,345)]
polys=[ell(357,308,139,133,20),ell(272,505,92,72,-50),[(275,0),(365,0),(385,190),(350,190),(340,95),(275,95)],[(490,60),(580,60),(580,160),(510,150),(440,205),(385,205)],[(120,560),(200,540),(270,570),(262,650),(120,660)],
 [(348,452),(368,440),(412,500),(440,528),(432,568),(405,574),(378,560),(352,500)]]
o,w=body(P,polys+[arm],polys[5:]+[arm],polys[2:5]); 
S('bf5_arm',part(P,arm)); S('bf5_wings',w)
o2=fill(o,arm,[([(215,270),(215,350),(262,410),(300,425),(300,270)],(255,216,40))],[[(219,296),(224,350),(250,392),(284,424)]]); S('bf5_body',o2)
for n in ['Paxy_11','Prag_8','Prag_11','Cat_13','Dog_12','Prag_0','Prag_1','Prag_2','Prag_3','Prag_4','Cat_11']:
    im=L(n)
    if n=='Prag_11': im[785:,:300][...,3][im[785:,:300][...,:3].min(2)>150]=0
    S(n,im)
def T(ns,out):
    R=[]
    for n in ns:
        s=cv2.imread(f'lay/{n}.png',-1).astype(float);a=s[...,3:]/255;im=(s[...,:3]*a+np.array([90,200,60])*(1-a)).astype(np.uint8)
        R.append(cv2.copyMakeBorder(im,0,840-im.shape[0],0,800-im.shape[1],cv2.BORDER_CONSTANT))
    cv2.imwrite(out,np.vstack([np.hstack(R[i:i+4]) for i in range(0,len(R),4)])[::2,::2])
T(['paxy_base','paxy_arm','prag_base','prag_arm','cat_base','cat_arm','dog_base','dog_arm','bf0_body','bf0_wings','bf5_body','bf5_wings','paxy_blink','prag_blink','cat_blink','dog_blink'],'/tmp/w/lay.png')
