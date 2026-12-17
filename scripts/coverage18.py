import json,time,urllib.request,urllib.parse
def data(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Morgenavisen bibliographic metadata review/1.0'}),timeout=12) as r:return json.load(r)
ids=json.load(open('tests/coverage17-dois.json'))
out=dict(covered=0,matched=[],errors=[])
for i in range(0,len(ids),40):
    try:
        query=urllib.parse.urlencode(dict(filter='author.id:A5053192926,doi:'+'|'.join(ids[i:i+40]),select='doi,title',per_page=50))
        r=data('https://api.openalex.org/works?'+query)
        out['matched']+=r['results']
        out['covered']+=len(ids[i:i+40])
    except Exception as e:
        out['errors'].append(str(e))
        if len(out['errors'])>=2:break
    time.sleep(1)
for x in out['matched']:
    try:
        d=data('https://api.crossref.org/works/'+x['doi'].split('doi.org/')[-1])['message']
        x['byline']=[(a.get('given'),a.get('family'),a.get('ORCID'),[i['name'] for i in a.get('affiliation',[])][:2]) for a in d.get('author',[]) if a.get('family')=='Baker']
    except Exception as e:x['error']=str(e)
    time.sleep(1)
json.dump(out,open('audit.json','w'))
