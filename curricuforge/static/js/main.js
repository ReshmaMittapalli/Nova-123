/* main.js — shared utilities */
// Scroll progress bar
window.addEventListener('scroll',()=>{
  const bar=document.getElementById('progressBar');
  if(!bar)return;
  const pct=(scrollY/(document.body.scrollHeight-innerHeight))*100;
  bar.style.width=Math.min(pct,100)+'%';
});

// Scroll reveal
const ro=new IntersectionObserver(entries=>{
  entries.forEach(e=>{
    if(e.isIntersecting){e.target.style.opacity='1';e.target.style.transform='translateY(0)';ro.unobserve(e.target);}
  });
},{threshold:.12});
document.querySelectorAll('.feat-card,.stat-pill,.side-fact').forEach(el=>{
  el.style.opacity='0';el.style.transform='translateY(20px)';
  el.style.transition='opacity .6s ease, transform .6s ease';
  ro.observe(el);
});
