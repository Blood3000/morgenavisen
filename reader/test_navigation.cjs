const {JSDOM}=require("jsdom"),fs=require('fs'),assert=require('assert');
const dom=new JSDOM(fs.readFileSync('index.html','utf8'),{runScripts:'dangerously',url:'https://example.org',beforeParse(w){
 w.fetch=async p=>({ok:true,json:async()=>JSON.parse(fs.readFileSync(p))});
 w.scrollTo=(_,y)=>w.scrollY=y;
}});
const w=dom.window,$=s=>w.document.querySelector(s),buttons=()=>[...w.document.querySelectorAll('#dock button')];
setTimeout(()=>{
 assert.equal(w.document.querySelectorAll('.story').length,16);
 w.scrollY=950;$('.story').click();
 assert.equal(buttons().length,5);assert(buttons()[0].disabled);
 assert(!$('.byline').textContent.includes('kl.'));
 buttons()[1].click();assert.equal(buttons()[1].ariaPressed,'true');
 buttons()[3].click();assert.equal(buttons()[1].ariaPressed,'false');
 buttons()[4].click();buttons()[0].click();assert.equal(buttons()[3].ariaPressed,'true');
 buttons()[2].click();assert.equal(w.scrollY,950);
 w.openStory(9);console.log($('.byline').textContent);assert($('.byline').textContent.includes('08.54'));
 $('.byline button').click();assert($('#sources').open);$('#sources button').click();assert(!$('#sources').open);
 assert(w.published({name:'Test',published:'2026-07-01T10:00:00Z'}).includes('12.00'));
 assert(!w.published({name:'Test',published:'2026-07-01'}).includes('kl.'));
 w.openStory(15);assert(buttons()[4].disabled);$('#save').click();assert.equal($('#save').textContent,'★');
 $('.context button').click();assert(!$('.context label').hidden);console.log('OK');
},100)
