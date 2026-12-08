"""Generate standalone reading pages from the public notes collection."""
from pathlib import Path
import json, html, re
root=Path(__file__).resolve().parent
notes=json.loads((root/'notes.js').read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
e=html.escape
out=root/'articles';out.mkdir(exist_ok=True)
assert all(re.fullmatch(r'[a-zA-Z0-9_-]+',n['id']) for n in notes)
assert len({n['id'] for n in notes})==len(notes)
expected={n['id']+'.html' for n in notes if n['cat']=='writing'}
for stale in out.glob('*.html'):
 if stale.name not in expected:stale.unlink()
for n in notes:
 if n['cat']!='writing':continue
 related=[x for x in notes if x['id']!=n['id'] and (x['id'] in n.get('links',[]) or n['id'] in x.get('links',[]))]
 links=''.join('<li><a href="'+(x['id']+'.html' if x['cat']=='writing' else '../index.html#note/'+x['id'])+'">'+e(x['title'])+'</a></li>' for x in related)
 source=('<a class="article-source" href="'+e(n['url'],quote=True)+'" target="_blank" rel="noopener noreferrer">Original on Medium ↗</a>') if n.get('url','').startswith('https://') else ''
 body=n.get('articleHtml') or '<p>'+e(n.get('body',''))+'</p>'
 page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(n['title'])} | Winston Liang</title><meta name="description" content="{e(n['summary'],quote=True)}"><link rel="canonical" href="https://winstonliang.com/articles/{n['id']}.html"><link rel="stylesheet" href="../style.css"></head><body id="top"><div class="reading-shell"><header class="reading-header"><a class="brand" href="../index.html">Winston Liang</a><nav aria-label="Categories"><a href="../index.html#research">Research</a><a href="../index.html#writing" aria-current="page">Writing</a><a href="../index.html#experiments">Experiments</a><a href="../index.html#professional">Professional</a></nav><a class="search-link" href="../index.html#search">Search</a></header><main class="article-page"><div class="kb-crumb"><a href="../index.html#writing">← Writing</a> / {e(n['topic'])}</div><article><h1>{e(n['title'])}</h1><p class="kb-description">{e(n['summary'])}</p><div class="kb-meta"><span>Winston Liang</span><span>{e(n['date'])}</span></div><div class="kb-note-body">{body}</div>{source}</article><section class="related"><h2 class="kb-section-label">Related ideas</h2><ul>{links}</ul></section><nav class="return-nav" aria-label="End of article"><a href="../index.html#writing">← Back to Writing</a><a href="../index.html">Home</a><a href="#top">Back to top ↑</a></nav></main><footer><span>© Winston Liang</span><a href="../index.html#graph">Knowledge map</a></footer></div></body></html>'''
 (out/(n['id']+'.html')).write_text(page,encoding='utf-8')
