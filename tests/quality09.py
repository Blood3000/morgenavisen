import re
def clean(text):
    blocks=[]
    for p in text.splitlines():
        p=" ".join(p.split())
        if re.match(r'^(?:Follow BBC |Find more age of extinction coverage|Sign up for the Guardian.{0,30}newsletter$)',p,re.I):break
        if not p or re.match(r'^(?:Log ind for at følge|Get our breaking news email|This video can not be played|Watch:|To view this content|Allow and continue|Sign up for .*email|This article includes content provided by)',p,re.I):continue
        blocks.append(p)
    return '\n'.join(dict.fromkeys(blocks))
def evaluate(title,rss,text):
    if re.search(r'(?im)^\s*(?:opret et personligt gavelink|du skal selv have adgang|læs videre med abonnement|subscribe to continue|allerede abonnent)',text):
        return dict(status='access_notice')
    body=clean(text)
    tokens=lambda s:set(re.findall(r'\b\w{5,}\b',s.casefold()))
    overlap=tokens(title+' '+rss)&tokens(' '.join(body.split()[:180]))
    n=len(body.split())
    state='topic_check' if len(overlap)<2 else 'short_review' if n<250 else 'review'
    return dict(status=state,words=n,original=len(text.split()),rss_words=len(rss.split()),matches=len(overlap),new_terms=len(tokens(body)-tokens(rss+' '+title)))
