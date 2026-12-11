from PIL import Image, ImageDraw, ImageFont
import textwrap, sys
W,H=640,360; CAP=120; PAD=20
F=lambda s,b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"%("-Bold" if b else ""),s)
SKY={'aft':((250,226,170),(170,210,235)),'eve':((245,170,110),(120,120,170)),'sun':((250,140,90),(90,70,120)),'cool':((200,220,230),(140,175,205))}
def bg(d,light,horizon=200,bank='left',water=True,reeds=False):
    a,b=SKY[light]
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(b[i]*(1-t)+a[i]*t) for i in range(3)))
    if water:
        wc=(70,130,160) if light in('aft','cool') else (90,90,130)
        d.rectangle([0,horizon,W,H],fill=wc)
        for x in range(0,W,60): d.arc([x,horizon+40+(x%120)//4,x+40,horizon+55+(x%120)//4],200,340,fill=(200,230,240),width=2)
    gc=(110,150,70) if light=='aft' or light=='cool' else (90,110,70)
    if bank=='left': d.polygon([(0,horizon-30),(260,horizon-10),(300,horizon+40),(0,horizon+70)],fill=gc)
    if bank=='right': d.polygon([(W,horizon-30),(W-260,horizon-10),(W-300,horizon+40),(W,horizon+70)],fill=gc)
    if bank=='full': d.rectangle([0,horizon,W,H],fill=gc)
    if reeds:
        for x in range(W-280,W,14): d.line([(x,horizon+40),(x+6,horizon-60-(x%5)*8)],fill=(80,120,60),width=4)
def tree(d,x,y,s=1):
    d.rectangle([x-18*s,y-160*s,x+18*s,y],fill=(110,75,45))
    for dx,dy,r in[(0,-200,80),(-70,-170,60),(70,-170,60),(-40,-240,55),(45,-240,55)]:
        d.ellipse([x+(dx-r)*s,y+(dy-r)*s,x+(dx+r)*s,y+(dy+r)*s],fill=(60,120,60))
    for dx,dy in[(-30,-180),(40,-210),(-60,-150),(20,-150),(60,-170)]:
        d.ellipse([x+(dx-6)*s,y+(dy-6)*s,x+(dx+6)*s,y+(dy+6)*s],fill=(91,42,110))
def monkey(d,x,y,s=1,mood='smile'):
    C=(201,138,75);K=(242,220,184)
    d.arc([x+10*s,y-10*s,x+60*s,y+40*s],180,40,fill=C,width=max(2,int(6*s)))
    d.ellipse([x-22*s,y-10*s,x+22*s,y+45*s],fill=C)
    d.ellipse([x-30*s,y-60*s,x+30*s,y],fill=C)
    d.ellipse([x-20*s,y-45*s,x+20*s,y-5*s],fill=K)
    for ex in(-9,9): d.ellipse([x+(ex-5)*s,y-38*s,x+(ex+5)*s,y-26*s],fill=(40,25,15))
    if mood=='smile': d.arc([x-10*s,y-24*s,x+10*s,y-10*s],20,160,fill=(60,30,20),width=max(1,int(2*s)))
    elif mood=='worry': d.arc([x-8*s,y-16*s,x+8*s,y-6*s],200,340,fill=(60,30,20),width=max(1,int(2*s)))
    else: d.ellipse([x-5*s,y-20*s,x+5*s,y-10*s],fill=(60,30,20))
def croc(d,x,y,s=1,col=(110,139,61),flip=False,flower=False,mood='smile'):
    f=-1 if flip else 1
    d.ellipse([x-90*s,y-25*s,x+90*s,y+25*s],fill=col)
    d.polygon([(x-80*f*s,y),(x-170*f*s,y+5*s),(x-80*f*s,y+18*s)],fill=col)
    sx=x+80*f*s
    d.rounded_rectangle([min(sx,sx+90*f*s),y-18*s,max(sx,sx+90*f*s),y+12*s],radius=int(12*s),fill=col)
    ex=x+75*f*s; d.ellipse([ex-14*s,y-42*s,ex+14*s,y-14*s],fill=col); d.ellipse([ex-6*s,y-36*s,ex+6*s,y-24*s],fill=(240,190,60))
    if mood=='sad': d.line([ex-12*s,y-34*s,ex+12*s,y-30*s],fill=(60,80,40),width=max(2,int(4*s)))
    for k in range(4): d.polygon([(x+(-50+30*k)*s,y-22*s),(x+(-40+30*k)*s,y-34*s),(x+(-30+30*k)*s,y-22*s)],fill=tuple(max(0,c-30) for c in col))
    if flower: d.ellipse([ex-24*f*s-8*s,y-50*s,ex-24*f*s+8*s,y-34*s],fill=(229,127,166))
def arrow(d,a,b,label=''):
    d.line([a,b],fill=(220,30,30),width=4)
    import math; ang=math.atan2(b[1]-a[1],b[0]-a[0])
    for da in(2.6,-2.6): d.line([b,(b[0]+16*math.cos(ang+da),b[1]+16*math.sin(ang+da))],fill=(220,30,30),width=4)
    if label: d.text((min((a[0]+b[0])//2+6,W-110),(a[1]+b[1])//2+6),label,fill=(220,30,30),font=F(16,True))
def frame_box(d,box,label): d.rectangle(box,outline=(220,30,30),width=3); d.text((box[0]+6,box[1]+4),label,fill=(220,30,30),font=F(14,True))
TEAL=(79,138,122)
def S010(d): bg(d,'aft',190); tree(d,140,210,0.7); monkey(d,140,80,0.3); d.ellipse([300,230,310,240],fill=(91,42,110)); frame_box(d,[60,40,330,260],'END FRAME'); arrow(d,(560,320),(380,240),'push in')
def S020(d): bg(d,'aft',400,'none',False)
def S020(d):
    bg(d,'aft',400,'none',False); d.rectangle([0,0,W,H],fill=(70,120,60)); d.rectangle([0,230,W,260],fill=(110,75,45))
    for x,y in[(60,60),(520,40),(580,150),(100,170)]: d.ellipse([x-40,y-40,x+40,y+40],fill=(90,150,80))
    monkey(d,320,215,2.2,'smile')
def S030(d): bg(d,'cool',150); tree(d,80,170,0.8); monkey(d,120,40,0.4,'worry'); croc(d,380,240,1.1,flip=False); arrow(d,(560,330),(430,330),'pan w/ croc')
def S040(d):
    bg(d,'aft',140,'none'); d.ellipse([-80,-60,200,220],fill=(201,138,75)); croc(d,380,250,1.5,flip=True)
    for x,y in[(330,190),(300,150),(270,115)]: d.ellipse([x-7,y-7,x+7,y+7],fill=(91,42,110))
    d.text((20,320),"OTS Monkey -> Croc, then MS Croc",fill=(220,30,30),font=F(15,True))
def S050(d): bg(d,'aft',210); tree(d,90,230,0.6); monkey(d,230,195,0.9); croc(d,420,245,1.0,flip=True); d.text((300,100),"ha ha!",fill=(60,40,20),font=F(22,True)); arrow(d,(120,330),(300,330),'side dolly')
def S060(d): bg(d,'eve',190,'right',True,True); croc(d,200,250,1.0); croc(d,460,250,1.0,TEAL,flip=True,flower=True,mood='smile'); d.ellipse([370,200,382,212],fill=(91,42,110)); frame_box(d,[300,130,630,320],'END FRAME'); arrow(d,(60,60),(230,120),'push in')
def S070(d): bg(d,'eve',190,'right',True,True); croc(d,470,290,0.9,TEAL,flip=True,flower=True); d.text((400,190),"*flop!*",fill=(120,30,60),font=F(22,True)); croc(d,180,250,1.6,mood='sad'); d.text((20,20),"hold on Croc's sad face",fill=(220,30,30),font=F(15,True))
def S080(d): bg(d,'aft',210); tree(d,140,230,0.9); croc(d,400,260,1.1,flip=True); monkey(d,330,200,0.6); arrow(d,(240,90),(320,170),'Monkey drops'); d.text((470,20),"tilt down",fill=(220,30,30),font=F(16,True))
def S090(d): bg(d,'cool',120,'none'); croc(d,320,230,0.8,mood='sad'); monkey(d,300,205,0.35,'smile'); d.text((20,20),"no banks in frame",fill=(220,30,30),font=F(15,True)); frame_box(d,[200,150,440,290],'START'); arrow(d,(450,290),(600,340),'pull back')
def S100(d): bg(d,'cool',300,'none'); monkey(d,320,300,4.2,'worry'); d.text((500,30),"...ting!",fill=(200,150,20),font=F(22,True)); arrow(d,(40,330),(140,280),'push in')
def S110(d): bg(d,'aft',140,'none'); croc(d,320,250,1.3,flip=True); monkey(d,300,210,0.8,'o'); arrow(d,(400,110),(500,170),'turn + pan'); d.text((150,90),"Oh no!",fill=(60,40,20),font=F(22,True))
def S120(d):
    bg(d,'aft',240); tree(d,170,260,1.0); croc(d,470,290,0.9,flip=True)
    pts=[(420,250),(380,150),(320,90),(250,70)]; d.line(pts,fill=(255,255,255),width=3,joint='curve'); monkey(d,330,110,0.5); arrow(d,(580,330),(580,120),'tilt up')
def S130(d): bg(d,'aft',60,'none'); d.rectangle([0,0,W,70],fill=(60,120,60)); croc(d,320,230,1.1,mood='sad')
def S130(d):
    bg(d,'aft',50,'none'); croc(d,330,220,1.1,mood='sad')
    for x,y in[(300,300),(330,280),(360,310)]: d.ellipse([x-6,y-6,x+6,y+6],outline=(230,245,250),width=2)
    d.text((20,20),"HIGH ANGLE from Monkey's branch",fill=(220,30,30),font=F(15,True)); d.text((20,320),"then MS Monkey on branch",fill=(220,30,30),font=F(15,True))
def S140(d): bg(d,'sun',220); d.ellipse([440,150,520,230],fill=(255,200,120)); tree(d,180,240,0.75); monkey(d,180,85,0.35); arrow(d,(330,170),(520,80),'pull back'); d.text((390,320),"FADE -> end card",fill=(220,30,30),font=F(15,True))
SH=[("SH010","5s","Extreme wide","Push-in","By a wide, sparkling river stood a jamun tree...",S010),
("SH020","5s","Medium","Static, slight sway","Up in the branches lived Monkey...",S020),
("SH030","6s","Low angle, water level","Slow pan with Croc","One hot day, a tired Crocodile swam up...",S030),
("SH040","7s","OTS, then medium","Two static angles","\"Hello down there! Try these!\" / \"Mmm!\"",S040),
("SH050","7s","Medium two-shot","Slow side dolly","Every afternoon, Crocodile came back...",S050),
("SH060","7s","Medium two-shot (reed bank)","Push-in on Wife","\"...his heart must be even sweeter!\"",S060),
("SH070","6s","Medium, Croc foreground","Static","\"Ohhh, I feel so sick!\" (comic faint)",S070),
("SH080","7s","Medium wide","Static, tilt down","\"Hop on, I'll carry you!\" / \"Yippee!\"",S080),
("SH090","7s","Wide to medium","Slow pull-back","\"I'm sorry. There is no feast...\"",S090),
("SH100","6s","Close-up","Slow push-in","Monkey was scared... and thought.",S100),
("SH110","7s","Medium two-shot","Static, then pan","\"I left my heart in the jamun tree!\"",S110),
("SH120","6s","Wide","Tilt up with leap","(Leap! whoosh)",S120),
("SH130","7s","High angle / medium","Static","\"A true friend never tricks a friend.\"",S130),
("SH140","6s","Wide, sunset","Slow pull-back","Stay calm and think...",S140)]
cols=2; rows=(len(SH)+1)//2
sheet=Image.new("RGB",(PAD+cols*(W+PAD),110+rows*(H+CAP+PAD)),(245,242,235)); sd=ImageDraw.Draw(sheet)
sd.text((PAD,25),"EP01 The Monkey and the Crocodile · Storyboard thumbnails v001 · 89 s",fill=(40,40,40),font=F(30,True))
sd.text((PAD,68),"Blocking only (shapes, not final designs). Red = camera framing / movement.",fill=(110,110,110),font=F(18))
import os; os.makedirs(sys.argv[1],exist_ok=True)
for i,(sid,dur,fr,mv,line,fn) in enumerate(SH):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im); fn(d); im.save(f"{sys.argv[1]}/EP01_{sid}_board_v001.png")
    x=PAD+(i%cols)*(W+PAD); y=110+(i//cols)*(H+CAP+PAD)
    sheet.paste(im,(x,y)); sd.rectangle([x,y,x+W,y+H],outline=(60,60,60),width=2)
    sd.text((x,y+H+8),f"{sid}  ·  {dur}",fill=(30,30,30),font=F(22,True))
    sd.text((x+180,y+H+12),f"{fr}  |  {mv}",fill=(80,80,80),font=F(16))
    sd.text((x,y+H+44),textwrap.fill(line,60),fill=(50,50,120),font=F(17))
sheet.save(f"{sys.argv[1]}/EP01_storyboard_sheet_v001.png"); print(sheet.size)
