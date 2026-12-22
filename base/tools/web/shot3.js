// node shot3.js job.json : render meshes with explicit pinhole cameras
const fs=require('fs');const {chromium}=require('playwright');
(async()=>{const job=JSON.parse(fs.readFileSync(process.argv[2]));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const three=fs.readFileSync(require('path').join(__dirname,'vendor','three.min.js'),'utf8');
for(const v of job.views){const p=await b.newPage({viewport:{width:v.w,height:v.h}});
p.on('console',m=>console.log('page:',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.setContent('<html><body style="margin:0;overflow:hidden"></body></html>');await p.addScriptTag({content:three});
await p.evaluate(({meshes,v,bg})=>{
 const S=new THREE.Scene();S.background=new THREE.Color(bg||'#f3f4f6');
 const dec=(s,T)=>{const r=atob(s),a=new Uint8Array(r.length);for(let i=0;i<r.length;i++)a[i]=r.charCodeAt(i);return new T(a.buffer)};
 for(const m of meshes){if(v.hide&&v.hide.includes(m.name))continue;const g=new THREE.BufferGeometry();
  const P=dec(m.v,Float32Array),F=dec(m.f,Uint32Array);const Q=new Float32Array(F.length*3);for(let i=0;i<F.length;i++)for(let k=0;k<3;k++)Q[3*i+k]=P[3*F[i]+k];
  g.setAttribute('position',new THREE.BufferAttribute(Q,3));g.computeVertexNormals();
  const mat=new THREE.MeshStandardMaterial({color:m.color,roughness:m.rough??0.7,metalness:m.metal??0,side:THREE.DoubleSide,transparent:!!m.alpha,opacity:m.alpha||1,flatShading:true});
  if(v.clip){mat.clippingPlanes=[new THREE.Plane(new THREE.Vector3(...v.clip.slice(0,3)),v.clip[3])]}
  const M=new THREE.Mesh(g,mat);M.castShadow=!m.noshadow;M.receiveShadow=true;S.add(M);
  if(m.edges!==false){const e=new THREE.LineSegments(new THREE.EdgesGeometry(g,30),new THREE.LineBasicMaterial({color:0x20242a,transparent:true,opacity:m.edgeop??0.55,clippingPlanes:v.clip?[new THREE.Plane(new THREE.Vector3(...v.clip.slice(0,3)),v.clip[3])]:null}));if(!v.noedges)S.add(e)}
 }
 let c;if(v.ortho){const h=v.ortho/2,w=h*v.w/v.h;c=new THREE.OrthographicCamera(-w,w,h,-h,1,5000)}else c=new THREE.PerspectiveCamera(v.fov,v.w/v.h,5,5000);
 c.up.set(...(v.up||[0,0,1]));c.position.set(...v.pos);c.lookAt(...v.at);c.updateMatrixWorld();
 S.add(new THREE.AmbientLight(0xffffff,v.amb??0.55));const L=new THREE.DirectionalLight(0xffffff,v.dir??0.8);L.position.set(...(v.light||[v.pos[0]+200,v.pos[1]-100,v.pos[2]+400]));L.target.position.set(...v.at);S.add(L.target);
 if(v.shadow){L.castShadow=true;L.shadow.mapSize.set(4096,4096);const s=v.shadow;Object.assign(L.shadow.camera,{left:-s,right:s,top:s,bottom:-s,near:1,far:3000});L.shadow.bias=-0.0006;L.shadow.normalBias=0.3}
 S.add(L);
 const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(v.w,v.h);R.localClippingEnabled=true;R.shadowMap.enabled=!!v.shadow;R.shadowMap.type=THREE.PCFSoftShadowMap;document.body.appendChild(R.domElement);R.render(S,c);
 },{meshes:job.meshes,v,bg:job.bg});
 await p.screenshot({path:v.out});await p.close();console.log(v.out)}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
