import subprocess, os, sys, textwrap
B=sys.argv[1]; O=sys.argv[2]; os.makedirs(O,exist_ok=True)
SH=[("SH010",5,"in","NARRATOR: By a wide, sparkling river stood a jamun tree, full of sweet purple berries."),
("SH020",5,"static","NARRATOR: Up in the branches lived Monkey. Clever, kind, and always hungry!"),
("SH030",6,"panl","NARRATOR: One hot day, a tired Crocodile swam up to rest in the shade."),
("SH040",7,"static","MONKEY: Hello down there! Try these!  /  CROCODILE: Mmm! The sweetest berries ever!"),
("SH050",7,"panr","NARRATOR: Every afternoon, Crocodile came back. They shared berries and stories, and became best friends."),
("SH060",7,"in","WIFE: Ooh, so sweet! If his berries are this sweet, his heart must be even sweeter. Bring me his heart!  /  CROCODILE: But he's my friend!"),
("SH070",6,"static","WIFE: Ohhh, I feel so sick! Only a monkey's heart can make me better!  /  NARRATOR: Crocodile was sad. But he gave in."),
("SH080",7,"tiltd","CROCODILE: Friend! My wife wants you to come for a feast. Hop on, I'll carry you!  /  MONKEY: A feast? Yippee!"),
("SH090",7,"out","CROCODILE: I'm sorry. There is no feast. My wife wants your heart."),
("SH100",6,"in","NARRATOR: Monkey was scared. Deep water all around! But he took a big breath... and thought."),
("SH110",7,"panr","MONKEY: Oh no! I left my heart at home, in the jamun tree! Let's go back and get it!  /  CROCODILE: Oh! Okay!"),
("SH120",6,"tiltu","(Leap! Whoosh!)"),
("SH130",7,"static","MONKEY: Nobody keeps their heart in a tree! A true friend never tricks a friend. Goodbye, Crocodile."),
("SH140",6,"out","NARRATOR: When trouble comes, stay calm and think. And choose friends who are kind and true.")]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
parts=[]
for sid,d,mv,cap in SH:
    n=d*24; z={"in":f"1+0.15*on/{n}","out":f"1.15-0.15*on/{n}"}.get(mv,"1.08")
    x={"panl":f"(iw-iw/zoom)*(1-on/{n})","panr":f"(iw-iw/zoom)*on/{n}"}.get(mv,"(iw-iw/zoom)/2")
    y={"tiltd":f"(ih-ih/zoom)*on/{n}","tiltu":f"(ih-ih/zoom)*(1-on/{n})"}.get(mv,"(ih-ih/zoom)/2")
    tf=f"{O}/{sid}.txt"; open(tf,"w").write(textwrap.fill(cap,70))
    lab=f"{O}/{sid}_lab.txt"; open(lab,"w").write(f"{sid}  {d}s")
    out=f"{O}/{sid}.mp4"; parts.append(out)
    vf=(f"scale=3840:2160,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1920x1080:fps=24,"
        f"drawbox=y=ih-190:w=iw:h=190:color=black@0.6:t=fill,"
        f"drawtext=fontfile={FONT}:textfile={tf}:fontsize=38:fontcolor=white:x=(w-tw)/2:y=h-170:line_spacing=10,"
        f"drawtext=fontfile={FONT}:textfile={lab}:fontsize=32:fontcolor=yellow:x=w-tw-30:y=24:box=1:boxcolor=black@0.5:boxborderw=8")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-loop","1","-i",f"{B}/EP01_{sid}_board_v001.png","-vf",vf,"-frames:v",str(n),"-c:v","libx264","-pix_fmt","yuv420p","-r","24",out],check=True)
open(f"{O}/list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{O}/list.txt","-c","copy",f"{O}/EP01_animatic_v001_silent.mp4"],check=True)
