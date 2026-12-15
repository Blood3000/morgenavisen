const savedKey='paper.bookmarks.v2';
function bookmarks(){
 try{return JSON.parse(localStorage.getItem(savedKey)||'{}')||{}}catch{return {}}
}
function toggleBookmark(){
 const item=records[current], book=bookmarks();
 if(book[item.id])delete book[item.id];else book[item.id]=item;
 try{localStorage.setItem(savedKey,JSON.stringify(book))}
 catch{alert('Der er ikke plads til flere gemte historier.');return}
 saved=records.map((r,i)=>book[r.id]?i:-1).filter(i=>i>=0);
 $('save').textContent=book[item.id]?'★':'☆';
}
function background(i){
 const a=records[i];
 const box=document.createElement('section');
 for(const [tag,value] of [['small','Redaktionel baggrund'],['h2',a.heading],...a.body.map(t=>['p',t])]){
  const el=document.createElement(tag);el.textContent=value;box.append(el)
 }
 $('article').insertBefore(box,$('article').querySelector('.foot'))
}
async function load(){
 try{
  const response=await fetch('edition.json',{cache:'no-store'});
  if(!response.ok)throw Error();
  const edition=await response.json(), book=bookmarks();
  const live=edition.articles, keys=new Set(live.map(a=>a.id));
  records=live.concat(Object.values(book).filter(a=>!keys.has(a.id)));
  records.forEach((a,i)=>{a.sources=[a.source];a.old=i>=live.length});
  saved=records.map((a,i)=>book[a.id]?i:-1).filter(i=>i>=0);
  stories=records.map(a=>[esc(a.section),esc(a.title),esc(a.summary),'📰',
    'Kort nyhed fra '+esc(a.source.name)+' · RSS. Baggrunden er redaktionens forklaring.']);
  cats=['Alle',...new Set(live.map(a=>a.section)),'Godt nyt','Gemt'];
  document.querySelector('header small').textContent=edition.label;
  render()
 }catch{$('feed').textContent='Kunne ikke åbne prøveudgaven. Genindlæs siden.'}
}
