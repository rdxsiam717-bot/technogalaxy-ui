(function(){
'use strict';
var root=document.documentElement;
function syncToggle(){
  var btn=document.querySelector('[data-theme-toggle]');
  if(!btn){return;}
  var dark=root.dataset.theme==='dark';
  btn.setAttribute('aria-pressed',dark?'true':'false');
  btn.setAttribute('aria-label',dark?'Switch to light theme':'Switch to dark theme');
  btn.firstElementChild.innerHTML=dark?'\u2600':'\u263E';
}
var toggle=document.querySelector('[data-theme-toggle]');
if(toggle){
  toggle.addEventListener('click',function(){
    var next=root.dataset.theme==='dark'?'light':'dark';
    root.dataset.theme=next;
    try{localStorage.setItem('tg-theme',next);}catch(e){}
    syncToggle();
  });
  syncToggle();
}
var today=document.querySelector('[data-today]');
if(today){
  today.textContent=new Date().toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
}
var activeFilters={};
function applyVisibility(){
  var q='';
  var searchEl=document.querySelector('[data-site-search]');
  if(searchEl){q=searchEl.value.trim().toLowerCase();}
  var shown=0;
  document.querySelectorAll('main [data-tags], main [data-search-item]').forEach(function(el){
    var tags=(el.getAttribute('data-tags')||'').split(/\s+/);
    var ok=true;
    Object.keys(activeFilters).forEach(function(name){
      var f=activeFilters[name];
      if(f==='all'){return;}
      var scope=document.querySelector('[data-filter-scope="'+name+'"]');
      var inScope=scope?scope.contains(el):!el.classList.contains('tool-card')&&!el.classList.contains('offer-card');
      if(inScope&&tags.indexOf(f)===-1){ok=false;}
    });
    if(ok&&q&&el.hasAttribute('data-search-item')){
      ok=el.textContent.toLowerCase().indexOf(q)>-1;
    }
    el.hidden=!ok;
    if(ok&&el.hasAttribute('data-search-item')){shown++;}
  });
  document.querySelectorAll('[data-scope-count]').forEach(function(counter){
    var name=counter.getAttribute('data-scope-count');
    var scope=document.querySelector('[data-filter-scope="'+name+'"]');
    if(!scope){return;}
    var n=0;
    scope.querySelectorAll('[data-tags]').forEach(function(el){if(!el.hidden){n++;}});
    counter.textContent=(activeFilters[name]&&activeFilters[name]!=='all')?n+' shown':'';
  });
  var counter=document.querySelector('[data-result-count]');
  if(counter&&searchEl){
    counter.textContent=q?shown+' match'+(shown===1?'':'es')+' for \u201C'+searchEl.value.trim()+'\u201D':'';
  }
  var empty=document.querySelector('[data-empty-note]');
  if(empty){
    var anyVisible=false;
    document.querySelectorAll('main [data-search-item]').forEach(function(el){if(!el.hidden){anyVisible=true;}});
    empty.hidden=anyVisible;
  }
}
document.querySelectorAll('[data-filter-group]').forEach(function(group){
  var name=group.getAttribute('data-filter-group');
  var buttons=group.querySelectorAll('[data-filter]');
  buttons.forEach(function(btn){
    btn.addEventListener('click',function(){
      buttons.forEach(function(b){b.setAttribute('aria-pressed','false');});
      btn.setAttribute('aria-pressed','true');
      activeFilters[name]=btn.getAttribute('data-filter');
      applyVisibility();
    });
  });
});
var search=document.querySelector('[data-site-search]');
if(search){
  search.addEventListener('input',applyVisibility);
  document.addEventListener('keydown',function(ev){
    var tag=(document.activeElement&&document.activeElement.tagName)||'';
    if((ev.key==='/'&&tag!=='INPUT'&&tag!=='TEXTAREA')||((ev.metaKey||ev.ctrlKey)&&ev.key.toLowerCase()==='k')){
      ev.preventDefault();search.focus();
    }
  });
}
var form=document.querySelector('[data-search-form]');
if(form){form.addEventListener('submit',function(ev){ev.preventDefault();});}
document.querySelectorAll('[data-bookmark]').forEach(function(btn,i){
  var key='tg-bookmark-'+i;
  try{if(localStorage.getItem(key)==='1'){btn.setAttribute('aria-pressed','true');}}catch(e){}
  btn.addEventListener('click',function(){
    var on=btn.getAttribute('aria-pressed')!=='true';
    btn.setAttribute('aria-pressed',on?'true':'false');
    try{localStorage.setItem(key,on?'1':'0');}catch(e){}
  });
});
document.querySelectorAll('[data-listen]').forEach(function(btn){
  btn.addEventListener('click',function(){
    var text=btn.getAttribute('data-listen');
    if('speechSynthesis' in window){
      window.speechSynthesis.cancel();
      var utter=new SpeechSynthesisUtterance(text);
      utter.lang='en-GB';
      window.speechSynthesis.speak(utter);
    }else{
      btn.textContent='Listen unavailable in this browser';
    }
  });
});
})();
