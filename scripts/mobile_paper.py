"""Generate an isolated static preview from the original front page."""
import json
import sys
from pathlib import Path
from paper import ROOT, POLICY, candidates, choose, write


def layout():
    html = (ROOT/'index.html').read_text()
    html = html.replace('<link rel="manifest" href="manifest.json">','')
    html = html.replace('</style>', '.article{overflow-wrap:anywhere}header small{font-size:14px}</style>')
    def replace_between(text, first, last, new):
        start = text.index(first)
        return text[:start] + new + text[text.index(last,start):]
    html = replace_between(html, 'function exportFeedback()', 'const $=id', '')
    html = html.replace('</style>', '''.context{margin:20px 0;padding:14px;background:#222b32;border-left:3px solid #e5d6b8;border-radius:8px}
.context summary{cursor:pointer;color:#e5d6b8;font-weight:600;padding:10px 0}
.context small,.context label:not([hidden]){display:block;font-size:15px;margin-top:12px}
.context textarea{display:block;width:100%;margin:8px 0;background:#151719;color:inherit;font:inherit;padding:10px;border:1px solid #aaa;border-radius:8px}
.context button{white-space:normal;background:#394654;min-height:44px}
.context p{font-size:17px}</style>''')
    html = html.replace("a,summary'))", "a,summary,textarea,label'))")
    html = replace_between(html, 'let saved=', 'let cats=', 'let saved=[],read=[];')
    html = replace_between(html, 'function ids()', 'function render()', """function ids(){
        return records.map((r,i)=>i).filter(i=>cat==='Gemt'?saved.includes(i):
          !records[i].old&&(cat==='Alle'||records[i].section===cat||
          (cat==='Godt nyt'&&records[i].positive)))
    }""")
    html = replace_between(html, "$('save').onclick=", "$('share').onclick=", "$('save').onclick=toggleBookmark;")
    html = html.replace('</style>', (ROOT/'reader/navigation.css').read_text()+'</style>')
    html = html.replace('<div id="hero"', '<div id="reading"><div id="hero"')
    html = html.replace('</section><script>', '</div><div id="dock"></div></section><dialog id="sources" aria-label="Kildeoplysninger"></dialog><script>')
    html = replace_between(html, 'function openStory(i)', 'function move(d)',
                           (ROOT/'reader/navigation.js').read_text())
    html = replace_between(html, 'function closeReader(){$', "$('back').onclick", '')
    html = html.replace('url:location.href','url:records[current].source.url')
    html = html.replace('const start=Date.now()', 'const start=Date.parse(d.updated)')
    html = html.replace('Vejret i ', 'Arkivprognose · 14.12.2026 · ')
    return replace_between(html, 'async function load()', 'async function forecast()',
                           (ROOT/'reader/mobile.js').read_text()+'\n')


def assemble(snapshot, profile, reviews, out):
    queue = candidates(snapshot, {}, profile)
    rows, _ = choose(queue, reviews, POLICY['reading_minutes'][1])
    for row in rows:
        item = next(x for x in queue if x['id']==row['id'])
        review = reviews[item['id']][item['version']]
        row.update(heading=review['heading'],body=review['body'])
        row['priority'] = item['score'] + (5 if row['section']=='Lokalt' else 0)
    rows.sort(key=lambda r:-r.pop('priority'))
    words = sum(len(' '.join([r['title'],r['summary'],r['heading'],*r['body']]).split()) for r in rows)
    print(len(rows),words)
    if not (3000 <= words <= 4000 and len({r['source']['name'] for r in rows})>=3
            and any(r['positive'] for r in rows) and any(r['section']=='Lokalt' for r in rows)):
        raise ValueError('Ufuldstændig prøve')
    day = snapshot['updated'][:10].split('-')
    label = f"Prøve · {'.'.join(reversed(day))} · {len(rows)} historier · ca. {round(words/200)} min."
    write(out/'edition.json',json.dumps(dict(label=label,articles=rows),ensure_ascii=False,indent=2))
    write(out/'data/weather.json',(ROOT/'data/weather.json').read_text())
    write(out/'index.html',layout())


if __name__ == '__main__':
    assemble(*(json.loads(Path(p).read_text()) for p in sys.argv[1:4]),Path(sys.argv[4]))
