export function renderMemoryGraph(container, graph) {
 const nodes=Array.isArray(graph.nodes)?graph.nodes.slice(0,10000):[];
 if(!nodes.length){const p=document.createElement('p');p.textContent='No approved memories to display.';container.append(p);return;}
 const canvas=document.createElement('canvas');canvas.width=800;canvas.height=400;canvas.style.maxWidth='100%';
 canvas.setAttribute('aria-label','Interactive local memory relationship visualization');canvas.tabIndex=0;
 const details=document.createElement('p');details.textContent=`${nodes.length} approved nodes; ${graph.edges.length} inferred keyword links. Use arrow keys to rotate.`;
 container.append(details,canvas);
 const gl=canvas.getContext('webgl',{antialias:true,preserveDrawingBuffer:false});
 if(!gl){canvas.remove();details.textContent+=' WebGL unavailable; see text output.';return;}
 const vs='attribute vec3 a; uniform float angle; varying float depth; void main(){float x=a.x*cos(angle)+a.z*sin(angle);float z=-a.x*sin(angle)+a.z*cos(angle);float w=1.6+z*.45;gl_Position=vec4(x*.72/w,a.y*.95/w,z*.22,1.0);gl_PointSize=2.5+z;depth=z;}';
 const fs='precision mediump float; varying float depth; void main(){gl_FragColor=vec4(.15,.68+depth*.13,.95,.7);}';
 const shader=(type,src)=>{const sh=gl.createShader(type);gl.shaderSource(sh,src);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error('WebGL shader unavailable');return sh;};
 const program=gl.createProgram();const vertex=shader(gl.VERTEX_SHADER,vs),fragment=shader(gl.FRAGMENT_SHADER,fs);
 gl.attachShader(program,vertex);gl.attachShader(program,fragment);gl.linkProgram(program);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error('WebGL link unavailable');
 gl.useProgram(program);
 const points=new Float32Array(nodes.length*3);const indices=new Map();
 nodes.forEach((n,i)=>{const y=1-2*(i+.5)/nodes.length,r=Math.sqrt(Math.max(0,1-y*y)),a=i*2.399963229728653;points.set([Math.cos(a)*r,y,Math.sin(a)*r],i*3);indices.set(n.id,i);});
 const links=[];for(const edge of graph.edges.slice(0,20000)){const a=indices.get(edge.source),b=indices.get(edge.target);if(a!==undefined&&b!==undefined)links.push(...points.subarray(a*3,a*3+3),...points.subarray(b*3,b*3+3));}
 const location=gl.getAttribLocation(program,'a'),angleUniform=gl.getUniformLocation(program,'angle');
 const buffer=(data)=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);return b;};
 const pb=buffer(points),lb=buffer(new Float32Array(links));
 let angle=0;
 function draw(){
  gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(.02,.06,.1,1);gl.clear(gl.COLOR_BUFFER_BIT);
  gl.uniform1f(angleUniform,angle);gl.enableVertexAttribArray(location);
  gl.bindBuffer(gl.ARRAY_BUFFER,lb);gl.vertexAttribPointer(location,3,gl.FLOAT,false,0,0);gl.drawArrays(gl.LINES,0,links.length/3);
  gl.bindBuffer(gl.ARRAY_BUFFER,pb);gl.vertexAttribPointer(location,3,gl.FLOAT,false,0,0);gl.drawArrays(gl.POINTS,0,nodes.length);
 }
 canvas.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();angle+=(e.key==='ArrowLeft'?-1:1)*.15;draw();}});
 let dragging=false,last=0;
 canvas.addEventListener('pointerdown',e=>{dragging=true;last=e.clientX;canvas.setPointerCapture(e.pointerId);});
 canvas.addEventListener('pointermove',e=>{if(dragging){angle+=(e.clientX-last)*.008;last=e.clientX;draw();}});
 canvas.addEventListener('pointerup',()=>{dragging=false;});canvas.addEventListener('pointercancel',()=>{dragging=false;});
 draw();
 const search=document.createElement('input');search.placeholder='Search node titles';search.setAttribute('aria-label','Search memory graph');const list=document.createElement('ul');
 const show=()=>{list.replaceChildren();for(const item of nodes.filter(n=>n.title.toLowerCase().includes(search.value.toLowerCase())).slice(0,30)){const li=document.createElement('li');li.textContent=item.title+' — '+item.kind;list.append(li);}};
 search.addEventListener('input',show);container.append(search,list);show();
}
