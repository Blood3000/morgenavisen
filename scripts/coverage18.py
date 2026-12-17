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

def page(url):
    raw,final=get(url)
    soup=BeautifulSoup(raw,'html.parser')
    return dict(url=final,title=soup.title.get_text(strip=True)[:175] if soup.title else '',free=list(set(re.findall(r'"isAccessibleForFree"\s*:\s*"?([a-z]+)',raw.decode('utf8','ignore'),re.I))),p=len(soup.select('article p')),links=[(a.get_text(' ',strip=True)[:105],urljoin(final,a.get('href',''))) for a in soup.select('a[href]') if re.search('blacklight|fabricat|nobel|paper mills|500 papers|research integrity',str(a),re.I)][:12])
def err(e):return str(e)[:160]
out={}
u="https://blacklight.science/posts/papers-report-rng-data/"
raw,_=get(u)
soup=BeautifulSoup(raw,'html.parser')
out['original']={'date':[x.get('datetime') for x in soup.select('time')], 'links':[(a.get_text(" ",strip=True)[:55],a.get('href','')[:175]) for a in soup.select('a[href]') if re.search('baker|github|dataset|zenodo|doi.org|correction|statnews',str(a),re.I)][:25],'notes':[x.get_text(' ',strip=True)[:500] for x in soup.select('p,li,h1,h2,time') if re.search(r'Baker|[0-9]{3}|false positive|jitter|fraud|LLM|correction|update|Nobel|intent',x.get_text())][:28]}
out['original']['table']=[x.get_text(' ',strip=True)[:240] for x in soup.select('tr,summary,h3,h4') if 'Baker' in x.get_text()][:6]
out['original']['assets']=[x['src'] for x in soup.select('script[src]')][:12]
out['original']['links']=[(a.get_text(" ",strip=True)[:50],a.get('href','')[:175]) for a in soup.select('a[href]')][:20]
out['original']['titles']=[x.get_text(' ',strip=True)[:110] for x in soup.select('h2,h3,summary')][:12]
out['original']['Baker']=len(re.findall('Baker',soup.get_text()))
for x in ['https://www.nobelprize.org/prizes/chemistry/2024/baker/facts/','https://blacklight.science/robots.txt']:
    try:out[x]=page(x)['title'] if 'nobelprize' in x else get(x)[0][:300].decode()
    except Exception as e:out[x]=err(e)
json.dump(out,open('audit.json','w'))
