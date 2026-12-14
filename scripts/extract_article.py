"""Extract visible article paragraphs; never bypass access controls."""
import re
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.error import HTTPError

class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.article=0
        self.paragraph=False
        self.parts=[]
        self.current=[]
    def handle_starttag(self,tag,attrs):
        if tag=='article': self.article+=1
        if tag=='p' and self.article:
            self.paragraph=True
            self.current=[]
    def handle_endtag(self,tag):
        if tag=='p' and self.paragraph:
            self.parts.append(' '.join(' '.join(self.current).split()))
            self.paragraph=False
        if tag=='article': self.article=max(0,self.article-1)
    def handle_data(self,data):
        if self.paragraph: self.current.append(data)

def extract_html(raw):
    if re.search(r'"isAccessibleForFree"\s*:\s*(false|"false")',raw,re.I):
        return {'status':'search_needed','reason':'paywall_signal'}
    p=ArticleParser()
    p.feed(raw)
    body='\n\n'.join(dict.fromkeys(x for x in p.parts if x))
    words=len(body.split())
    if words<250:
        return {'status':'search_needed','reason':'insufficient_text','words':words}
    return {'status':'review_required','text':body,'words':words}

def extract(source):
    result={'source':source['name'],'url':source['url'],'title':source['title']}
    # DR's rolling news pages can contain unrelated articles.
    # Until a reliable item-level selector is verified, use search fallback.
    if source['name'] == 'DR' and '/nyheder/seneste/' in source['url']:
        result.update(status='search_needed',reason='dr_live_feed_unverified')
        return result
    try:
        with urlopen(Request(source['url'],headers={'User-Agent':'Morgenavisen article prototype/0.1'}),timeout=15) as r:
            result['final_url']=r.geturl()
            raw=r.read(2_000_000).decode(r.headers.get_content_charset() or 'utf-8',errors='replace')
        result.update(extract_html(raw))
    except HTTPError as e:
        result.update(status='search_needed',reason='http_'+str(e.code))
    except Exception as e:
        result.update(status='search_needed',reason=type(e).__name__)
    return result
