/* Digital Shivv main script: content overrides, menu, animations, filters, search, page transitions */
(function(){
  var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  // 1) Admin content (content.json for everyone; this browser's saved edits for preview)
  function apply(o){
    $$('[data-c]').forEach(function(el){var v=o[el.dataset.c];if(v==null)return;var a=el.dataset.attr;
      if(a){if(el.dataset.strip)v=v.replace(el.dataset.strip,'');el.setAttribute(a,(el.dataset.pre||'')+v+(el.dataset.post||''));if(el.hasAttribute('data-txt'))el.textContent=o[el.dataset.c]}else el.textContent=v});
    Object.keys(o).forEach(function(k){if(k.indexOf('var:')===0)document.documentElement.style.setProperty(k.slice(4),o[k])});
  }
  fetch('/content.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():{}}).catch(function(){return{}}).then(function(d){
    try{Object.assign(d,JSON.parse(localStorage.getItem('ds_overrides')||'{}'))}catch(e){}apply(d)});
  // 2) Mobile menu
  var mb=document.getElementById('menuBtn'),nav=document.getElementById('nav');
  if(mb)mb.addEventListener('click',function(){var o=nav.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
  // 3) FAQ: one open at a time
  $$('.faq details').forEach(function(d){d.addEventListener('toggle',function(){if(d.open)$$('.faq details').forEach(function(x){if(x!==d)x.open=false})})});
  // 4) Scroll reveal: each element animates once. Items that enter together are staggered left-to-right, top-to-bottom.
  $$('.split,.seo-split,.ab-founder,.ab-mv').forEach(function(c){$$(':scope > .reveal',c).slice(0,2).forEach(function(el,i){if(!/reveal-[lr]\b/.test(el.className))el.classList.add(i?'reveal-r':'reveal-l')})});
  if('IntersectionObserver' in window&&!reduce){
    var io=new IntersectionObserver(function(es){
      es.filter(function(e){return e.isIntersecting}).sort(function(a,b){var A=a.boundingClientRect,B=b.boundingClientRect;return Math.abs(A.top-B.top)>20?A.top-B.top:A.left-B.left}).forEach(function(e,i){
        var el=e.target,d=Math.min(i,5)*80;el.style.setProperty('--d',d+'ms');el.classList.add('show');io.unobserve(el);
        setTimeout(function(){el.classList.add('rv-done');el.style.removeProperty('--d')},d+800)})
    },{threshold:.12,rootMargin:'0px 0px -40px 0px'});
    $$('.reveal').forEach(function(el){io.observe(el)});
  }else $$('.reveal').forEach(function(el){el.classList.add('show','rv-done')});
  // 5) Filters + search (portfolio and blog)
  $$('[data-scope]').forEach(function(scope){
    var g=scope.querySelector('[data-filter-group]'),q=scope.querySelector('[data-search]'),items=$$('[data-cat]',scope),empty=scope.querySelector('[data-empty]'),cur='all';
    function run(){var t=q?q.value.toLowerCase().trim():'',n=0;items.forEach(function(i){var ok=(cur==='all'||i.dataset.cat===cur)&&(!t||i.textContent.toLowerCase().indexOf(t)>-1);i.hidden=!ok;if(ok){n++;i.classList.add('show','rv-done')}});if(empty)empty.hidden=n>0}
    function pick(b){cur=b.dataset.filter;$$('.chip',g).forEach(function(c){c.classList.toggle('on',c===b)});run()}
    if(g)g.addEventListener('click',function(e){var b=e.target.closest('[data-filter]');if(b)pick(b)});
    if(q)q.addEventListener('input',run);
    var want=new URLSearchParams(location.search).get('cat');if(g&&want){var b=$$('[data-filter]',g).filter(function(x){return x.dataset.filter===want})[0];if(b)pick(b)}
  });
  if(/[?&]sent=1/.test(location.search))$$('[data-sent]').forEach(function(p){p.hidden=false});
  // 6) Page transition (fade out before navigating to another page of this site)
  if(!reduce){document.addEventListener('click',function(e){var a=e.target.closest('a');if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||e.button||a.target||a.hasAttribute('download'))return;
      var u=new URL(a.href,location.href);if(u.origin!==location.origin||(u.pathname===location.pathname&&u.search===location.search))return;
      e.preventDefault();document.body.classList.add('leaving');setTimeout(function(){location.href=u.href},200)});
    window.addEventListener('pageshow',function(){document.body.classList.remove('leaving')})}

  // 7) Contact form: send to the server function, redirect to /thank-you/ only on success
  var cf=document.getElementById('contactForm');
  if(cf){
    var btn=document.getElementById('cfBtn'),err=document.getElementById('cfErr'),label=btn.textContent;
    var uid=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():String(Date.now())+Math.random().toString(16).slice(2);
    document.getElementById('cfId').value=uid;document.getElementById('cfTs').value=Date.now();
    var show=function(m){err.textContent=m;err.hidden=false;err.scrollIntoView({block:'center',behavior:reduce?'auto':'smooth'})};
    cf.addEventListener('submit',function(e){
      e.preventDefault();err.hidden=true;
      $$('.bad',cf).forEach(function(x){x.classList.remove('bad')});
      var bad=$$('[required]',cf).filter(function(x){return !x.value.trim()||(x.type==='email'&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(x.value.trim()))});
      var ph=cf.elements.phone;if(ph.value.replace(/\D/g,'').length<8||ph.value.replace(/\D/g,'').length>15){if(bad.indexOf(ph)<0)bad.push(ph)}
      var u=cf.elements.website;if(u.value.trim()&&!/^https?:\/\/.+\..+/i.test(u.value.trim())){bad.push(u)}
      if(bad.length){bad.forEach(function(x){x.classList.add('bad')});bad[0].focus();show('Please check the highlighted fields and try again.');return}
      btn.disabled=true;btn.textContent='Sending...';
      var data={};new FormData(cf).forEach(function(v,k){data[k]=v});
      fetch(cf.action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
        .then(function(r){return r.json().catch(function(){return{}}).then(function(j){return{ok:r.ok&&j.ok,j:j}})})
        .then(function(x){if(x.ok){location.href='/thank-you/'}else throw new Error(x.j&&x.j.error||'fail')})
        .catch(function(er){btn.disabled=false;btn.textContent=label;show((er&&er.message&&er.message!=='fail'&&er.message!=='Failed to fetch')?er.message:'Sorry, we could not send your message. Please try again, or contact us on WhatsApp at +91 93541 47191.')});
    });
  }
  var y=document.getElementById('year');if(y)y.textContent=new Date().getFullYear();
})();
