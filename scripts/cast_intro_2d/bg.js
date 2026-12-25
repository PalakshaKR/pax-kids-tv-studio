// Jungle painted in the sheets' cel style: ink outline, two-tone shade, glossy highlight
const W=1920,H=1080,INK='#10160f';
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function mk(w=W+240,h=H+140){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
const G={near:['#1f8f3f','#4cc552','#0f5f33'],lime:['#5cbf2f','#a6e34b','#2f8a2c'],teal:['#168a6b','#3fc79a','#0b5b4c'],dark:['#0e5a3a','#1f8450','#083c2b']};
function leaf(g,x,y,len,wid,ang,pal,lw=6,veins=true){ // banana / broad leaf
  g.save();g.translate(x,y);g.rotate(ang);
  const p=new Path2D();p.moveTo(0,0);p.bezierCurveTo(len*.18,-wid*.75,len*.7,-wid*.62,len,0);p.bezierCurveTo(len*.7,wid*.62,len*.18,wid*.75,0,0);
  const q=g.createLinearGradient(0,-wid*.5,0,wid*.5);q.addColorStop(0,pal[1]);q.addColorStop(.5,pal[0]);q.addColorStop(1,pal[0]);
  g.fillStyle=q;g.fill(p);g.save();g.clip(p);
  g.fillStyle=pal[2];g.globalAlpha=.55;g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(len*.5,wid*.12,len,0);g.lineTo(len,wid);g.lineTo(0,wid);g.fill();g.globalAlpha=1;
  if(veins){g.strokeStyle=pal[2];g.lineWidth=lw*.55;g.lineCap='round';for(let i=1;i<7;i++){const t=i/7.2*len;g.beginPath();g.moveTo(t,0);g.quadraticCurveTo(t+len*.05,-wid*.22,t+len*.13,-wid*.46);g.moveTo(t,0);g.quadraticCurveTo(t+len*.05,wid*.22,t+len*.13,wid*.46);g.stroke()}
   g.strokeStyle='rgba(255,255,220,.45)';g.lineWidth=lw*1.1;g.beginPath();g.moveTo(len*.3,-wid*.36);g.quadraticCurveTo(len*.5,-wid*.43,len*.66,-wid*.33);g.stroke()}
  g.restore();g.strokeStyle=pal[2];g.lineWidth=lw*.9;g.beginPath();g.moveTo(0,0);g.lineTo(len*.93,0);g.stroke();
  g.strokeStyle=INK;g.lineWidth=lw;g.lineJoin='round';g.stroke(p);g.restore()}
function monstera(g,x,y,r,ang,pal,lw=7){
  g.save();g.translate(x,y);g.rotate(ang);const p=new Path2D(),n=5;p.moveTo(0,0);
  const side=s=>{const a=[];for(let i=0;i<n;i++){const t0=.08+i/n*.86,t1=t0+.86/n;const w=k=>Math.sin(Math.PI*Math.pow(k,.75))*.62+.05;
     a.push([[t0*r,s*w(t0)*r*.42],[ (t0+.02)*r,s*w(t0+.06)*r*1.02],[(t1+.03)*r,s*w(t1)*r*1.05],[t1*r,s*w(t1)*r*.42]])}return a};
  const u=side(-1),d=side(1).reverse();
  p.quadraticCurveTo(-r*.12,-r*.25,u[0][0][0],u[0][0][1]-r*.08);
  for(const s of u){p.lineTo(...s[0]);p.bezierCurveTo(...s[1],...s[2],...s[3])}
  p.quadraticCurveTo(r*1.05,-r*.1,r*1.12,0);p.quadraticCurveTo(r*1.05,r*.1,...d[0][3]);
  for(const s of d){p.lineTo(...s[3]);p.bezierCurveTo(...s[2],...s[1],...s[0])}
  p.quadraticCurveTo(-r*.12,r*.25,0,0);p.closePath();
  const q=g.createLinearGradient(0,-r*.6,0,r*.6);q.addColorStop(0,pal[1]);q.addColorStop(.55,pal[0]);q.addColorStop(1,pal[2]);g.fillStyle=q;g.fill(p);
  g.save();g.clip(p);g.strokeStyle=pal[2];g.lineWidth=lw*.7;for(let i=0;i<n;i++){const t=(.16+i/n*.8)*r;for(const s of[-1,1]){g.beginPath();g.moveTo(t-r*.06,0);g.quadraticCurveTo(t,s*r*.2,t+r*.06,s*r*.5);g.stroke()}}g.restore();
  g.lineWidth=lw;g.strokeStyle=pal[2];g.beginPath();g.moveTo(0,0);g.lineTo(r,0);g.stroke();
  g.strokeStyle=INK;g.lineJoin='round';g.lineWidth=lw;g.stroke(p);g.restore()}
function fern(g,x,y,len,ang,pal,lw=5,bend=.5){let px=x,py=y,a=ang;const n=11;const pts=[];for(let i=0;i<=n;i++){pts.push([px,py,a]);px+=Math.cos(a)*len/n;py+=Math.sin(a)*len/n;a+=bend/n*(Math.cos(ang)>=0?1:-1)*1.6}
  for(let i=n;i>0;i--){const[q,w,b]=pts[i],s=len*.3*Math.sin(Math.PI*(.12+.8*(1-i/n)))+len*.05;leaf(g,q,w,s,s*.36,b-1.0,pal,lw*.8,false);leaf(g,q,w,s,s*.36,b+1.0,pal,lw*.8,false)}
  g.strokeStyle=INK;g.lineWidth=lw*2;g.lineCap='round';g.beginPath();pts.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.stroke();g.strokeStyle=pal[1];g.lineWidth=lw*.9;g.stroke()}
function flower(g,x,y,r,col,lw=5,n=5,rot=0){g.save();g.translate(x,y);g.rotate(rot);g.lineWidth=lw;g.strokeStyle=INK;for(let i=0;i<n;i++){g.save();g.rotate(i/n*6.283);g.beginPath();g.ellipse(r*.62,0,r*.48,r*.36,0,0,7);const q=g.createRadialGradient(r*.3,0,0,r*.6,0,r*.6);q.addColorStop(0,col[1]);q.addColorStop(1,col[0]);g.fillStyle=q;g.fill();g.stroke();g.strokeStyle='rgba(255,255,255,.7)';g.lineWidth=lw*.8;g.beginPath();g.arc(r*.66,-r*.02,r*.22,3.6,4.8);g.stroke();g.strokeStyle=INK;g.lineWidth=lw;g.restore()}
  g.beginPath();g.arc(0,0,r*.3,0,7);g.fillStyle='#ffc928';g.fill();g.stroke();g.beginPath();g.arc(-r*.08,-r*.1,r*.08,0,7);g.fillStyle='#fff6c0';g.fill();g.restore()}
const PINK=['#ff62c0','#ffc4ea'],YEL=['#ffb81a','#fff0a0'],PUR=['#9a6bff','#e2d0ff'],RED=['#ff5a4a','#ffc0a0'];
function trunk(g,x,w,pal,lw,r){const top=-20,bot=H+140;const p=new Path2D();p.moveTo(x-w*.42,top);p.bezierCurveTo(x-w*.35,300,x-w*.6,600,x-w*.55,800);p.quadraticCurveTo(x-w*.7,900,x-w*1.2,950);p.lineTo(x+w*1.2,950);p.quadraticCurveTo(x+w*.7,900,x+w*.55,800);p.bezierCurveTo(x+w*.6,600,x+w*.35,300,x+w*.45,top);
  g.fillStyle=pal[0];g.fill(p);g.save();g.clip(p);g.fillStyle=pal[2];g.beginPath();g.moveTo(x+w*.12,top);g.bezierCurveTo(x+w*.1,400,x+w*.3,700,x+w*.2,960);g.lineTo(x+w*2,960);g.lineTo(x+w*2,top);g.fill();g.fillStyle=pal[1];g.globalAlpha=.6;g.beginPath();g.ellipse(x-w*.28,380,w*.07,300,.02,0,7);g.fill();g.globalAlpha=1;g.strokeStyle=pal[2];g.lineWidth=lw*.7;g.lineCap='round';for(let i=0;i<9;i++){const y=60+i*95+r()*40;g.beginPath();g.moveTo(x-w*.3+r()*w*.2,y);g.quadraticCurveTo(x,y+18,x+w*.15,y+4);g.stroke()}g.restore();if(lw){g.strokeStyle=INK;g.lineWidth=lw;g.stroke(p)}}
function vine(g,x0,y0,x1,y1,sag,lw,r,fl){const mx=(x0+x1)/2,my=(y0+y1)/2+sag;const P=t=>[(1-t)**2*x0+2*t*(1-t)*mx+t*t*x1,(1-t)**2*y0+2*t*(1-t)*my+t*t*y1];g.lineCap='round';g.beginPath();g.moveTo(x0,y0);g.quadraticCurveTo(mx,my,x1,y1);g.strokeStyle=INK;g.lineWidth=lw*2.4;g.stroke();g.strokeStyle='#4f9a35';g.lineWidth=lw*1.2;g.stroke();const n=Math.max(4,Math.hypot(x1-x0,y1-y0)/70|0);for(let i=1;i<n;i++){const[p,q]=P(i/n);leaf(g,p,q,48+r()*22,34,1.1+(i%2?1:-.2)+r()*.5,r()>.5?G.lime:G.near,lw*.8,false);if(fl&&i%4==2)flower(g,p,q+8,26,r()>.5?PINK:YEL,lw*.7)}}
function grass(g,x,y,s,pal,lw,r){for(let i=-2;i<=2;i++){leaf(g,x+i*s*.16,y+4,s*(1-.13*Math.abs(i))*(0.85+r()*.3),s*.2,-1.57+i*.33,pal,lw,false)}}
function bush(g,x,y,w,h,pal,lw,r,fl){ // rounded leafy mound
  g.fillStyle=pal[2];g.beginPath();g.ellipse(x,y+10,w*.42,h*.22,0,0,7);g.fill();const n=Math.round(w/46);const L=[];for(let k=0;k<3;k++)for(let i=0;i<n;i++){const t=(i+.5+(k%2)*.4)/n*Math.PI;const rr=1-k*.3;L.push([x-Math.cos(t)*w*.5*rr,y-Math.sin(t)*h*rr*.8,Math.atan2(-Math.sin(t)*h,-Math.cos(t)*w*.5),k])}
  g.fillStyle=pal[2];g.beginPath();g.ellipse(x,y,w*.5,h*.85,0,3.14,6.284);g.fill();
  for(const[a,b,c,k]of L)leaf(g,a-Math.cos(c)*40,b-Math.sin(c)*40,h*.42+50+r()*20,h*.2+44,c+(r()-.5)*.5,k==1?G.lime:pal,lw);
  for(let i=0;i<7;i++)leaf(g,x+(i-3)*w*.1,y+20,h*.5+40,h*.2+40,-1.57+(i-3)*.33,i%2?pal:G.lime,lw);
  if(fl)for(let i=0;i<fl;i++){const t=.5+i/(fl)*2.4+r()*.2;flower(g,x-Math.cos(t)*w*.34,y-Math.sin(t)*h*.55,30+r()*8,[PINK,YEL,PUR][i%3],lw*.8,5,r())}}
function ground(g,y0,c,r,lw){const p=new Path2D();p.moveTo(-20,H+160);p.lineTo(-20,y0+20);let x=-20,k=0;while(x<W+280){const s=170+r()*130;p.quadraticCurveTo(x+s/2,y0-26-r()*18,x+s,y0+(k++%2?16:4));x+=s}p.lineTo(W+280,H+160);const q=g.createLinearGradient(0,y0-20,0,H+140);q.addColorStop(0,c[0]);q.addColorStop(1,c[1]);g.fillStyle=q;g.fill(p);if(lw){g.lineWidth=lw;g.strokeStyle=c[2];g.stroke(p)}}
function log(g,x,y,w,h,lw){g.save();g.translate(x,y);const p=new Path2D();p.roundRect(-w/2,-h/2,w,h,h*.45);const q=g.createLinearGradient(0,-h/2,0,h/2);q.addColorStop(0,'#c5813f');q.addColorStop(.5,'#99592a');q.addColorStop(1,'#5f3318');g.fillStyle=q;g.fill(p);g.save();g.clip(p);g.strokeStyle='#5a2f16';g.lineWidth=lw*.8;g.lineCap='round';for(let i=0;i<9;i++){const xx=-w*.42+i*w*.1,yy=-h*.1+(i*37%5)*h*.1;g.beginPath();g.moveTo(xx,yy);g.quadraticCurveTo(xx+w*.05,yy+6,xx+w*.09,yy);g.stroke()}
  g.fillStyle='#7ccf3d';g.beginPath();g.moveTo(-w/2,-h/2);for(let i=0;i<=8;i++)g.quadraticCurveTo(-w*.5+(i+.5)*w*.11,-h*.02+(i%2)*h*.12,-w*.5+(i+1)*w*.11,-h*.22);g.lineTo(w/2,-h);g.lineTo(-w/2,-h);g.fill();g.strokeStyle=INK;g.lineWidth=lw*.7;g.stroke();g.fillStyle='rgba(235,255,170,.6)';g.fillRect(-w*.4,-h*.46,w*.5,h*.07);g.restore();g.strokeStyle=INK;g.lineWidth=lw;g.stroke(p);
  g.beginPath();g.ellipse(w*.45,0,h*.33,h*.5,0,0,7);g.fillStyle='#f0c383';g.fill();g.stroke();g.lineWidth=lw*.6;g.strokeStyle='#a9692f';for(const k of[.68,.38]){g.beginPath();g.ellipse(w*.45,0,h*.33*k,h*.5*k,0,0,7);g.stroke()}g.restore()}
function shroom(g,x,y,s,lw){g.strokeStyle=INK;g.lineWidth=lw;g.fillStyle='#fff2d8';g.beginPath();g.roundRect(x-s*.16,y-s*.5,s*.32,s*.55,s*.1);g.fill();g.stroke();g.beginPath();g.moveTo(x-s*.5,y-s*.45);g.quadraticCurveTo(x-s*.45,y-s*1.1,x,y-s*1.1);g.quadraticCurveTo(x+s*.45,y-s*1.1,x+s*.5,y-s*.45);g.quadraticCurveTo(x,y-s*.3,x-s*.5,y-s*.45);g.fillStyle='#ff5b4d';g.fill();g.stroke();g.fillStyle='#fff';for(const[a,b,c]of[[-.22,-.7,.09],[.08,-.88,.1],[.27,-.62,.07]]){g.beginPath();g.ellipse(x+a*s,y+b*s,c*s,c*s*.8,0,0,7);g.fill()}}
const LIGHT=[['#fffbd0','#c9f29a','#6fd08a'],['#fff4c4','#d6f39a','#7dd59a'],['#f4ffd0','#aee98e','#54bd86'],['#fff0b8','#cfee8a','#6cc777'],['#e8fbff','#b9f0c0','#6fcf9a'],['#fffbd0','#c9f29a','#6fd08a']];
function scene(i){const r=rng(100+i*17),o={};
 // far: soft shapes, no ink
 let c=mk(),g=c.getContext('2d');const L=LIGHT[i];let q=g.createRadialGradient(W*.55,260,60,W*.55,420,1300);q.addColorStop(0,L[0]);q.addColorStop(.45,L[1]);q.addColorStop(1,L[2]);g.fillStyle=q;g.fillRect(0,0,c.width,c.height);
 for(let k=0;k<2;k++){g.globalAlpha=k?.75:.5;const col=k?'#57b878':'#86d48f';for(let j=0;j<9;j++){const x=j*260+r()*150-60,w=40+r()*50+k*20;g.fillStyle=col;g.beginPath();g.moveTo(x-w*.4,-10);g.quadraticCurveTo(x-w*.5,500,x-w*.9,860);g.lineTo(x+w*.9,860);g.quadraticCurveTo(x+w*.5,500,x+w*.4,-10);g.fill()}
  for(let j=0;j<26;j++){g.fillStyle=col;g.beginPath();g.ellipse(j*88+r()*50,r()*90+(k?-20:40),120,90+r()*60,0,0,7);g.fill();g.beginPath();g.ellipse(j*88+r()*50,770+r()*40-k*-20,120,90+r()*70,0,0,7);g.fill()}}g.globalAlpha=1;o.far=c;
 // mid: inked trees and bushes framing an open centre
 c=mk();g=c.getContext('2d');const br=['#9a6236','#d59a58','#6a3d22'];
 trunk(g,130+r()*60,130,br,7,r);trunk(g,W+110-r()*60,150,br,7,r);if(i%2)trunk(g,430+r()*50,80,['#a9764a','#dfae70','#7c4f30'],6,r);else trunk(g,W-190-r()*60,80,['#a9764a','#dfae70','#7c4f30'],6,r);
 for(let j=0;j<9;j++){const x=j*270+r()*80-60;leaf(g,x,-20,240+r()*110,120+r()*30,1.57+(r()-.5)*1.3,j%2?G.near:G.teal,6)}
 vine(g,-20,60+r()*60,760,-20,330,5,r,true);vine(g,W*.66,-20,W+220,140,300,5,r,true);if(i==4){vine(g,430,-20,520,520,60,5,r,true);vine(g,W-240,-20,W-330,560,-40,5,r,true)}
 ground(g,800,['#8ad84f','#4fae3e','#1d6b33'],r,6);
 for(let j=0;j<6;j++){const x=[60,330,610,1500,1790,2060][j]+r()*60;bush(g,x,850+r()*20,300+r()*90,150+r()*70,[G.near,G.teal][j%2],5,r,j%3==0?3:2)}
 o.mid=c;
 // floor
 c=mk();g=c.getContext('2d');ground(g,868,['#a4e65a','#56b843','#2a7d35'],r,6);
 q=g.createRadialGradient(W/2+120,1010,40,W/2+120,1010,800);q.addColorStop(0,'rgba(255,250,170,.6)');q.addColorStop(1,'rgba(255,250,170,0)');g.fillStyle=q;g.fillRect(0,860,c.width,300);
 for(let j=0;j<18;j++){const x=r()*c.width,y=900+r()*190;grass(g,x,y,40+r()*22,G.lime,3.5,r)}
 for(let j=0;j<9;j++){const x=(j<5?r()*560:W-300+r()*500),y=930+r()*150;flower(g,x,y,20+r()*10,[PINK,YEL,PUR,RED][j%4],4,5,r())}
 if(i==1){g.fillStyle='#f2cf8d';g.strokeStyle='#8a5a2a';g.lineWidth=6;g.beginPath();g.moveTo(700,884);g.bezierCurveTo(760,960,250,1000,120,1230);g.lineTo(1960,1230);g.bezierCurveTo(1820,1020,1300,970,1260,884);g.closePath();g.fill();g.stroke();g.fillStyle='#e0b56c';for(let j=0;j<16;j++){g.beginPath();g.ellipse(560+r()*900,960+r()*160,14+r()*20,6+r()*5,0,0,7);g.fill()}}
 o.floor=c;
 // foreground frame, cooler and darker
 c=mk();g=c.getContext('2d');const A=[[-40,1130,-.9],[-30,1000,-.45],[120,1230,-1.25],[W+280,1130,Math.PI+.9],[W+270,1000,Math.PI+.45],[W+110,1230,Math.PI+1.25]];for(const[a,b,t]of A)leaf(g,a,b,360+r()*60,170,t,G.dark,8);
 for(const[a,b,t]of[[-30,-20,.65],[150,-50,1.1],[W+270,-20,Math.PI-.65],[W+90,-50,Math.PI-1.1]])leaf(g,a,b,330+r()*60,160,t,G.dark,8);
 o.fg=c;return o}
function rays(g,t,a=1){g.save();g.globalCompositeOperation='screen';for(let i=0;i<5;i++){const x=820+i*170+Math.sin(t*.7+i)*14,w=70+i%3*40;const q=g.createLinearGradient(x,0,x-300,950);const k=(.20+.06*Math.sin(t*1.3+i*2))*a;q.addColorStop(0,`rgba(255,246,170,${k})`);q.addColorStop(1,'rgba(255,246,170,0)');g.fillStyle=q;g.beginPath();g.moveTo(x-w*.3,-20);g.lineTo(x+w*.6,-20);g.lineTo(x-260+w*1.4,980);g.lineTo(x-420,980);g.fill()}g.restore()}
