"""Offline screening. Provide directory with first 7 SHA + .json and control file with dois."""
import json,re,sys
from pathlib import Path
from urllib.parse import unquote
from datetime import datetime
folder=Path(sys.argv[1])
ids='03194c6 c5655be f78938b 6fa448c 61e03ba 28ff62d ab37bdb 0c7126e 5a0bb8e 8226a1a 583b87b 9c25dd5 642a966'.split()
terms=r'black.?light|david.?baker|nobel|random.?number|randomly.generated|tilfældige tal|paper.?mill|research.(fraud|integrity|misconduct)|fake.data|falsk.{0,14}data|data.{0,8}fraud|statnews.com|metascience|rng.data|fabricat|forfalsk|forskningssnyd|retract|fabriker|falsifi|billedmanip|data manipulation|500 (scientific|research|papers|studies|artikler)'
dois=set(json.load(open(sys.argv[2]))['dois'])
hits=set()
urls=set()
count=0
dates=[]
for h in ids:
 d=json.loads((folder/(h+'.json')).read_text())
 dates.append(datetime.fromisoformat(d['updated']))
 for row in d['articles']:
  txt=unquote(json.dumps(row,ensure_ascii=False)).casefold()
  hits.update(re.findall(terms.replace('500 (','500 (?:'),txt))
  hits.update(k for k in dois if k in txt)
  for s in row['sources']:
   count+=1
   urls.add(s['url'])
print(len(ids),len(urls),count,len(dois),hits,max(b-a for a,b in zip(dates,dates[1:])))
