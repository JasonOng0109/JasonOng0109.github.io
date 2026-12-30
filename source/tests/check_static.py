"""Static checks on the built site: links, anchors, headings, alt text, ids, forbidden strings, page weight."""
import re, sys, os
from pathlib import Path
from html.parser import HTMLParser
OUT=Path(__file__).resolve().parents[1]/'out'; problems=[]
class P(HTMLParser):
    def __init__(s): super().__init__(); s.links=[]; s.ids=[]; s.h1=0; s.imgs=[]; s.title=''; s.meta={}; s._t=False; s.lang=None
    def handle_starttag(s,tag,a):
        a=dict(a)
        if tag=='html': s.lang=a.get('lang')
        if 'id' in a: s.ids.append(a['id'])
        if tag in('a','link') and a.get('href'): s.links.append(a['href'])
        if tag in('img','script','source') and (a.get('src') or a.get('srcset')):
            for u in ([a['src']] if a.get('src') else [])+[x.strip().split(' ')[0] for x in a.get('srcset','').split(',') if x.strip()]: s.links.append(u)
        if tag=='img': s.imgs.append(a)
        if tag=='h1': s.h1+=1
        if tag=='title': s._t=True
        if tag=='meta' and a.get('name'): s.meta[a['name']]=a.get('content','')
    def handle_data(s,d):
        if s._t: s.title+=d
    def handle_endtag(s,tag):
        if tag=='title': s._t=False
pages=sorted(OUT.rglob('*.html')); idmap={}
parsed={}
for f in pages:
    p=P(); p.feed(f.read_text()); parsed[f]=p; idmap[f]=set(p.ids)
for f,p in parsed.items():
    rel=f.relative_to(OUT)
    if p.h1!=1: problems.append(f'{rel}: {p.h1} h1')
    if p.lang!='en': problems.append(f'{rel}: lang')
    if not p.title.strip() or len(p.meta.get('description',''))<40: problems.append(f'{rel}: title/description')
    if len(p.ids)!=len(set(p.ids)): problems.append(f'{rel}: duplicate ids {[i for i in set(p.ids) if p.ids.count(i)>1]}')
    for im in p.imgs:
        if not im.get('alt'): problems.append(f'{rel}: img without alt {im.get("src")}')
        if not (im.get('width') and im.get('height')): problems.append(f'{rel}: img without size {im.get("src")}')
    for u in p.links:
        if u.startswith(('http://','https://','mailto:','data:')): continue
        path,_,frag=u.partition('#')
        if rel.name=='404.html' and path.startswith('/'): tgt=OUT/path.lstrip('/')
        else: tgt=(f.parent/path) if path else f
        if tgt.is_dir(): tgt=tgt/'index.html'
        if not tgt.exists(): problems.append(f'{rel}: broken link {u}'); continue
        if frag and tgt.suffix=='.html' and frag not in idmap.get(tgt.resolve(), idmap.get(tgt,set())): problems.append(f'{rel}: missing anchor {u}')
alltext='\n'.join(f.read_text() for f in OUT.rglob('*') if f.suffix in('.html','.js','.css','.xml','.txt'))
# Things that must never be on the public site. Add private strings (names, numbers) one per line to forbidden.local.txt, which is not committed.
bad_list=[r'\+65\s?\d{4}\s?\d{4}', r'[\w.]+@gmail', 'decoupled', 'lorem', 'TODO', 'localhost']
local=Path(__file__).with_name('forbidden.local.txt')
if local.exists(): bad_list+=[re.escape(x.strip()) for x in local.read_text().splitlines() if x.strip()]
for bad in bad_list:
    if re.search(bad,alltext,re.I): problems.append(f'forbidden string present: {bad}')
ext={}
for f in OUT.rglob('*'):
    if f.is_file(): ext[f.suffix]=ext.get(f.suffix,0)+f.stat().st_size
print('pages',len(pages),'| bytes by type',{k:v//1024 for k,v in sorted(ext.items())},'KB')
home=(OUT/'index.html').stat().st_size
print('home html',home//1024,'KB; css',(OUT/'css/site.css').stat().st_size//1024,'KB; js',sum((OUT/'js'/x).stat().st_size for x in os.listdir(OUT/'js'))//1024,'KB')
print('PROBLEMS:' if problems else 'no problems'); [print(' -',x) for x in problems]
