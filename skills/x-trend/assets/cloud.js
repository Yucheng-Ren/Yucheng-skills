// Buttons must be direct children of a positioned, nonzero-size field.
// Call refresh after changing labels. The host owns selection and detail content.
function trendCloud(field, toggle, onPick, initial = 0) {
  const buttons = Array.from(field.children);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
  let pinned = -1, hover = -1, key = -1, paused = reduce.matches;
  let anchor, last = 0, frame = 0, width, height, down;
  const points = buttons.map((el, i) => {
    const y = 1 - (2*i+1)/buttons.length, r = Math.sqrt(1-y*y), a = i*2.399963;
    return {el, i, x:r*Math.cos(a), y, z:r*Math.sin(a)};
  });
  // Rotate the whole sphere around an axis perpendicular to the selected vector.
  function rotate(u,v,angle) {
    const c=Math.cos(angle), s=Math.sin(angle);
    for(const p of points) {
      const {x,y,z}=p, d=(u*x+v*y)*(1-c);
      p.x=x*c+v*z*s+u*d;
      p.y=y*c-u*z*s+v*d;
      p.z=clamp(z*c+(u*y-v*x)*s,-1,1);
    }
  }
  function front(i, fraction) {
    const {x,y,z}=points[i], r=Math.hypot(x,y);
    rotate(r?y/r:0,r?-x/r:1,Math.atan2(r,z)*fraction);
  }
  function draw(dt, snap) {
    const focus=key>=0?key:hover>=0?hover:pinned;
    if(focus>=0) front(focus, snap?1:1-Math.exp(-dt*11));
    else if(!paused) rotate(.18,Math.sqrt(1-.18**2),dt*.145);
    const sorted=points.slice().sort((a,b)=>b.z-a.z);
    const placed=[];
    for(const p of sorted) {
      const depth=(p.z+1)/2, hot=p.i===focus;
      // Camera depth affects opacity only. Focus cannot reverse the heat order.
      const scale=p.fit*(hot?p.boost:1);
      const w=p.w*scale/2, h=p.h*scale/2;
      const x=width*.5+p.x*(width*.49-w), y=height*.5+p.y*(height*.48-h);
      let best=Infinity, bx=x, by=y;
      // Seek a nearby open spot for rear labels without displacing the foreground.
      for(let k=0;k<100;k++){
        const a=k*2.39996, r=Math.sqrt(k)*width*.029;
        const X=clamp(x+r*Math.cos(a),w+2,width-w-2);
        const Y=clamp(y+r*Math.sin(a),h+2,height-h-2);
        let penalty=0;
        for(const b of placed) penalty+=Math.max(0,w+b.w+5-Math.abs(X-b.x))*Math.max(0,h+b.h+5-Math.abs(Y-b.y));
        if(penalty<best){best=penalty;bx=X;by=Y}
        if(!best)break;
      }
      placed.push({x:bx,y:by,w,h});
      const f=snap||p.X===undefined?1:1-Math.exp(-dt*16);
      p.X=(p.X??bx)*(1-f)+bx*f;
      p.Y=(p.Y??by)*(1-f)+by*f;
      p.s=(p.s??scale)*(1-f)+scale*f;
      const style=p.el.style;
      style.transform='translate('+p.X+'px,'+p.Y+'px) translate(-50%,-50%) scale('+p.s+')';
      style.zIndex=hot?1000:Math.round(100*depth);
      style.opacity=hot?1:.48+.52*depth;
    }
  }
  function tick(now){
    if(document.hidden || !field.clientWidth || !field.clientHeight){frame=0;return}
    const dt=Math.min(.05,(now-last)/1000);
    last=now;frame=0;
    draw(dt,reduce.matches);
    if(!paused||performance.now()<until) frame=requestAnimationFrame(tick);
  }
  let until=0;
  function wake(){
    toggle.textContent=pinned>=0?'取消固定':paused?'开始旋转':'暂停旋转';
    until=performance.now()+900;
    if(!frame) frame=requestAnimationFrame(tick);
  }
  function refresh(){
    width=field.clientWidth;height=field.clientHeight;
    if(!points.length || !width || !height)return;
    const scores=points.map(p=>Number(p.el.getAttribute('data-weight')));
    const valid=points.every((p,i)=>p.el.getAttribute('data-weight')?.trim() &&
      Number.isFinite(scores[i]) && scores[i]>=0);
    const lo=Math.min(...scores), hi=Math.max(...scores);
    // Bound the text footprint as the number of events grows.
    const density=Math.min(1,Math.sqrt(12/points.length));
    const minSize=Math.max(13,width*.032*density);
    const maxSize=Math.max(minSize*1.65,width*.082*density);
    for(const p of points){
      const fraction=valid && hi>lo ? Math.sqrt((scores[p.i]-lo)/(hi-lo)) : .35;
      p.size=minSize+(maxSize-minSize)*fraction;
      p.el.style.fontSize=p.size+'px';
    }
    // Fit all labels together so a long translated name keeps its rank.
    let fit=1;
    for(const p of points){
      p.w=p.el.offsetWidth||1;p.h=p.el.offsetHeight||1;
      fit=Math.min(fit,width*.82/p.w,height*.18/p.h);
    }
    for(const p of points){
      p.fit=fit;
      const next=Math.min(...points.filter(q=>q.size>p.size).map(q=>q.size));
      p.boost=Math.min(1.09,1+.45*(next/p.size-1));
    }
    draw(0,true);wake();
  }
  function pin(i){pinned=i;hover=key=-1;anchor=null;wake()}
  toggle.onclick=()=>{if(pinned<0)paused=!paused;pin(-1)};
  const index=e=>buttons.indexOf(e.target);
  field.onpointermove=e=>{
    if(e.pointerType==='touch'||e.buttons)return;
    if(anchor&&Math.hypot(e.clientX-anchor.x,e.clientY-anchor.y)<9)return;
    const i=index(e);
    if(i<0)return;
    anchor={x:e.clientX,y:e.clientY};hover=i;key=-1;wake();
  };
  field.onpointerleave=()=>{hover=-1;anchor=null;wake()};
  field.onpointerdown=e=>{
    const i=anchor&&Math.hypot(e.clientX-anchor.x,e.clientY-anchor.y)<9?hover:index(e);
    down=i>=0?i:null;
  };
  field.onclick=e=>{
    const i=e.detail&&down!=null?down:index(e);
    down=null;
    if(i>=0){pin(i);onPick(i)}
  };
  field.onfocusin=e=>{if(e.target.matches(':focus-visible')){key=index(e);wake()}};
  field.onfocusout=()=>{key=-1;wake()};
  field.onkeydown=e=>{if(e.key==='Escape')pin(-1)};
  if(points.length)front(initial,1);
  // The host calls refresh() when a hidden tab or view becomes visible.
  new ResizeObserver(refresh).observe(field);
  refresh();
  return {pin,refresh};
}
