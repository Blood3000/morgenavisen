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
from urllib.parse import quote
for n,url in list(test.items())[:3]:
    try:
        raw,_=get(url)
        root=fromstring(raw)
        el=next(e for e in root.iter() if e.tag.split('}')[-1] in ('item','entry'))
        info={x.tag:(''.join(x.itertext()))[:88] for x in el}
        row=out[n]=dict(sample=info,dates=[[x.text for x in e if 'date' in x.tag.lower() or 'published' in x.tag.lower() or 'updated' in x.tag.lower()] for e in root.iter() if e.tag.split('}')[-1] in ('item','entry')])
        if n=='Science':row['ascii']=page(quote(parse(raw)[1][0][1],safe=':/'))
    except Exception as e:out.setdefault(n,{})['exception']=err(e)
for u in ['https://blacklight.science/','https://blacklight.science/sitemap.xml','https://www.statnews.com/2026/12/14/science-sleuths-using-ai-flag-nobel-winner-david-baker-paper/','https://www.statnews.com/2026/12/17/ai-sleuths-academic-fraud-scientists-push-back-blacklight-metascience-observatory/']:
    try:
        raw,final=get(u)
        soup=BeautifulSoup(raw,'html.parser')
        out[u]=dict(title=soup.title.get_text() if soup.title else '',meta=[x.get('content','')[:270] for x in soup.select('meta[name=description],meta[property="article:published_time"],meta[property="og:description"]')],links=[(a.get_text(' ',strip=True)[:55],a.get('href','')[:180]) for a in soup.select('a[href]') if 'blacklight.science' in u or re.search('blacklight|baker|million papers|metascience',str(a),re.I)][:40],public=soup.get_text(' ',strip=True)[:1600] if 'blacklight.science' in u else '',dates=[x.get('datetime') for x in soup.select('time[datetime]')][:2])
    except Exception as e:out[u]=err(e)
json.dump(out,open('audit.json','w'))
