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
 dock(current);
 $('save').textContent=book[item.id]?'★':'☆';
}
const commentKey='paper.background.v1';
function comments(){
 const data=JSON.parse(localStorage.getItem(commentKey)||'{}');
 if(!data||typeof data!=='object'||Array.isArray(data))throw Error();
 return data
}
function exportFeedback(){
 let notes;
 try{notes=Object.values(comments())}
 catch{alert('Kunne ikke læse dine kommentarer. Kontrollér browserens lager.');return}
 const blob=new Blob([JSON.stringify({version:2,feedback:Object.values(feedback),backgroundComments:notes},null,2)],{type:'application/json'});
 const url=URL.createObjectURL(blob),a=document.createElement('a');
 a.href=url;a.download='morgenavisen-feedback.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}
function background(i){
 const a=records[i],box=document.createElement('details');
 box.className='context';
 function add(tag,text){
  const el=document.createElement(tag);el.textContent=text;box.append(el);return el
 }
 const summary=add('summary','Redaktionel baggrund');
 add('small','AI-forklaring · Ikke selvstændigt faktatjekket');
 add('h3',a.heading);
 for(const text of a.body)add('p',text);
 const mark=add('button','Markér som uklar og kommentér');
 const label=add('label','Hvad giver ikke mening? (valgfrit)');
 const field=document.createElement('textarea');
 field.rows=3;field.maxLength=2000;label.append(field);
 const remove=add('button','Fjern markering og kommentar');
 const status=add('small','');
 status.setAttribute('role','status');
 const key=JSON.stringify([a.id,a.heading,a.body]);
 function show(active){
  summary.textContent='Redaktionel baggrund'+(active?' · Markeret':'');
  mark.hidden=active;label.hidden=remove.hidden=!active;
  status.textContent=active?'Gemt på denne enhed. Brug Eksportér feedback på forsiden for at dele kommentaren.':''
 }
 function update(clear){
  try{
   const data=comments();
   if(clear)delete data[key];
   else data[key]={id:a.id,title:a.title,url:a.source.url,heading:a.heading,body:a.body,
    reason:'uklar',comment:field.value,updated:new Date().toISOString()};
   localStorage.setItem(commentKey,JSON.stringify(data));
   show(!clear);
   if(clear){field.value='';mark.focus()}
  }catch{status.textContent='Kunne ikke gemme ændringen i denne browser.'}
 }
 show(false);
 try{const note=comments()[key];if(note){field.value=note.comment;show(true)}}
 catch{status.textContent='Kommentarer er utilgængelige i denne browser.'}
 mark.onclick=()=>update(false);
 field.oninput=()=>update(false);
 remove.onclick=()=>{if(!field.value||confirm('Slet din kommentar og markering?'))update(true)};
 $('article').append(box)
}
async function load(){
 try{
  const response=await fetch('edition.json',{cache:'no-store'});
  if(!response.ok)throw Error();
  const edition=await response.json(), book=bookmarks();
  const live=edition.articles, keys=new Set(live.map(a=>a.id));
  records=live.concat(Object.values(book).filter(a=>!keys.has(a.id)));
  records.forEach((a,i)=>{a.sources=a.sources?.length?a.sources:[a.source];a.old=i>=live.length});
  saved=records.map((a,i)=>book[a.id]?i:-1).filter(i=>i>=0);
  stories=records.map(a=>[esc(a.section),esc(a.title),esc(a.summary),'📰',
    'Kort nyhed fra '+esc(a.source.name)+' · RSS. Baggrunden er redaktionens forklaring.']);
  cats=['Alle',...new Set(live.map(a=>a.section)),'Godt nyt','Gemt'];
  document.querySelector('header small').textContent=edition.label;
  render()
 }catch{$('feed').textContent='Kunne ikke åbne prøveudgaven. Genindlæs siden.'}
}
