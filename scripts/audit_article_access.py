"""Sample public article URLs without bypassing access controls. Report signals, not proof of full access."""
import json, re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor

class Probe(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth=0
        self.words=0
        self.paragraph=False
    def handle_starttag(self, tag, attrs):
        if tag=='article': self.depth+=1
        if tag=='p': self.paragraph=True
    def handle_endtag(self, tag):
        if tag=='article': self.depth=max(0,self.depth-1)
        if tag=='p': self.paragraph=False
    def handle_data(self,data):
        if self.depth and self.paragraph: self.words+=len(data.split())

def audit(s):
    out={'source':s['name'],'url':s['url'],'rss_chars':len(s.get('description') or '')}
    try:
        with urlopen(Request(s['url'],headers={'User-Agent':'Morgenavisen article access audit/0.1'}),timeout=15) as r:
            out['http']=r.status
            raw=r.read(2_000_000).decode(r.headers.get_content_charset() or 'utf-8',errors='replace')
        p=Probe()
        p.feed(raw)
        out['article_paragraph_words']=p.words
        restricted=bool(re.search(r'"isAccessibleForFree"\s*:\s*(false|"false")',raw,re.I))
        out['paywall_metadata']=restricted
        out['status']='paywall_signal' if restricted else 'substantial_text_candidate' if p.words>=250 else 'uncertain_or_short'
    except HTTPError as e:
        out.update(http=e.code,status='access_denied' if e.code in (401,403,429) else 'http_error')
    except Exception as e:
        out.update(status='error',error=str(e))
    return out

if __name__=='__main__':
    data=json.loads(Path('data/news.json').read_text())
    groups={}
    for a in data['articles']:
        for s in a['sources']:
            groups.setdefault(s['name'],[]).append(s)
    sample=[s for group in groups.values() for s in group[:5]]
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(audit,sample))
    print(json.dumps({'snapshot':data['updated'],'sample_size':len(sample),'results':results},ensure_ascii=False,indent=2))
