import cv2,numpy as np
from scipy import ndimage as nd
A='/mnt/project-files/characters/art/CHR_%s_art_2D_v001.png'
def go(c):
    im=cv2.imread(A%c); H,W=im.shape[:2]
    mn=im.min(2).astype(int); sat=im.max(2).astype(int)-mn
    lightbg=(mn>205)&(sat<14)           # white + pale grey floor shadow
    lab,n=nd.label(lightbg)
    edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(edge))
    fg=nd.binary_opening(~bg,iterations=2)
    L,k=nd.label(nd.binary_dilation(fg,iterations=2)); 
    out=[]
    for i,s in enumerate(nd.find_objects(L)):
        m=L[s]==i+1
        if m.sum()<30000: continue
        y0,x0=max(s[0].start-6,0),max(s[1].start-6,0);y1,x1=min(s[0].stop+6,H),min(s[1].stop+6,W)
        out.append((y0,x0,y1,x1,i+1))
    out.sort(key=lambda b:(round(b[0]/600),b[1]))
    print(c,[(j,b[1],b[0],b[3]-b[1],b[2]-b[0]) for j,b in enumerate(out)])
    for j,(y0,x0,y1,x1,i) in enumerate(out):
        I=im[y0:y1,x0:x1].astype(float); M=(L[y0:y1,x0:x1]==i); B=bg[y0:y1,x0:x1]|~M
        d=nd.distance_transform_edt(~B)
        a=np.ones(d.shape); ring=d<=3.5
        dark=np.clip((255-I.max(2))/215.,0,1)
        a[ring]=np.maximum(dark[ring],np.clip((d[ring]-1.5)/2,0,1)); a[B]=0
        a3=np.maximum(a,.02)[...,None]
        C=np.clip((I-(1-a3)*255)/a3,0,255)
        cv2.imwrite(f'spr/{c}_{j}.png',np.dstack([C,a*255]).astype(np.uint8))
for c in ['Paxy','Prag','Cat','Dog','Butterfly']: go(c)
