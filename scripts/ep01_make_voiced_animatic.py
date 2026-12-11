import json, subprocess, os, sys, textwrap
A="/home/user/audio"; B="/home/user/sb/out"; O="/home/user/anim/voiced"; os.makedirs(O,exist_ok=True)
T=json.load(open("/home/user/anim/timing.json")); turns=T["turns"]; plan=T["plan"]
exec(open("/home/user/anim/animatic.py").read().split("FONT=")[0].split("B=sys.argv")[0])  # imports only
src=open("/home/user/anim/animatic.py").read()
SHL=eval(src[src.index("SH=[")+3:src.index("]\nFONT")+1])
caps={s[0]:(s[2],s[3]) for s in SHL}
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
parts=[]
for p in plan:
    sid=p["sid"]; n=round(p["dur"]*24); mv,cap=caps[sid]
    z={"in":f"1+0.15*on/{n}","out":f"1.15-0.15*on/{n}"}.get(mv,"1.08")
    x={"panl":f"(iw-iw/zoom)*(1-on/{n})","panr":f"(iw-iw/zoom)*on/{n}"}.get(mv,"(iw-iw/zoom)/2")
    y={"tiltd":f"(ih-ih/zoom)*on/{n}","tiltu":f"(ih-ih/zoom)*(1-on/{n})"}.get(mv,"(ih-ih/zoom)/2")
    tf=f"{O}/{sid}.txt"; open(tf,"w").write(textwrap.fill(cap,70))
    fade=""
    if sid=="SH010": fade=",fade=t=in:st=0:d=1"
    if sid=="SH140": fade=f",fade=t=out:st={p['dur']-1.5}:d=1.5"
    vf=(f"scale=3840:2160,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1920x1080:fps=24,"
        f"drawbox=y=ih-190:w=iw:h=190:color=black@0.55:t=fill,"
        f"drawtext=fontfile={FONT}:textfile={tf}:fontsize=38:fontcolor=white:x=(w-tw)/2:y=h-170:line_spacing=10{fade}")
    out=f"{O}/{sid}.mp4"; parts.append(out)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-loop","1","-i",f"{B}/EP01_{sid}_board_v001.png","-vf",vf,"-frames:v",str(n),"-c:v","libx264","-pix_fmt","yuv420p","-r","24",out],check=True)
open(f"{O}/list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{O}/list.txt","-c","copy",f"{O}/video.mp4"],check=True)
total=sum(round(p["dur"]*24) for p in plan)/24
st={p["sid"]:p["start"] for p in plan}
# voice: place each turn
inputs=["-i",f"{A}/voice.wav"]; fl=[]; vl=[]
k=0
for p in plan:
    for i,at in p["turns"]:
        s,d=turns[i]; fl.append(f"[0:a]atrim={s}:{s+d},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(at*1000)}:all=1[v{k}]"); vl.append(f"[v{k}]"); k+=1
fl.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total}[sil]");fl.append(f"[sil]{''.join(vl)}amix=inputs={k+1}:normalize=0:duration=first[voice]")
# sfx
S=[("bird",0.3,0.5),("pop",st["SH010"]+3.0,0.8),("bird",st["SH020"]+1,0.3),("pop",st["SH040"]+2.7,0.9),("splat",st["SH040"]+3.1,0.6),
   ("splat",st["SH070"]+5.8,0.8),("splash",st["SH080"]+7.0,0.5),("ding",st["SH100"]+6.8,0.6),("splash",st["SH110"]+6.9,0.6),
   ("whoosh",st["SH120"]+0.8,1.0),("whoosh",st["SH120"]+1.1,0.8),("bird",st["SH140"]+0.5,0.5),("bird",st["SH140"]+4.5,0.4)]
sl=[]
for j,(nm,at,vol) in enumerate(S):
    inputs+=["-i",f"{A}/sfx/{nm}.wav"]; idx=j+1
    fl.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={int(at*1000)}:all=1,apad[s{j}]"); sl.append(f"[s{j}]")
# music: stretch to total via crossfade with a second pass
mi=len(S)+1; inputs+=["-i",f"{A}/music.mp3"]
fl.append(f"[{mi}:a]aresample=48000,asplit[m1][m2];[m2]atrim=start=20,asetpts=PTS-STARTPTS[m2b];[m1][m2b]acrossfade=d=4[mlong];[mlong]atrim=0:{total},afade=t=out:st={total-3}:d=3,volume=0.35,apad[music]")
fl.append("[voice]asplit[vo][sc];[music][sc]sidechaincompress=threshold=0.03:ratio=6:attack=50:release=600[mduck]")
# river ambience
fl.append(f"anoisesrc=color=brown:amplitude=0.4:sample_rate=48000:duration={total},lowpass=f=900,highpass=f=120,volume=0.12,aformat=channel_layouts=stereo[amb]")
fl.append(f"[amb][vo][mduck]{''.join(sl)}amix=inputs={3+len(sl)}:normalize=0:duration=first,atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11[mix]")
subprocess.run(["ffmpeg","-y","-loglevel","error",*inputs,"-filter_complex",";".join(fl),"-map","[mix]","-ar","48000",f"{O}/mix.wav"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{O}/video.mp4","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",f"{O}/EP01_animatic_v002_voiced.mp4"],check=True)
print("total",total)
