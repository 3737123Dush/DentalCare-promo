(() => {
 const bar=document.querySelector('.mobile-actions'), hero=document.querySelector('.hero .action'), contact=document.querySelector('#callback');
 if(!bar||!hero||!contact)return;
 let queued=false;
 const sync=()=>{queued=false;const r=hero.getBoundingClientRect(),c=contact.getBoundingClientRect();bar.hidden=!(r.bottom<0&&c.top>innerHeight-90)};
 const schedule=()=>{if(!queued){queued=true;requestAnimationFrame(sync)}};
 addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule,{passive:true});sync();
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 if(reduced.matches||!('IntersectionObserver' in window)||!Element.prototype.animate)return;
 // Movement supports entry into a new scene; content is never hidden or delayed.
 const active=new Set();
 reduced.addEventListener('change',()=>{if(reduced.matches)for(const a of active)a.cancel()});
 const io=new IntersectionObserver(entries=>{
  for(const entry of entries){if(!entry.isIntersecting)continue;io.unobserve(entry.target);
   if(reduced.matches||entry.target.matches(':focus-within'))continue;
   const a=entry.target.animate([{transform:'translateY(14px)',opacity:.92},{transform:'translateY(0)',opacity:1}],{duration:480,easing:'cubic-bezier(.2,.75,.25,1)'});
   active.add(a);a.finished.then(()=>active.delete(a),()=>active.delete(a));
  }
 },{threshold:.16});
 for(const selector of ['.doctor-photo:not(.hero-portrait)','.story-heading','.journey ol','.cost-data','.clinic-gallery','.contact form','.material-options','.second-doctor']){
   const el=document.querySelector(selector);if(el)io.observe(el);
 }
})();