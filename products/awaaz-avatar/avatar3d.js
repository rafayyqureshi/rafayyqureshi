"use strict";
// Original procedural humanoid robot. No external assets, network or camera.
(function(){
 const stage=document.getElementById('stage'), canvas=document.getElementById('robot3d'), mode=document.getElementById('render-mode'), notice=document.getElementById('render-note');
 if(!stage||!canvas||!mode||!notice)return;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');let frame=0,lost=false,gazeX=0,gazeY=0;
 function fallback(message){cancelAnimationFrame(frame);frame=0;canvas.hidden=true;stage.classList.remove('view3d');mode.value='2d';notice.textContent=message;}
 function init(){
  const ctx=canvas.getContext('2d',{alpha:true});if(!ctx)throw Error('Canvas unavailable');
  // Orthographic ray/ellipsoid intersections with a per-pixel depth buffer and normal-based lighting.
  // This is true procedural 3D geometry, rendered in software without a GPU or external assets.
  let w=0,h=0,aspect=1,depth,pixels,image;
  function begin(){h=Math.min(340,Math.max(160,Math.round(canvas.clientHeight)));w=Math.min(640,Math.max(160,Math.round(h*canvas.clientWidth/Math.max(1,canvas.clientHeight))));aspect=w/h;
   if(canvas.width!==w||canvas.height!==h||!image){canvas.width=w;canvas.height=h;image=ctx.createImageData(w,h);pixels=image.data;depth=new Float32Array(w*h);}pixels.fill(0);depth.fill(-Infinity);}
  function mesh(x,y,z,sx,sy,sz,col,g,rot){
   const [rx,ry,rz]=rot,cx=Math.cos(rx),sxr=Math.sin(rx),cy=Math.cos(ry),syr=Math.sin(ry),cz=Math.cos(rz),szr=Math.sin(rz);
   // R = Rz * Rx * Ry, rotate around the shared head pivot.
   const r00=cz*cy-szr*sxr*syr,r01=-szr*cx,r02=cz*syr+szr*sxr*cy,
   r10=szr*cy+cz*sxr*syr,r11=cz*cx,r12=szr*syr-cz*sxr*cy,
   r20=-cx*syr,r21=sxr,r22=cx*cy;
   y-=.35;const X=r00*x+r01*y+r02*z,Y=r10*x+r11*y+r12*z+.35,Z=r20*x+r21*y+r22*z;
   const ax=1/(sx*sx),ay=1/(sy*sy),az=1/(sz*sz),
   A=r00*r00*ax+r01*r01*ay+r02*r02*az,B=r00*r10*ax+r01*r11*ay+r02*r12*az,C=r00*r20*ax+r01*r21*ay+r02*r22*az,
   D=r10*r10*ax+r11*r11*ay+r12*r12*az,E=r10*r20*ax+r11*r21*ay+r12*r22*az,F=r20*r20*ax+r21*r21*ay+r22*r22*az;
   const ex=Math.hypot(r00*sx,r01*sy,r02*sz),ey=Math.hypot(r10*sx,r11*sy,r12*sz),scale=h/3.75;
   const left=Math.max(0,Math.floor(w/2+(X-ex)*scale)),right=Math.min(w-1,Math.ceil(w/2+(X+ex)*scale)),top=Math.max(0,Math.floor(h/2-(Y+ey-.10)*scale)),bottom=Math.min(h-1,Math.ceil(h/2-(Y-ey-.10)*scale));
   for(let py=top;py<=bottom;py++){const dy=(h/2-py-.5)/scale+.10-Y;for(let px=left;px<=right;px++){const dx=(px+.5-w/2)/scale-X,b=C*dx+E*dy,c=A*dx*dx+2*B*dx*dy+D*dy*dy-1,disc=b*b-F*c;if(disc<0)continue;const dz=(-b+Math.sqrt(disc))/F,worldZ=Z+dz,idx=py*w+px;if(worldZ<=depth[idx])continue;depth[idx]=worldZ;
   let nx=A*dx+B*dy+C*dz,ny=B*dx+D*dy+E*dz,nz=C*dx+E*dy+F*dz;const inv=1/Math.hypot(nx,ny,nz);nx*=inv;ny*=inv;nz*=inv;
   const diffuse=Math.max(0,-.386*nx+.596*ny+.701*nz),rim=(1-Math.max(nz,0))**2,spec=Math.max(0,-.209*nx+.322*ny+.923*nz)**22*g,lit=.37+.66*diffuse,k=idx*4;
   pixels[k]=255*(col[0]*lit+.13*rim+.48*spec);pixels[k+1]=255*(col[1]*lit+.24*rim+.552*spec);pixels[k+2]=255*(col[2]*lit+.29*rim+.60*spec);pixels[k+3]=255;
   }}
  }
  const neutral=[0,0,0],dark=[.10,.15,.20],joint=[.17,.24,.29],chrome=[.56,.67,.71],white=[.86,.91,.92],black=[.035,.055,.07];let smoothX=0,smoothY=0,open=0;
  let lastFrame=-100;
  function render(now){frame=0;if(lost||canvas.hidden)return;if(now-lastFrame<55){frame=requestAnimationFrame(render);return;}lastFrame=now;begin();
   const t=now/1000, female=stage.classList.contains('female'), talking=stage.classList.contains('speaking'), listening=stage.classList.contains('listening'), thinking=stage.classList.contains('thinking'), round=stage.classList.contains('word-round'),wide=stage.classList.contains('word-wide'),motion=!reduced.matches;
   const skin=female?[.73,.64,.68]:[.61,.68,.73],plate=female?[.83,.73,.76]:[.72,.80,.83],accent=female?[.57,.45,.91]:[.18,.76,.78];smoothX+=(gazeX-smoothX)*.09;smoothY+=(gazeY-smoothY)*.09;
   const pose=motion?[Math.sin(t*1.1)*.025+(talking?Math.sin(t*4)*.025:0),smoothX*.13+Math.sin(t*.6)*.035,(listening?-.055:thinking?.045:0)+Math.sin(t*.8)*.015]:neutral;
   const blinkPhase=(t%5.2),blink=motion&&blinkPhase>4.88?Math.max(.08,Math.abs(blinkPhase-5.04)/.16):1;
   const target=talking?(motion?.18+.72*Math.abs(Math.sin(t*(round?12:wide?16:14))):.45):0;open+=(target-open)*.24;
   // Neck and chest, fixed while head turns.
   mesh(0,-1.78,-.20,1.58,.70,.53,dark,.55,neutral);mesh(0,-1.58,.18,1.22,.48,.47,joint,.45,neutral);mesh(0,-1.25,-.04,.36,.49,.36,chrome,.75,neutral);mesh(0,-1.23,.30,.25,.31,.14,dark,.6,neutral);mesh(0,-1.81,.58,.22,.12,.06,accent,.9,neutral);
   const hw=female?.75:.84;
   mesh(0,.28,0,hw,1.03,.70,skin,.64,pose);mesh(0,.25,.38,hw*.90,.85,.41,plate,.55,pose);
   // Side audio housings, sculpted forehead, cheek panels and brow.
   for(const sign of [-1,1]){mesh(sign*(hw+.01),.28,-.02,.18,.30,.25,dark,.7,pose);mesh(sign*(hw+.09),.28,.04,.11,.20,.19,accent,.9,pose);mesh(sign*.43,-.12,.50,.26,.26,.17,skin,.5,pose);}
   mesh(0,.88,.34,hw*.80,.27,.33,dark,.85,pose);mesh(0,.94,.56,.15,.035,.045,accent,.9,pose);
   if(female){for(const sign of [-1,1])mesh(sign*.67,.37,-.12,.19,.72,.40,dark,.55,pose);}else mesh(0,1.12,-.12,.67,.25,.52,dark,.55,pose);
   for(const sign of [-1,1]){const x=sign*.31;mesh(x,.43,.65,.25,.17,.14,dark,.7,pose);mesh(x,.42,.765,.182,.092*blink+.006,.075,white,.55,pose);if(blink>.2){const gx=motion?smoothX*.047:0,gy=motion?smoothY*.025:0;mesh(x+gx,.42+gy,.825,.061,.063*blink+.003,.028,accent,.55,pose);mesh(x+gx,.42+gy,.850,.028,.039*blink+.002,.014,black,.45,pose);mesh(x+gx-.016,.439+gy,.862,.011,.012,.009,white,.2,pose);}mesh(x,.65+(thinking?.045:0),.69,.22,.037,.06,joint,.5,pose);}
   mesh(0,.16,.72,.105,.18,.15,plate,.55,pose);mesh(0,.045,.775,.095,.07,.09,skin,.45,pose);
   // Articulated jaw and lip aperture, synchronized to browser speech state.
   mesh(0,-.42-open*.09,.32,hw*.66,.38,.40,skin,.6,pose);mesh(0,-.30-open*.08,.69,.31,.11+open*.10,.095,joint,.45,pose);
   const mouthWidth=round?.16:wide?.31:.24;mesh(0,-.30-open*.07,.773,mouthWidth,.018+open*.105,.046,black,.15,pose);
   if(open>.25){mesh(0,-.255,.811,mouthWidth*.79,.018,.018,white,.25,pose);mesh(0,-.34-open*.06,.806,mouthWidth*.60,.018,.02,[.52,.30,.37],.2,pose);}
   mesh(0,-.51-open*.07,.69,.14,.03,.052,accent,.75,pose);
   ctx.putImageData(image,0,0);frame=requestAnimationFrame(render);}
  return render;
 }
 let renderer;try{renderer=init();}catch{fallback('Canvas rendering unavailable. The illustrated avatar remains usable.');mode.options[0].disabled=true;return;}
 function switchMode(){if(mode.value==='3d'&&!lost){canvas.hidden=false;stage.classList.add('view3d');notice.textContent='Original software-rendered 3D robot · procedural speech animation (not phoneme-accurate).';if(!frame)frame=requestAnimationFrame(renderer);}else fallback('Illustrated avatar · approximate speaking animation.');}
 canvas.addEventListener('contextlost',e=>{e.preventDefault();lost=true;fallback('Graphics context lost. Using illustrated avatar.');mode.options[0].disabled=true;});
 stage.addEventListener('pointermove',e=>{const r=stage.getBoundingClientRect();gazeX=Math.max(-1,Math.min(1,(e.clientX-r.left-r.width/2)/(r.width/2)));gazeY=Math.max(-1,Math.min(1,-(e.clientY-r.top-r.height/2)/(r.height/2)));});stage.addEventListener('pointerleave',()=>{gazeX=gazeY=0;});mode.addEventListener('change',switchMode);switchMode();
})();
