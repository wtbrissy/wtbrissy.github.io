"""Append new author-owned Medium RSS items. Never overwrite existing notes."""
import argparse, json, re, html, os, tempfile
from datetime import timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen
from html.parser import HTMLParser
from defusedxml import ElementTree as ET
import bleach
ROOT=Path(__file__).resolve().parent
FEED='https://medium.com/feed/@winston.liang'
AUTHORS={'winston liang','wentao liang','winston.liang'}
MAX_BYTES=8*1024*1024
DC='{http://purl.org/dc/elements/1.1/}'
CONTENT='{http://purl.org/rss/1.0/modules/content/}'
TAGS=['p','h2','h3','h4','strong','b','em','i','ul','ol','li','blockquote','pre','code','a','figure','figcaption','img','br','hr','div','section','span','sup','sub','table','thead','tbody','tr','td','th']
class Plain(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[]
    def handle_data(self,data): self.parts.append(data)
def plain(s):
    p=Plain(); p.feed(s); return ' '.join(' '.join(p.parts).split())
def safe_html(s):
    s=re.sub(r'<(script|style|iframe|object|form)\b[^>]*>.*?</\1\s*>','',s,flags=re.I|re.S)
    return bleach.clean(s,tags=TAGS,attributes={'a':['href','title'],'img':['src','alt','title','width','height']},protocols=['http','https','mailto'],strip=True)
def canonical(s):
    try:
        u=urlsplit(s.strip()); host=(u.hostname or '').lower()
        if u.scheme!='https' or u.username or u.password or u.port not in (None,443):return ''
        if not (host=='medium.com' or host.endswith('.medium.com')):return ''
        return urlunsplit(('https',host,u.path.rstrip('/'),'',''))
    except ValueError:return ''
def postid(s):
    m=re.search(r'(?:-|/)([0-9a-f]{12})$',urlsplit(s).path.rstrip('/'),re.I)
    return m.group(1).lower() if m else ''
def topic(tags):
    t=' '.join(tags).lower()
    if any(x in t for x in ('climate','decarbon','sustainab','emission','carbon accounting','aasb')):return 'Climate & Data'
    if any(x in t for x in ('entrepreneur','startup','business')):return 'Entrepreneurship'
    if any(x in t for x in ('artificial intelligence','vibe coding','technology','programming','data science','python','machine learning')):return 'AI & Technology'
    if any(x in t for x in ('parenting','fatherhood','life lessons','personal development','mental health')):return 'Personal Reflections'
    return tags[0][:80] if tags else 'Other'
def read_feed(path):
    if path:
        with open(path,'rb') as f: data=f.read(MAX_BYTES+1)
    else:
        req=Request(FEED,headers={'User-Agent':'WinstonLiangWebsiteRSS/1.0','Accept':'application/rss+xml, application/xml, text/xml'})
        with urlopen(req,timeout=30) as r:
            if not canonical(r.geturl()):raise ValueError('Unexpected RSS redirect')
            data=r.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES:raise ValueError('RSS feed exceeds maximum size')
    channel=ET.fromstring(data).find('channel')
    if channel is None:raise ValueError('Expected an RSS channel')
    return channel.findall('item')
def sync(notes,items):
    urls={canonical(n.get('url','')) for n in notes if n.get('url')}
    ids={postid(u) for u in urls if u}; ids.discard('')
    used={n['id'] for n in notes}; added=[]
    for item in items:
        creator=(item.findtext(DC+'creator') or '').strip().casefold()
        if creator not in AUTHORS:print('Skipping unverified author:',creator);continue
        url=canonical(item.findtext('link') or '');pid=postid(url)
        if not url or not pid or url in urls or pid in ids:continue
        title=html.unescape((item.findtext('title') or '').strip())
        if not title:continue
        try:date=parsedate_to_datetime(item.findtext('pubDate') or '').astimezone(timezone.utc)
        except (ValueError,TypeError,OverflowError):continue
        tags=[x.text.strip() for x in item.findall('category') if x.text and x.text.strip()]
        raw=item.findtext(CONTENT+'encoded') or '';desc=item.findtext('description') or ''
        content=safe_html(raw or desc)
        if not plain(content):content=''
        notice=('Text supplied by Medium RSS; completeness has not been independently verified. See the original for the authoritative version.' if raw and content else 'RSS preview only. Read the original on Medium for the complete article.')
        summary=plain(safe_html(desc or raw))[:240].strip() or 'Originally published on Medium.'
        nid='medium-'+pid
        if nid in used:continue
        entry={'id':nid,'cat':'writing','title':title,'topic':topic(tags),'date':f'{date.day} {date:%B %Y}','shortDate':date.strftime('%d %b'),'sortDate':date.strftime('%Y-%m-%d'),'year':str(date.year),'status':'Medium RSS copy' if raw and content else 'Medium RSS preview','summary':summary,'body':notice,'url':url,'links':[],'articleHtml':'<p><em>'+html.escape(notice)+'</em></p>'+content,'mediumPostId':pid,'mediumTags':tags}
        notes.append(entry);added.append(entry);urls.add(url);ids.add(pid);used.add(nid)
        print('Added:',title)
    return added
def main():
    p=argparse.ArgumentParser();p.add_argument('--feed-file',type=Path);p.add_argument('--notes',type=Path,default=ROOT/'notes.js');a=p.parse_args()
    notes=json.loads(a.notes.read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
    added=sync(notes,read_feed(a.feed_file))
    if added:
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=a.notes.parent,delete=False) as f:
            f.write('window.WL_NOTES = '+json.dumps(notes,ensure_ascii=False,indent=2)+';\n');tmp=f.name
        os.replace(tmp,a.notes)
    print(f'{len(added)} new articles; all existing entries preserved.')
if __name__=='__main__':main()
