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
            try:d=datetime.fromisoformat("".join(date.split()).replace('Z','+00:00'))
            except ValueError:d=None
        desc=BeautifulSoup(field(e,'description','summary','encoded'),'html.parser').get_text(' ',strip=True)
        rows.append([title[:260],link,d.astimezone(timezone.utc).isoformat() if d and d.tzinfo else date if re.fullmatch(r"\d{4}-\d{2}-\d{2}",date) else None,desc[:360]])
    return native,rows

from urllib.parse import urlencode
from datetime import timedelta
queries=["artificial intelligence regulation","electricity grid energy storage","space satellite research","research integrity science","kunstig intelligens Danmark"]
end=datetime.now(timezone.utc).replace(microsecond=0)
start=end-timedelta(days=1)
out=dict(start=start.isoformat(),end=end.isoformat(),results={})
def measure(key,url):
    t=time.monotonic()
    try:
        raw,_=get(url)
        _,items=parse(raw)
        fresh=[i for i in items if i[2] and len(i[2])>10 and start.isoformat()<i[2]<=end.isoformat()]
        r=dict(total=len(items),fresh=fresh,uncertain=sum(not i[2] or len(i[2])<=10 for i in items))
        if key.startswith("search"):
            r["fresh"]=[x[:3] for x in fresh[:3]]
    except Exception as e:r=dict(error=str(e)[:140])
    r.update(url=url,seconds=round(time.monotonic()-t,2))
    out['results'][key]=r
for n,url in [(n,u) for n,u,_ in FEEDS]+list(test.items()):measure(n,url)
for i,q in enumerate(queries):
    lang,geo=('da','DK') if i==4 else ('en','US')
    measure('search'+str(i),'https://news.google.com/rss/search?'+urlencode(dict(q=q+' when:1d',hl=lang,gl=geo,ceid=geo+':'+lang)))
    time.sleep(1)
for name,slug in [('tasks','10291617-tasks-in-chatgpt'),('search','9237897-chatgpt-search')]:
    try:
        soup=BeautifulSoup(get('https://help.openai.com/en/articles/'+slug)[0],'html.parser')
        out[name]=[el.get_text(' ',strip=True)[:240] for el in soup.select('p,li') if re.search('search|limit|schedule|tools',el.get_text(),re.I)][:12]
    except Exception as e:out[name]=str(e)
json.dump(out,open('audit.json','w'))
