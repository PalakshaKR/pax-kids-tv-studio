const cv=document.getElementById('c'),g=cv.getContext('2d');
const FPS=24,CUT=[0,45,89,134,178,221,288],N=288;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,ss=t=>{t=cl(t);return t*t*(3-2*t)},eo=t=>1-(1-cl(t))**3;
const back=t=>{t=cl(t);const c=1.9;return 1+(c+1)*(t-1)**3+c*(t-1)**2};
const seg=(f,a,b)=>cl((f-a)/(b-a));
// ---------- mesh puppet (WebGL)
const gc=document.createElement('canvas');gc.width=W;gc.height=H;const gl=gc.getContext('webgl',{premultipliedAlpha:true,antialias:true,preserveDrawingBuffer:true});
const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o};const pr=gl.createProgram();
gl.attachShader(pr,sh(gl.VERTEX_SHADER,'attribute vec2 p,u;varying vec2 v;void main(){v=u;gl_Position=vec4(p.x/960.-1.,1.-p.y/540.,0.,1.);}'));
gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,'precision mediump float;varying vec2 v;uniform sampler2D t;void main(){gl_FragColor=texture2D(t,v,-0.6);}'));
gl.linkProgram(pr);gl.useProgram(pr);const lp=gl.getAttribLocation(pr,'p'),lu=gl.getAttribLocation(pr,'u'),bp=gl.createBuffer(),bu=gl.createBuffer(),bi=gl.createBuffer();
gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
const T={},P2=1024;
async function load(n){const im=new Image();im.src='lay/'+n+'.png';await im.decode();const c=document.createElement('canvas');c.width=c.height=P2;c.getContext('2d').drawImage(im,0,0);const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);T[n]={t,w:im.width,h:im.height}}
function inPoly(p,x,y){let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++)if((p[i][1]>y)!=(p[j][1]>y)&&x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0])c=!c;return c}
// joint {v:[px,py], a:angle, r:reach before full weight, poly?, dir?:[x,y] only move points on that side, sx?}
function warp(x,y,J){for(const j of J){let w=1;if(j.poly){w=inPoly(j.poly,x,y)?1:0}const dx=x-j.v[0],dy=y-j.v[1];if(j.dir){const d=dx*j.dir[0]+dy*j.dir[1];w*=ss(d/j.r+(j.o||0))}else w*=ss(Math.hypot(dx,dy)/j.r);if(!w)continue;
   if(j.sx!=null){const c=Math.cos(j.ax||0),s=Math.sin(j.ax||0),u=(dx*c+dy*s)*mix(1,j.sx,w),v=-dx*s+dy*c;x=j.v[0]+u*c-v*s;y=j.v[1]+u*s+v*c+(j.dy||0)*w*Math.abs(dx)/200;continue}
   const a=j.a*w,c=Math.cos(a),s=Math.sin(a);x=j.v[0]+dx*c-dy*s;y=j.v[1]+dx*s+dy*c}return[x,y]}
function layer(n,J,X){const t=T[n],st=14,nx=Math.ceil(t.w/st),ny=Math.ceil(t.h/st),p=[],u=[],id=[];for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const x=Math.min(i*st,t.w),y=Math.min(j*st,t.h);const q=warp(x,y,J);p.push(...X(q[0],q[1]));u.push(x/P2,y/P2)}
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i;id.push(a,a+1,a+nx+1,a+1,a+nx+2,a+nx+1)}
 gl.bindTexture(gl.TEXTURE_2D,t.t);gl.bindBuffer(gl.ARRAY_BUFFER,bp);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(p),gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(lp);gl.vertexAttribPointer(lp,2,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ARRAY_BUFFER,bu);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(u),gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(lu);gl.vertexAttribPointer(lu,2,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,bi);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(id),gl.DYNAMIC_DRAW);gl.drawElements(gl.TRIANGLES,id.length,gl.UNSIGNED_SHORT,0)}
// o:{x,y foot on screen, s scale, sq squash(+ = flat), rot, flip, foot:[fx,fy]}
function X(o){const c=Math.cos(o.rot||0),s=Math.sin(o.rot||0),q=o.sq||0,kx=o.s*(1+q*.8)*(o.flip?-1:1)*(o.wx||1),ky=o.s*(1-q);return(x,y)=>{const a=(x-o.foot[0])*kx,b=(y-o.foot[1])*ky;return[o.x+a*c-b*s,o.y+a*s+b*c]}}
function flush(ctx){gl.flush();ctx.drawImage(gc,0,0);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT)}
function shadow(ctx,x,y,w,k=1){ctx.save();ctx.globalAlpha=.34*k;ctx.fillStyle='#0c4a2a';ctx.beginPath();ctx.ellipse(x,y,w*(.7+.3*k),w*.16*(.7+.3*k),0,0,7);ctx.fill();ctx.restore()}
// ---------- puppets
const wav=(t,hz,a)=>Math.sin(t*hz*6.283)*a;
const ramp=(v,a,r=90)=>({v,a,r,dir:[0,-1]});
const P={
 paxy(ctx,o,t,k=1,bl){o.foot=[245,822];const h=ramp([255,385],wav(t,1.1,.035)*k),up=ramp([250,560],wav(t,1.1,.018),220);const a=-.10+wav(t,2.6,.17)*k;
  const q=X(o),J=[{v:[185,400],a,r:70},{v:[95,250],a:wav(t+.06,2.6,.2)*k,r:50,poly:[[0,80],[160,80],[160,250],[40,262],[0,250]]},up];
  layer(bl?'paxy_blink':'paxy_base',[h,{v:[375,440],a:wav(t+.2,1.3,.07)*k,r:90,dir:[.8,.6]},up],q);layer('paxy_arm',J,q);flush(ctx)},
 prag(ctx,o,t,k=1,bl){o.foot=[212,826];const h=ramp([290,385],wav(t+.3,1.0,.04)*k),up=ramp([225,560],wav(t+.3,1.0,.02),220),q=X(o);
  layer(bl?'prag_blink':'prag_base',[h,{v:[350,470],a:wav(t+.2,1.3,.08)*k,r:80,poly:[[330,430],[521,430],[521,590],[400,590]]},{v:[300,560],a:-.05+wav(t,1.3,.09)*k,r:110,poly:[[285,560],[521,560],[521,800],[285,800]]},up],q);
  layer('prag_arm',[{v:[196,400],a:-.06+wav(t,2.4,.17)*k,r:70},{v:[95,275],a:wav(t+.06,2.4,.2)*k,r:60,poly:[[0,140],[140,140],[130,262],[0,275]]},up],q);flush(ctx)},
 cat(ctx,o,t,k=1,bl){o.foot=[400,742];const q=X(o),h=ramp([385,450],-.03+wav(t,.9,.06)*k,110);
  layer(bl?'cat_blink':'cat_base',[{v:[195,650],a:wav(t,1.5,.16),r:150,poly:[[0,395],[186,395],[196,690],[0,720]]},{v:[90,540],a:wav(t-.12,1.5,.2),r:90,poly:[[0,395],[186,395],[186,540],[0,560]]},h],q);
  layer('cat_arm',[{v:[262,470],a:-.05+wav(t,2.7,.14)*k,r:70},{v:[165,350],a:wav(t+.06,2.7,.16)*k,r:60,dir:[0,-1]}],q);flush(ctx)},
 dog(ctx,o,t,k=1,bl){o.foot=[330,735];const q=X(o),h=ramp([290,390],wav(t,1.2,.05)*k,110);
  layer(bl?'dog_blink':'dog_base',[{v:[455,570],a:wav(t,5,.3),r:60,poly:[[448,440],[640,440],[640,605],[500,605],[450,560]]},{v:[150,90],a:.03+wav(t+.1,1.2,.09),r:140,poly:[[0,30],[190,30],[165,200],[120,320],[0,320]]},{v:[470,140],a:-.03+wav(t+.1,1.2,.09),r:140,poly:[[465,100],[644,100],[644,430],[468,420]]},h],q);
  layer('dog_arm',[{v:[190,500],a:wav(t,2.5,.16)*k,r:80}],q);flush(ctx)},
 bfly(ctx,o,t,k=1){o.foot=[330,340];const q=X(o),fl=.73+.27*Math.cos(t*4.8*6.283);
  layer('bf5_wings',[{v:[318,430],sx:fl,ax:.36,r:120,dy:0}],q);const an={v:[380,190],a:wav(t,2,.07),r:120,dir:[0,-1]};
  layer('bf5_body',[an,{v:[240,560],a:wav(t,1.2,.15),r:50,dir:[-.5,.8]}],q);layer('bf5_arm',[{v:[262,425],a:-.08+wav(t,2.8,.28)*k,r:60}],q);flush(ctx)},
 bflyF(ctx,o,t){o.foot=[395,400];const q=X(o),fl=.72+.28*Math.cos(t*5.2*6.283);layer('bf0_wings',[{v:[394,430],sx:fl,ax:0,r:120}],q);
  layer('bf0_body',[{v:[395,200],a:wav(t,2,.06),r:120,dir:[0,-1]},{v:[392,640],a:wav(t,1.6,.2),r:40,dir:[0,1]}],q);flush(ctx)},
 one(ctx,n,o,J=[]){layer(n,J,X(o));flush(ctx)}};
// ---------- text
function word(ctx,s,x,y,size,f0,f,cols){ctx.save();ctx.font=size+'px Titan';ctx.textBaseline='middle';ctx.lineJoin='round';const w=[...s].map(c=>ctx.measureText(c).width*1.03),tot=w.reduce((a,b)=>a+b,0);let cx=x-tot/2;const out=[];[...s].forEach((c,i)=>{const p=back(seg(f,f0+i*1.1,f0+i*1.1+8));out.push([c,cx+w[i]/2,y+Math.sin((f-i*3)*.16)*5*p,p,i]);cx+=w[i]});
 for(let pass=0;pass<4;pass++)for(const[c,a,b,p,i]of out){if(p<=.01)continue;ctx.save();ctx.translate(a,b);ctx.rotate((i%2?.05:-.05)*p);ctx.scale(p,p);ctx.textAlign='center';if(pass==0){ctx.strokeStyle='#fff';ctx.lineWidth=size*.34;ctx.strokeText(c,0,0)}else if(pass==1){ctx.strokeStyle='#1b2168';ctx.lineWidth=size*.22;ctx.strokeText(c,0,0);ctx.strokeText(c,0,size*.05)}else if(pass==2){ctx.fillStyle=cols[2];ctx.fillText(c,0,size*.045)}else{const q=ctx.createLinearGradient(0,-size*.45,0,size*.45);q.addColorStop(0,cols[0]);q.addColorStop(1,cols[1]);ctx.fillStyle=q;ctx.fillText(c,0,0)}ctx.restore()}ctx.restore()}
const YE=['#fff04a','#ffb60a','#ee7a00'],PK=['#ffc0ea','#ff4db4','#c01f80'],BL=['#d8f0ff','#5cb6ff','#1f6fd0'],OR=['#ffe08a','#ff9a2a','#c85a08'],LI=['#f4ff9a','#8fe03a','#3f9a1c'];
// ---------- wipe leaves + dust + sparkles
const wipeC=(()=>{const c=mk(2700,1500),q=c.getContext('2d'),r=rng(5);q.fillStyle='#0f6a3c';q.beginPath();q.moveTo(330,0);q.lineTo(2400,0);q.lineTo(2400,1500);q.lineTo(330,1500);q.fill();for(let k=0;k<3;k++)for(let y=-60;y<1560;y+=120){leaf(q,520+k*170+r()*60,y+r()*40,470+r()*60,210,Math.PI+(r()-.5)*.7,[G.near,G.lime,G.teal][(k+(y/120|0)+9)%3],9);leaf(q,2180-k*170-r()*60,y+r()*40,470+r()*60,210,(r()-.5)*.7,[G.lime,G.near,G.teal][(k+(y/120|0)+9)%3],9)}for(let y=-40;y<1560;y+=95)for(let x=760;x<1990;x+=140)leaf(q,x+r()*50,y+r()*50,360,180,r()*6.3,[G.near,G.lime,G.teal][(x+y)/30%3|0],8);return c})();
function wipe(f){for(const c of CUT.slice(1,5).concat(221)){const d=f+.5-c;if(Math.abs(d)<6){const t=d/6,e=Math.sign(t)*Math.pow(Math.abs(t),1.7);g.drawImage(wipeC,W/2-1350+e*2350,-210)}}}
function puff(x,y,t){if(t<=0||t>=1)return;g.save();g.globalAlpha=(1-t);for(let i=-3;i<=3;i++){if(!i)continue;const r=(16+Math.abs(i)*5)*(1-.4*t);g.fillStyle='#fff8d8';g.strokeStyle='#7f9a4a';g.lineWidth=4;g.beginPath();g.arc(x+i*(26+58*eo(t)),y-18*Math.sin(t*3)-Math.abs(i%2)*10,r,0,7);g.fill();g.stroke()}g.restore()}
function spark(x,y,s,a){g.save();g.translate(x,y);g.rotate(a);g.beginPath();for(let i=0;i<8;i++){const r=i%2?s*.32:s,b=i*Math.PI/4;g.lineTo(Math.cos(b)*r,Math.sin(b)*r)}g.closePath();g.fillStyle='#fff27a';g.strokeStyle='#d88a00';g.lineWidth=4;g.lineJoin='round';g.stroke();g.fill();g.restore()}
// ---------- shots
let SC=[],bushA,bushB,logC,logoI;
const near=(w,h,fn)=>{const c=mk(w,h);fn(c.getContext('2d'));return c};
function cam(f,i,dx=0){const u=(f-CUT[i])/(CUT[i+1]-CUT[i]),z=1+.05*ss(u);return{z,dx:dx*(ss(u)-.5),cx:W/2,cy:700}}
function plate(c,k,C){const z=1+(C.z-1)*k;g.save();g.translate(C.cx,C.cy);g.scale(z,z);g.translate(-C.cx-120+C.dx*k,-C.cy);g.drawImage(c,0,0);g.restore()}
function world(C,fn){g.save();g.translate(C.cx,C.cy);g.scale(C.z,C.z);g.translate(-C.cx+C.dx,-C.cy);fn();g.restore()}
const blk=(u,...a)=>a.some(b=>u>=b&&u<b+3);
const spr=(img,x,y,rot=0)=>{g.save();g.translate(x,y);g.rotate(rot);g.drawImage(img,-img.width/2,-img.height+90);g.restore()};
function hop(u,a,b,y0,h,y1){const t=seg(u,a,b);return mix(y0,y1,t)-4*h*t*(1-t)}
function land(u,b,k=.2){const t=(u-b)/9;return t<0||t>1?0:k*Math.sin(Math.PI*Math.min(1,t*1.15))*(1-t)*Math.cos(t*5)}
const SH=[
 (f,u,t,C)=>{ // PAXY leaps out of the bush, lands, waves
  const Lnd=17,air=u<Lnd;const sway=u<8?Math.sin(u*2.1)*.035:Math.sin(u*1.3)*.05*Math.exp(-(u-8)/8);
  const dr=()=>{if(air){const p=seg(u,5,Lnd);if(u<5)return;P.one(g,'Paxy_11',{x:mix(1230,1060,p),y:hop(u,5,Lnd,1090,290,985),s:.98,rot:mix(.1,-.02,p),sq:mix(-.1,0,p),foot:[330,730]},[ramp([330,330],wav(t,2,.03))])}
   else{P.paxy(g,{x:1060,y:985,s:1.0,sq:land(u,Lnd,.26)},t,seg(u,Lnd,Lnd+5),blk(u,28))}};
  const sx=mix(1230,1060,seg(u,5,Lnd));if(u>8)shadow(g,sx+10,985,240,air?mix(.4,1,seg(u,12,Lnd)):1);
  if(u<11){dr();spr(bushA,1250,1030,sway)}else{spr(bushA,1250,1030,sway);dr()}
  if(u>7&&u<26)for(let i=0;i<9;i++){const p=(u-7)/19;leaf(g,1230+(i-4)*(40+p*70),760-Math.sin(p*2.6)*(170+i%3*50)+p*200,46,26,i+p*5,i%2?G.lime:G.near,4,false)}
  puff(1060,985,(u-Lnd)/9);word(g,'PAXY',470,400,190,19,u,YE)},
 (f,u,t,C)=>{ // PRAG skips in, spins, waves
  const A=15,B=30;const gy=1000;let x;
  if(u<A){const p=u/A;x=mix(140,820,p);const hp=Math.abs(Math.sin(p*Math.PI*2));shadow(g,x,gy,210,1-.5*hp);P.one(g,'Prag_8',{x,y:gy-hp*95,s:1,sq:hp<.25?.09*(1-hp*4):-.03,rot:.05,foot:[330,812]},[{v:[290,560],a:Math.sin(p*12.56)*.3,r:120,poly:[[40,500],[235,500],[300,640],[40,680]]},{v:[250,410],a:Math.sin(p*12.56)*.3,r:90,poly:[[60,390],[262,380],[262,510],[60,510]]},ramp([330,370],Math.sin(p*12.56)*.05)])}
  else if(u<B){const p=(u-A)/(B-A);x=mix(820,900,eo(p));const seq=[['Prag_1',0],['Prag_2',0],['Prag_3',0],['Prag_4',0],['Prag_3',1],['Prag_2',1],['Prag_1',1],['Prag_0',0]];const k=Math.min(7,Math.floor(p*8)),n=seq[k];const h=Math.sin(p*Math.PI)*60;shadow(g,x,gy,200,1-.3*Math.sin(p*3.14));const t0=T[n[0]];P.one(g,n[0],{x,y:gy-h,s:.93,sq:-.03,flip:n[1],foot:[t0.w/2,t0.h-12]});for(let i=0;i<6;i++){const a=p*9+i*1.05;spark(x+Math.cos(a)*300,gy-400-h+Math.sin(a)*110,15+6*Math.sin(u+i),a)}}
  else{x=900;shadow(g,x,gy,210);P.prag(g,{x,y:gy,s:1,sq:land(u,B,.2)},t,seg(u,B,B+4),blk(u,34))}
  puff(900,gy,(u-B)/9);word(g,'PRAG',1500,400,190,17,u,PK)},
 (f,u,t,C)=>{ // KITTEN: ears peek, pounce, sit
  const S=6,L=17,gy=1000;const shake=u<S?Math.sin(u*2.6)*.05:Math.sin(u*1.5)*.05*Math.exp(-(u-S)/6);
  const dr=()=>{if(u<S)return;if(u<L){const p=seg(u,S,L);P.one(g,'Cat_13',{x:mix(500,960,p),y:hop(u,S,L,1000,300,960),s:.86,rot:mix(-.42,.30,ss(p)),sq:-.05,foot:[430,520]},[{v:[230,280],a:wav(t,1.8,.18),r:140,poly:[[0,0],[270,0],[270,300],[0,250]]}])}
   else if(u<L+4){P.one(g,'Cat_11',{x:1010,y:gy,s:.84,flip:1,sq:.18*Math.sin((u-L+1)/5*3.14),foot:[330,760]})}
   else P.cat(g,{x:1010,y:gy,s:.98,sq:land(u,L+3.5,-.12)},t,seg(u,L+4,L+8),blk(u,33))};
  if(u>S+1)shadow(g,mix(500,1010,seg(u,S,L)),gy-6,u<L?200:280,u<L?.5:1);
  if(u<10){dr();spr(bushB,480,1040,shake)}else{spr(bushB,480,1040,shake);dr()}
  puff(1010,gy,(u-L)/9);word(g,'KITTY',1550,300,150,21,u,BL)},
 (f,u,t,C)=>{ // PUPPY gallops, jumps the log, sits
  const J=9,L=20,gy=1005;let x;
  g.drawImage(logC,830-logC.width/2,gy-190);
  if(u<L){const p=u/L;x=mix(-160,1230,p);const run=Math.abs(Math.sin(u*.72))*34,air=seg(u,J-2,L);const y=u<J-2?gy-run:hop(u,J-2,L,gy,330,gy);const lg=u<J-2?Math.sin(u*1.44):mix(.9,-.8,air);
   shadow(g,x,gy,250,u<J-2?.9:.5);P.one(g,'Dog_12',{x,y,s:.86,rot:u<J-2?Math.sin(u*1.44)*.06:mix(-.32,.3,ss(air)),sq:u<J-2?-.02:-.05,foot:[430,650]},[
    {v:[150,430],a:lg*.5,r:110,poly:[[0,380],[135,385],[165,515],[0,580]]},{v:[290,490],a:-lg*.45,r:80,poly:[[190,488],[350,520],[350,660],[190,660]]},{v:[520,470],a:lg*.4,r:120,poly:[[455,475],[590,500],[600,660],[455,660]]},{v:[630,430],a:-lg*.35,r:120,poly:[[602,430],[800,400],[800,685],[602,685]]},
    {v:[470,120],a:wav(t,3,.25),r:150,poly:[[190,60],[480,60],[480,255],[190,270]]},{v:[735,130],a:wav(t+.1,3,.18),r:130,poly:[[735,70],[881,70],[881,340],[760,340]]},{v:[200,310],a:wav(t,5,.3),r:90,poly:[[80,160],[240,160],[215,300],[120,345],[80,330]]}])}
  else{x=1240;shadow(g,x,gy,280);P.dog(g,{x,y:gy,s:1.02,sq:land(u,L,.24)},t,seg(u,L+3,L+7),blk(u,34))}
  puff(1240,gy,(u-L)/9);word(g,'PUPPY',560,380,165,21,u,OR)},
 (f,u,t,C)=>{ // BUTTERFLY spirals down the sunbeam, waves
  const p=ss(u/19),x=u<19?mix(1330,960,p)+Math.sin(p*7)*150*(1-p):960+wav(t,.6,12),y=u<19?mix(-120,480,p):480+wav(t,.9,20);
  const S=mix(.7,1.08,p);shadow(g,x,1000,150,p*.7);for(let i=1;i<9;i++){const q=ss((u-i*1.4)/19);if(u-i*1.4<0||u>32)continue;spark(mix(1330,960,q)+Math.sin(q*7)*150*(1-q)+(i%2?26:-26),mix(-120,480,q)-20-i*6+Math.max(0,u-15)*6,(17-i*1.4)*cl(1-(u-22)/10),u*.2+i)}
  if(u<18)P.bflyF(g,{x,y,s:S*.95,rot:Math.sin(p*7+1)*.2*(1-p)},t);else P.bfly(g,{x,y:y+10,s:S,rot:wav(t,.7,.04)},t,seg(u,18,22));
  g.save();g.restore();word(g,'BUTTERFLY',960,945,135,20,u,LI)},
 (f,u,t,C)=>{ // everyone
  const e=(d)=>back(seg(u,d,d+9)),gy=1000,gl2=[];
  const jump=(d)=>{const v=u-d;return v>0&&v<12?Math.sin(v/12*3.1416)*46:0};
  const S=.76;const it=[[ 'paxy',735,gy-25,S,0],['prag',1140,gy-25,S*.97,2],['cat',400,gy+18,.56,4],['dog',1540,gy+18,.60,5]];
  for(let i=0;i<10;i++){const a=i*2.4+t*.5,p=((u*1.2+i*13)%60)/60;if(u>8)spark(300+(i*151)%1350,140+(i*97)%330+p*40,16*Math.sin(p*3.14),a)}
  for(const[n,x,y,s,d]of it){const k=e(d),j=jump(26+d*.7);shadow(g,x,y,s*(n=='cat'||n=='dog'?300:260),cl(k)*(1-j/110));P[n](g,{x,y:y-j,s:s*Math.max(.02,k),sq:-j/900+land(u,38+d*.7,.1)},t+d*.13,1,blk(u,20+d*2,52+d))}
  const k=e(6);P.bfly(g,{x:mix(1750,1450,ss(seg(u,4,18)))+wav(t,.5,16),y:mix(120,380,ss(seg(u,4,18)))+wav(t,.9,16),s:.52*Math.max(.02,cl(k)),rot:wav(t,.7,.05)},t,1);
  const lk=back(seg(u,9,20));if(lk>0){g.save();g.translate(960,195);g.rotate(wav(t,.5,.012));g.scale(lk*.31,lk*.31);g.drawImage(logoI,-600,-600);g.restore()}
  if(u>14)for(let i=0;i<26;i++){const r=rng(i+40),x=r()*W,sp=160+r()*120,y=((u-14)/24*sp+r()*500-420);if(y<-40)continue;const c=[PINK[0],YEL[0],'#7be04a','#6cc4ff'][i%4];g.save();g.translate(x+Math.sin(t*2+i)*24,y);g.rotate(t*2+i);g.fillStyle=c;g.strokeStyle='rgba(20,30,20,.7)';g.lineWidth=3;g.beginPath();g.ellipse(0,0,13,7,0,0,7);g.fill();g.stroke();g.restore()}}];
function draw(f){let i=0;while(f>=CUT[i+1])i++;const u=f-CUT[i],t=f/FPS,C=cam(f,i,[0,-70,50,-90,0,0][i]),S=SC[i];g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
 plate(S.far,.35,C);plate(S.mid,.7,C);rays(g,t,i==4?1.7:1);plate(S.floor,1,C);world(C,()=>SH[i](f,u,t,C));
 plate(S.fg,2.1,C);wipe(f);if(f>=278){g.fillStyle=`rgba(255,255,255,0)`}}
window.ready=(async()=>{await document.fonts.load('100px Titan');for(const n of['paxy_base','paxy_blink','paxy_arm','prag_base','prag_blink','prag_arm','cat_base','cat_blink','cat_arm','dog_base','dog_blink','dog_arm','bf5_body','bf5_wings','bf5_arm','bf0_body','bf0_wings','Paxy_11','Prag_8','Prag_0','Prag_1','Prag_2','Prag_3','Prag_4','Cat_13','Cat_11','Dog_12'])await load(n);
 for(let i=0;i<6;i++)SC.push(scene(i));const r=rng(9);
 bushA=near(1000,700,q=>bush(q,500,600,560,330,G.near,7,r,4));bushB=near(1000,640,q=>{bush(q,500,540,540,270,G.teal,7,r,4)});
 logC=near(620,260,q=>{log(q,300,130,500,130,8);shroom(q,90,215,80,6);const r2=rng(3);grass(q,480,220,70,G.lime,4,r2);grass(q,180,225,60,G.lime,4,r2)});
 logoI=new Image();logoI.src='PaxKidsTV_watermark_large_v001.png';await logoI.decode();return true})();
window.frame=async f=>{await window.ready;draw(f);return cv.toDataURL('image/jpeg',.95)}
