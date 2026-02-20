/* bg.js — animated orb canvas background */
(function(){
  const c=document.getElementById('bgCanvas');
  if(!c)return;
  const ctx=c.getContext('2d');
  let W,H,orbs;
  function resize(){W=c.width=innerWidth;H=c.height=innerHeight;initOrbs()}
  function initOrbs(){
    orbs=[
      {x:W*.15,y:H*.2,r:450,dx:.16,dy:.1,col:'rgba(125,243,225,',op:.13},
      {x:W*.85,y:H*.75,r:380,dx:-.13,dy:.15,col:'rgba(184,169,255,',op:.11},
      {x:W*.5,y:H*.5,r:280,dx:.08,dy:-.16,col:'rgba(255,219,138,',op:.07},
      {x:W*.2,y:H*.85,r:240,dx:.18,dy:-.09,col:'rgba(255,138,180,',op:.06},
    ];
  }
  function draw(){
    ctx.clearRect(0,0,W,H);
    orbs.forEach(o=>{
      const g=ctx.createRadialGradient(o.x,o.y,0,o.x,o.y,o.r);
      g.addColorStop(0,o.col+o.op+')');g.addColorStop(1,o.col+'0)');
      ctx.fillStyle=g;ctx.beginPath();ctx.arc(o.x,o.y,o.r,0,Math.PI*2);ctx.fill();
      o.x+=o.dx;o.y+=o.dy;
      if(o.x<-o.r||o.x>W+o.r)o.dx*=-1;
      if(o.y<-o.r||o.y>H+o.r)o.dy*=-1;
    });
    requestAnimationFrame(draw);
  }
  window.addEventListener('resize',resize);
  resize();draw();
})();
