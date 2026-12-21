import json, time, re, signal, concurrent.futures as cf
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
from pathlib import Path
from extract_article import extract
from collections import defaultdict
start=time.monotonic()
d=json.load(open('data/news.json'))
groups=defaultdict(list)
seen=set()
hosts={'www.dr.dk','www.bbc.com','www.bbc.co.uk','www.theguardian.com','ing.dk','www.version2.dk','www.nasa.gov','science.nasa.gov'}
for item in d['articles']:
 for s in item['sources']:
  try:
   u=urlsplit(s['url'])
   age=(datetime.now(timezone.utc)-parsedate_to_datetime(s['published'])).total_seconds()
  except Exception:continue
  if u.scheme!='https' or u.netloc not in hosts or not 0<=age<86400 or not s.get('description'):continue
  if (u.netloc,u.path) in seen:continue
  seen.add((u.netloc,u.path))
  groups[s['name']].append(s)
sample=[g[i] for i in range(12) for g in groups.values() if len(g)>i][:42]
rows=[dict(name=s['name'],title=s['title'],url=s['url'],published=s['published'],rss=s['description'][:240],status='timeout') for s in sample]
def save():
 Path('out.tmp').write_text(json.dumps(dict(updated=d['updated'],count=len(d['articles']),errors=len(d['errors']),seconds=round(time.monotonic()-start,2),rows=rows)))
 Path('out.tmp').replace('out.json')
save()
pool=cf.ThreadPoolExecutor(4)
fs={pool.submit(extract,s):i for i,s in enumerate(sample)}
try:
 for f in cf.as_completed(fs,timeout=45):
  row=rows[fs[f]]
  try:
   x=f.result()
   if x.get('final_url',row['url'])!=row['url']:row['status']='redirect'
   elif x.get('text'):
    body=re.sub(r'(?im)^(Get our breaking news email|Log ind for at følge|This video can not be played|Follow BBC |Watch:).*$', '',x['text']).strip()
    row.update(status='review',words=len(body.split()),lead=' '.join(body.split()[:32]))
   else:row['status']=x.get('reason','rss')
  except Exception:row['status']='error'
  save()
except TimeoutError:pass
save()
