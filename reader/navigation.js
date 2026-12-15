let overviewY=0,navX=0;
function published(s){
 const raw=String(s.published||''),d=new Date(raw);
 if(!Number.isFinite(+d))return '';
 const timed=/\d{1,2}:\d{2}/.test(raw)&&!s.name.includes('døgnrapport');
 const opts={timeZone:'Europe/Copenhagen'};
 return d.toLocaleDateString('da-DK',{...opts,day:'numeric',month:'short',year:'numeric'})+
  (timed?' kl. '+d.toLocaleTimeString('da-DK',{...opts,hour:'2-digit',minute:'2-digit'}):'')
}
function sourceInfo(sources){
 const dialog=$('sources');
 dialog.replaceChildren();
 for(const s of sources){
  const title=document.createElement('strong');
  title.textContent=s.name+' · '+published(s);
  const link=document.createElement('a');
  link.textContent=s.title+' ↗';
  if(/^https?:\/\//i.test(s.url))link.href=s.url;
  link.target='_blank';link.rel='noopener noreferrer';
  dialog.append(title,link)
 }
 const close=document.createElement('button');
 close.textContent='Luk';close.onclick=()=>dialog.close?dialog.close():dialog.removeAttribute('open');
 dialog.append('Resumé baseret på RSS. Baggrunden er en AI-forklaring.',close);
 if(dialog.showModal)dialog.showModal();else dialog.setAttribute('open','');
}
function svg(content){
 return '<svg aria-hidden="true" viewBox="0 0 48 36" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'+content+'</svg>'
}
function newspaper(up){
 return svg('<rect x="3" y="4" width="32" height="25" rx="4"/><path d="M9 10h8v7H9zM22 10h8m-8 5h8M9 21h17M9 25h13"/>'+
 '<circle cx="36" cy="24" r="11" fill="var(--tone)" stroke="#151719"/>'+
 '<g transform="rotate('+(up?0:180)+' 36 24)" stroke="none" fill="#121416"><path d="M29 22h3v8h-3zM33 22l3-4q2-3 3 0l-1 4h4q2 0 1 3l-2 5h-8z"/></g>')
}
function dock(i){
 const panel=feedbackPanel(i),[less,more,note]=panel.children;
 function icon(b,name,picture){
  b.setAttribute('aria-label',name);b.title=name;b.innerHTML=picture;return b
 }
 function arrow(dir,name){
  const b=icon(document.createElement('button'),name,svg('<path transform="rotate('+(dir>0?180:0)+' 24 18)" d="M24 32V4L13 15M24 4l11 11"/>'));
  b.append(name);b.onclick=()=>move(dir);
  const list=ids();b.disabled=list[list.indexOf(i)+dir]===undefined;
  return b
 }
 icon(more,'Mere som dette',newspaper(true));more.style.setProperty('--tone','#91e7ab');
 icon(less,'Mindre af dette',newspaper(false));less.style.setProperty('--tone','#ff796f');
 const home=icon(document.createElement('button'),'Tilbage til oversigten',svg('<path d="M7 17L24 3l17 14M12 14v18h9V21h6v11h9V14"/>'));
 home.className='home';home.onclick=closeReader;
 note.setAttribute('role','status');
 panel.replaceChildren(arrow(-1,'Forrige'),more,home,less,arrow(1,'Næste'),note);
 $('dock').replaceChildren(panel)
}
function openStory(i){
 if($('reader').hidden){overviewY=window.scrollY;navX=$('nav').scrollLeft}
 current=i;
 if(!read.includes(i))read.push(i);
 const a=records[i],s=a.sources[0];
 $('reader').hidden=false;document.body.style.overflow='hidden';
 $('hero').textContent=stories[i][3];
 $('article').innerHTML='<div class="byline">'+esc(a.section)+'<span>'+esc(published(s))+
 ' · <button aria-haspopup="dialog">'+esc(a.sources.length>1?a.sources.length+' kilder':s.name)+'</button></span></div><h2>'+
 esc(a.title)+'</h2><p>'+esc(a.summary)+'</p>';
 $('article').querySelector('button').onclick=()=>sourceInfo(a.sources);
 background(i);dock(i);
 $('save').textContent=saved.includes(i)?'★':'☆';
 $('reading').scrollTop=0
}
function closeReader(){
 $('reader').hidden=true;document.body.style.overflow='';render();
 $('nav').scrollLeft=navX;window.scrollTo(0,overviewY)
}
