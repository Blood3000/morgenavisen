"""Offline validation only; does not publish or verify factual claims."""
import json
from urllib.parse import urlparse
from pathlib import Path
import hashlib

def snapshot_id(snapshot):
    return hashlib.sha256(json.dumps(snapshot,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def validate(snapshot,batch):
    if batch['input_sha256'] != snapshot_id(snapshot):
        raise ValueError('stale snapshot')
    originals={s['url']:s for a in snapshot['articles'] for s in a['sources']}
    seen=set()
    results=[]
    for row in batch['results']:
        url=row['original_url']
        if url not in originals or url in seen:
            raise ValueError('unknown or repeated original')
        seen.add(url)
        status=row['status']
        if status not in ('supported','insufficient'):
            raise ValueError('invalid status')
        evidence=row['evidence']
        if status=='supported' and (not row['summary'].strip() or not evidence):
            raise ValueError('missing evidence or summary')
        if status=='insufficient' and row['summary']:
            raise ValueError('unsupported summary')
        for e in evidence:
            u=urlparse(e['url'])
            if u.scheme not in ('http','https') or not u.netloc or not e['name'].strip() or not e['finding'].strip():
                raise ValueError('invalid evidence')
        results.append({**row,'original_source':originals[url],'review_required':True})
    return results

if __name__=='__main__':
    import sys
    snapshot=json.loads(Path(sys.argv[1]).read_text())
    batch=json.loads(Path(sys.argv[2]).read_text())
    print(json.dumps(validate(snapshot,batch),ensure_ascii=False,indent=2))
