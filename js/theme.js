/* Light/Dark theme. Loaded in <head> so there is no flash. Saved in localStorage ("ds_theme"). */
(function(){
  var KEY='ds_theme',root=document.documentElement,saved=null;root.classList.add('js');
  try{saved=localStorage.getItem(KEY)}catch(e){}
  var theme=saved||(window.matchMedia&&matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');
  root.setAttribute('data-theme',theme);
  function label(btn,t){var next=t==='dark'?'light':'dark';btn.setAttribute('aria-label','Switch to '+next+' mode');btn.setAttribute('title','Switch to '+next+' mode');btn.setAttribute('aria-pressed',t==='light')}
  document.addEventListener('DOMContentLoaded',function(){
    var btn=document.getElementById('themeToggle');if(!btn)return;label(btn,theme);
    btn.addEventListener('click',function(){
      theme=root.getAttribute('data-theme')==='dark'?'light':'dark';
      root.setAttribute('data-theme',theme);try{localStorage.setItem(KEY,theme)}catch(e){}label(btn,theme);
    });
  });
})();
