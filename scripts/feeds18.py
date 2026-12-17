"""One-off feed audit. No article bodies or reader data in the artifact."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse,urljoin
from urllib.request import Request,urlopen
import json,re,time
from bs4 import BeautifulSoup
from defusedxml.ElementTree import fromstring
from collect import FEEDS

test = {
 'Retraction Watch':'https://retractionwatch.com/feed/',
 'Nature':'https://www.nature.com/nature.rss',
 'Science':'https://www.science.org/rss/news_current.xml',
 'STAT':'https://www.statnews.com/feed/',
 'Ars Technica':'https://feeds.arstechnica.com/arstechnica/index',
}
def get(url):
    with urlopen(Request(url,headers={'User-Agent':'Morgenavisen RSS compatibility check/1.0'}),timeout=14) as r:
        return r.read(5000000),r.geturl()
def parse(raw):
    root=fromstring(raw)
    native=len(root.findall('./channel/item'))
    for el in root.iter():
        el.tag=el.tag.split('}')[-1]
    def field(el,*keys):
        for k in keys:
            f=el.find(k)
            if f is not None:
                s=''.join(f.itertext()).strip() or f.get('href','')
                if s:return s
        return ''
    rows=[]
    for e in root.iter():
        if e.tag not in ('item','entry'):continue
        title=field(e,'title')
        link=field(e,'link')
        if not title or urlparse(link).scheme not in ['https','http']:continue
        date=field(e,'pubDate','date','published','updated')
        try: d=parsedate_to_datetime(date)
        except Exception:
            try:d=datetime.fromisoformat(date.replace('Z','+00:00'))
            except ValueError:d=None
        desc=BeautifulSoup(field(e,'description','summary'),'html.parser').get_text(' ',strip=True)
        rows.append([title[:260],link,d.astimezone(timezone.utc).isoformat() if d and d.tzinfo else None,desc[:360]])
    return native,rows

def page(url):
    raw,final=get(url)
    soup=BeautifulSoup(raw,'html.parser')
    return dict(url=final,title=soup.title.get_text(strip=True)[:175] if soup.title else '',free=list(set(re.findall(r'"isAccessibleForFree"\s*:\s*"?([a-z]+)',raw.decode('utf8','ignore'),re.I))),p=len(soup.select('article p')),links=[(a.get_text(' ',strip=True)[:105],urljoin(final,a.get('href',''))) for a in soup.select('a[href]') if re.search('blacklight|fabricat|nobel|paper mills|500 papers|research integrity',str(a),re.I)][:12])
def err(e):return str(e)[:160]
out={}
for name,url in list(test.items())+[(n,u) for n,u,_ in FEEDS]:
    row=out[name]=dict(feed=url)
    try:
        raw,row['final']=get(url)
        row['native'],row['items']=parse(raw)
    except Exception as e:row['error']=err(e)
    print(name,len(row.get('items',[])),flush=True)
for name in test:
    row=out[name]
    hosts={'Retraction Watch':'retractionwatch.com','Nature':'nature.com','Science':'science.org','STAT':'statnews.com','Ars Technica':'arstechnica.com'}
    for _,url,*_ in row.get('items',[])[:2]:
        if not ('.'+str(urlparse(url).hostname)).endswith('.'+hosts[name]):continue
        try:r=page(url)
        except Exception as e:r=err(e)
        row.setdefault('pages',[]).append(r)
        time.sleep(1)
for url in ['https://blacklight.science/','https://retractionwatch.com/?s=blacklight','https://www.science.org/content/page/rss-feeds','https://www.nature.com/subjects/scientific-community.rss']:
    try:
        if url.endswith('.rss'):out[url]=dict(zip(('native','items'),parse(get(url)[0])))
        else:out[url]=page(url)
    except Exception as e:out[url]=dict(error=err(e))
json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),data=out),open('audit.json','w'))
