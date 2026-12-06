/* INFINITY v5 — actual WebGL 3D point-cloud holograms (no CDN dependency).
   Three modes: orbital reactor, humanoid wireframe avatar, neural world.
   Rendering is decorative and camera/microphone are never started here. */
const holo=document.querySelector('#infinityHolo');
const hero=document.querySelector('#infHeroCanvas');
const MODE_KEY='jarvis_infinity_core_mode';
let currentMode=['reactor','avatar','world'].includes(localStorage.getItem(MODE_KEY))?localStorage.getItem(MODE_KEY):'reactor';
const coreStage=document.querySelector('#coreStage');
if(coreStage)coreStage.dataset.infinityMode=currentMode;
for(const b of document.querySelectorAll('[data-inf-core]')){
 b.classList.toggle('selected',b.dataset.infCore===currentMode);
 b.addEventListener('click',()=>{currentMode=b.dataset.infCore;localStorage.setItem(MODE_KEY,currentMode);coreStage.dataset.infinityMode=currentMode;document.querySelectorAll('[data-inf-core]').forEach(btn=>btn.classList.toggle('selected',btn.dataset.infCore===currentMode));for(const draw of drawers)draw.update(currentMode);});
}
function geometry(mode){
 const points=[];const lines=[];
 const append=(dest,x,y,z)=>dest.push(x,y,z);
 const segment=(a,b)=>{lines.push(...a,...b);};
 if(mode==='reactor'){
  for(let ring=0;ring<6;ring++){
   const radius=.50+ring*.115;
   let last=null;
   for(let j=0;j<=220;j++){
    const t=j/220*Math.PI*2, p=t*(1+ring%2*.25);
    const v=[radius*Math.cos(t),radius*Math.sin(t)*Math.cos(ring*.47),radius*Math.sin(p)*Math.sin(ring*.47)];
    if(last)segment(last,v);last=v;
   }
  }
  for(let j=0;j<600;j++){const t=j*2.399963;const r=Math.sqrt(j/600);append(points,.77*r*Math.cos(t),.77*r*Math.sin(t),.2*Math.sin(j*.19));}
 }else if(mode==='avatar'){
  // Human-like sci-fi AI companion head, neck and shoulders in a 3D wireframe.
  for(let k=0;k<35;k++){
   let last=null;
   for(let j=0;j<=90;j++){
    const t=j/90*Math.PI*2;const s=-1+k/34*2;
    const bulge=Math.sqrt(Math.max(0,1-s*s));
    const v=[.6*bulge*Math.cos(t),.82*s+.07, .48*bulge*Math.sin(t)];
    if(last)segment(last,v);last=v;
   }
  }
  for(let j=0;j<28;j++){
   const angle=j/28*Math.PI*2;let last=null;
   for(let k=0;k<=40;k++){
    const u=-1+k/20,r=Math.sqrt(Math.max(0,1-u*u));const v=[.59*r*Math.cos(angle),.82*u+.07,.46*r*Math.sin(angle)];
    if(last)segment(last,v);last=v;
   }
  }
  for(let side of [-1,1]){
   for(let j=0;j<=36;j++){const angle=j/36*Math.PI*2;append(points,side*.24+.115*Math.cos(angle),.20+.06*Math.sin(angle),.47)}
   let prior=[side*.21,-.72,.1];
   for(let j=1;j<30;j++){const t=j/29*Math.PI/2;const a=[side*(.2+.65*Math.sin(t)),-.72-.2*Math.sin(t),.1+.2*Math.cos(t)];segment(prior,a);prior=a;}
  }
  for(let j=0;j<=26;j++){const t=j/26*Math.PI;append(points,-.2+.4*j/26,-.32-.04*Math.sin(t),.48);}
 }else{
  // Orbital planet with latitudes, longitudes, network satellites and rings.
  for(let lat=-7;lat<=7;lat++){
   const v=lat/9*Math.PI/2;let last=null;
   for(let j=0;j<=150;j++){const t=j/150*Math.PI*2;const a=[.67*Math.cos(v)*Math.cos(t),.67*Math.sin(v),.67*Math.cos(v)*Math.sin(t)];if(last)segment(last,a);last=a;}
  }
  for(let lng=0;lng<24;lng++){
   let last=null;for(let j=0;j<=100;j++){const v=(j/100-.5)*Math.PI;const a=[.67*Math.cos(v)*Math.cos(lng*Math.PI/12),.67*Math.sin(v),.67*Math.cos(v)*Math.sin(lng*Math.PI/12)];if(last)segment(last,a);last=a;}
  }
  for(let j=0;j<250;j++){const t=j*2.399,r=Math.sqrt(j/250);append(points,1.1*r*Math.cos(t),.2*Math.sin(j*.37),1.1*r*Math.sin(t));}
 }
 return {points:new Float32Array(points),lines:new Float32Array(lines)};
}
function makeRenderer(canvas,mode){
 if(!canvas)return null;
 let gl=canvas.getContext('webgl',{alpha:true,antialias:true,premultipliedAlpha:false});
 if(!gl){const ctx=canvas.getContext('2d');return {update(){},draw(t){if(!ctx)return;const r=canvas.getBoundingClientRect();if(r.width<1||r.height<1)return;canvas.width=Math.round(r.width);canvas.height=Math.round(r.height);ctx.clearRect(0,0,canvas.width,canvas.height);ctx.strokeStyle='rgba(49,202,255,.5)';for(let i=0;i<5;i++){ctx.beginPath();ctx.ellipse(canvas.width/2,canvas.height/2,(80+i*12),(50+i*8),t*.0001+i*.4,0,Math.PI*2);ctx.stroke();}}};}
 const vertex=`attribute vec3 aPos;uniform float uTime;uniform float uPulse;uniform float uSize;varying float vGlow;void main(){float angle=uTime;float c=cos(angle),s=sin(angle);vec3 a=vec3(aPos.x*c+aPos.z*s,aPos.y,-aPos.x*s+aPos.z*c);float tilt=0.27;float ct=cos(tilt),st=sin(tilt);a=vec3(a.x,a.y*ct-a.z*st,a.y*st+a.z*ct);float depth=3.0-a.z*.65;gl_Position=vec4(a.x*1.55/depth, a.y*1.55/depth,0.0,1.0);gl_PointSize=(uSize*(2.5+uPulse*.45))/depth;vGlow=.45+max(0.,a.z)*.4;}`;
 const fragment=`precision mediump float;uniform vec3 uColor;varying float vGlow;void main(){float d=length(gl_PointCoord-vec2(.5));float a=1.0-smoothstep(.22,.5,d);gl_FragColor=vec4(uColor,vGlow*a);}`;
 const lineVertex=`attribute vec3 aPos;uniform float uTime;uniform float uPulse;uniform float uSize;varying float vGlow;void main(){float angle=uTime;float c=cos(angle),s=sin(angle);vec3 a=vec3(aPos.x*c+aPos.z*s,aPos.y,-aPos.x*s+aPos.z*c);float tilt=.27;float ct=cos(tilt),st=sin(tilt);a=vec3(a.x,a.y*ct-a.z*st,a.y*st+a.z*ct);float depth=3.-a.z*.65;gl_Position=vec4(a.x*1.55/depth,a.y*1.55/depth,0.,1.);gl_PointSize=2.;vGlow=.19+max(0.,a.z)*.23+uPulse*.10;}`;
 const lineFrag=`precision mediump float;uniform vec3 uColor;varying float vGlow;void main(){gl_FragColor=vec4(uColor,vGlow);}`;
 const compile=(type,source)=>{const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;};
 const program=(vs,fs)=>{const p=gl.createProgram();gl.attachShader(p,compile(gl.VERTEX_SHADER,vs));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p;};
 let pr,lp;try{pr=program(vertex,fragment);lp=program(lineVertex,lineFrag);}catch(err){console.warn('WebGL unavailable:',err);return {update(){},draw(){}};}
 const geom={};const buffer={};
 for(const m of ['reactor','avatar','world']){
  geom[m]=geometry(m);buffer[m]={};for(const key of ['points','lines']){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,geom[m][key],gl.STATIC_DRAW);buffer[m][key]=b;}
 }
 let active=mode;
 gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE);
 function render(t){const r=canvas.getBoundingClientRect();const dpr=Math.min(1.8,window.devicePixelRatio||1);const w=Math.round(r.width*dpr),h=Math.round(r.height*dpr);if(!w||!h)return;if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
  const css=getComputedStyle(document.documentElement).getPropertyValue('--accent-rgb').trim();const matches=css.match(/[\d.]+/g)||['49','202','255'];const color=matches.slice(0,3).map(x=>Number(x)/255);
  const speaking=document.body.classList.contains('speaking')||document.body.classList.contains('listening');
  for(const [p,key,kind] of [[lp,'lines',gl.LINES],[pr,'points',gl.POINTS]]){
   gl.useProgram(p);gl.uniform1f(gl.getUniformLocation(p,'uTime'),t*.00022);gl.uniform1f(gl.getUniformLocation(p,'uPulse'),speaking?1.0:Math.sin(t*.001)*.12);gl.uniform1f(gl.getUniformLocation(p,'uSize'),dpr*4.2);
   gl.uniform3fv(gl.getUniformLocation(p,'uColor'),new Float32Array(color));gl.bindBuffer(gl.ARRAY_BUFFER,buffer[active][key]);const index=gl.getAttribLocation(p,'aPos');gl.enableVertexAttribArray(index);gl.vertexAttribPointer(index,3,gl.FLOAT,false,0,0);gl.drawArrays(kind,0,geom[active][key].length/3);
  }
 }
 return {update(mode){active=mode},draw:render};
}
const drawers=[];
const drawCore=makeRenderer(holo,currentMode),drawHero=makeRenderer(hero,'world');
if(drawCore)drawers.push(drawCore);
if(drawHero)drawers.push({update(){},draw(t){drawHero.draw(t);}});
function tick(t){if(!document.hidden){if(!document.body.classList.contains('reduced-motion')){drawCore?.draw(t);drawHero?.draw(t*.73);}else if(!tick.staticDraw){drawCore?.draw(0);drawHero?.draw(0);tick.staticDraw=true;}if(!document.body.classList.contains('reduced-motion'))tick.staticDraw=false;}requestAnimationFrame(tick);}
requestAnimationFrame(tick);
