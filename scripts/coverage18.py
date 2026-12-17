from urllib.request import Request,urlopen
import json,csv,io,re
def get(u):
    with urlopen(Request(u,headers={'User-Agent':'Morgenavisen metadata review/1.0'}),timeout=15) as f:return f.read(5000000)
url='https://blacklight.science/posts/papers-report-rng-data/data/seeded_in_paper.csv'
rows=list(csv.DictReader(io.StringIO(get(url).decode('utf-8-sig'))))
print(len(rows),list(rows[0]))
doi=[]
for row in rows:
    for k,v in row.items():
        if isinstance(v,str) and re.search(r'10\.\d{4,9}/',v):
            doi.append(re.search(r'10\.\d{4,9}/[^\s]+',v).group().strip().lower())
            break
out={'count':len(rows),'fields':list(rows[0]),'dois':sorted(set(doi)),'matches':[{k:str(v)[:110] for k,v in r.items() if re.search('baker|protein|10\\.',str(v),re.I)} for r in rows if re.search(r'\bBaker\b',str(r),re.I)][:6]}
try:
    authors=json.loads(get('https://api.openalex.org/authors?search=David%20Baker&per_page=5'))['results']
    out['authors']=[(a['id'],a['display_name'],a.get('works_count'),[i['display_name'] for i in a.get('last_known_institutions') or []]) for a in authors]
except Exception as e:out['error']=str(e)
json.dump(out,open('audit.json','w'))
