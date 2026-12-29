"""Build the static site. Drafts are excluded unless --include-drafts is set."""
import argparse
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path
import re, shutil, xml.etree.ElementTree as ET
import yaml
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://banta.pro/'
parser = argparse.ArgumentParser()
parser.add_argument('--include-drafts', action='store_true')
parser.add_argument('--output', choices=['dist','preview'], default='dist')
args = parser.parse_args()
if args.include_drafts and args.output != 'preview':
    parser.error('Drafts may only be built to preview/')
out = ROOT / args.output
md = MarkdownIt('commonmark', {'html':False}).enable('table')
E = lambda x: escape(str(x), quote=True)
source = (ROOT/'site/index.html').read_text()
style = re.search(r'<style>(.*?)</style>', source, re.S).group(1)
favicon = re.search(r'<link href="data:image/svg\+xml,[^"]*" rel="icon"/>',source).group(0)
brand = re.search(r'<a aria-label="Banta.pro home".*?</a>',source,re.S).group(0)
posts=[]; seen=set()
for f in sorted((ROOT/'posts').glob('*.md')):
    raw=f.read_text(encoding='utf-8')
    match=re.fullmatch(r'---\s*\n(.*?)\n---\s*\n(.*)',raw,re.S)
    if not match: raise ValueError(f'{f.name}: expected YAML front matter')
    p=yaml.safe_load(match[1]); required={'title','date','slug','tags','summary','status'}
    if not isinstance(p,dict) or not required <= p.keys(): raise ValueError(f'{f.name}: missing fields')
    for key in ('title','summary','slug','status'):
        if not isinstance(p[key],str) or not p[key].strip(): raise ValueError(f'{f.name}: bad {key}')
    p['date']=date.fromisoformat(str(p['date']))
    if p['status'] not in ('draft','published'): raise ValueError(f'{f.name}: invalid status')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',p['slug']) or p['slug'] in seen: raise ValueError(f'{f.name}: invalid/duplicate slug')
    if not isinstance(p['tags'],list) or not all(isinstance(t,str) and t.strip() for t in p['tags']): raise ValueError(f'{f.name}: invalid tags')
    seen.add(p['slug']); p['body']=md.render(match[2]); p['draft']=p['status']=='draft'
    if p['draft'] and not args.include_drafts: continue
    posts.append(p)
posts.sort(key=lambda p:(p['date'],p['slug']),reverse=True)
if out.exists(): shutil.rmtree(out)
shutil.copytree(ROOT/'site',out)
(out/'blog').mkdir()

def card(p, prefix=''):
    tags=''.join(f'<span>{E(t)}</span>' for t in p['tags'])
    draft='<span class="draft">Draft preview</span>' if p['draft'] else ''
    return f'<article class="note-card" data-search="{E(p["title"]+" "+p["summary"]+" "+" ".join(p["tags"]))}"><div class="micro"><time datetime="{p["date"]}">{p["date"].strftime("%b %d, %Y")}</time>{draft}</div><h3><a href="{prefix}{p["slug"]}/index.html">{E(p["title"])}</a></h3><p>{E(p["summary"])}</p><div class="tags">{tags}</div><a class="read" href="{prefix}{p["slug"]}/index.html">Read note →</a></article>'
def grid(items,prefix=''):
    return '<div class="notes-grid">'+''.join(card(p,prefix) for p in items)+'</div>' if items else '<p class="notes-empty">More notes coming as I build and learn. In the meantime, check out the projects above.</p>'
home=source.replace('<!-- NOTES:START --><!-- NOTES:END -->','<!-- NOTES:START -->'+grid(posts[:3],'blog/')+'<!-- NOTES:END -->')
(out/'index.html').write_text(home,encoding='utf-8')
THEME='''<script>(()=>{const r=document.documentElement,b=document.getElementById('theme');function sync(){b.textContent=r.dataset.theme==='dark'?'☀':'◐';b.setAttribute('aria-label',r.dataset.theme==='dark'?'Switch to light theme':'Switch to dark theme')}sync();b.onclick=()=>{r.dataset.theme=r.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('banta-theme',r.dataset.theme)}catch(e){}sync()}})();</script>'''
INIT = re.search(r"<script>try\{let t=localStorage\.getItem\('banta-theme'\);.*?</script>", source, re.S).group(0)
def page(title, summary, canonical, rel, content, draft=False, head='', shell=True):
    navbrand=brand.replace('href="#top"',f'href="{rel}index.html"')
    body=f'<div class="blog-shell">{content}</div>' if shell else content
    robots='<meta name="robots" content="noindex,nofollow">' if draft else ''
    return f'''<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | Banta.pro</title><meta name="description" content="{E(summary)}">{robots}<link rel="canonical" href="{E(canonical)}">{favicon}<link rel="alternate" type="application/rss+xml" title="Notes &amp; ramblings" href="{rel}blog/feed.xml">{head}{INIT}<style>{style}</style></head><body><header class="header"><nav class="wrap nav" aria-label="Main navigation">{navbrand}<div class="nav-actions"><a class="nav-connect" href="{rel}index.html">Home</a><a class="nav-connect" href="{rel}blog/index.html">Notes</a><button class="theme" id="theme" aria-label="Toggle color theme">◐</button></div></nav></header><main class="wrap">{body}</main><footer class="footer"><div class="wrap"><span>© Chris Banta · Views are my own.</span><span>Built with curiosity, coffee, and a few million AI monkeys.</span></div></footer>{THEME}</body></html>'''
search='''<label for="note-search" class="micro">Find a note</label><br><input class="blog-filter" id="note-search" type="search" placeholder="Search topics or projects…"><p id="no-results" hidden>No matching notes.</p><script>document.addEventListener('DOMContentLoaded',()=>{const i=document.getElementById('note-search'),c=[...document.querySelectorAll('.note-card')],n=document.getElementById('no-results');i.addEventListener('input',()=>{c.forEach(x=>x.hidden=!x.dataset.search.toLowerCase().includes(i.value.trim().toLowerCase()));n.hidden=c.some(x=>!x.hidden)})})</script>''' if posts else ''
archive='<a class="blog-back" href="../index.html#notes">← Back to Banta.pro</a><div class="section-index" style="margin-top:25px">The blog</div><h1>Notes &amp; ramblings.</h1><p class="intro">Current projects, experiments, security thoughts and the occasional dad joke. Not everything needs to be a polished case study.</p>'+search+grid(posts)+'<div class="notes-bottom"><a class="btn" href="feed.xml">RSS feed ↗</a></div>'
(out/'blog/index.html').write_text(page('Notes & ramblings','A running log of current projects and thoughts.',BASE+'blog/','../',archive,args.include_drafts),encoding='utf-8')
for p in posts:
    folder=out/'blog'/p['slug']; folder.mkdir()
    banner='<div class="draft-banner">Draft preview · For Chris to review before publishing.</div>' if p['draft'] else ''
    tags=''.join(f'<span>{E(t)}</span>' for t in p['tags'])
    content=f'<a class="blog-back" href="../index.html">← All notes</a>{banner}<h1>{E(p["title"])}</h1><div class="article-meta">Chris Banta · <time datetime="{p["date"]}">{p["date"].strftime("%B %d, %Y")}</time></div><div class="tags">{tags}</div><article class="article-body">{p["body"]}</article><div class="notes-bottom"><a class="btn" href="../index.html">← More notes</a></div>'
    (folder/'index.html').write_text(page(p['title'],p['summary'],BASE+'blog/'+p['slug']+'/','../../',content,p['draft']),encoding='utf-8')
# Standalone project pages: pages/<slug>.html, written as HTML with the same front matter style as posts.
# {{include:file}} drops in another file from pages/, escaped for use inside an attribute.
for f in sorted((ROOT/'pages').glob('*.html')):
    slug=f.stem; match=re.fullmatch(r'---\s*\n(.*?)\n---\s*\n(.*)',f.read_text(encoding='utf-8'),re.S)
    if not match: raise ValueError(f'{f.name}: expected YAML front matter')
    p=yaml.safe_load(match[1])
    if slug=='blog' or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug): raise ValueError(f'{f.name}: invalid slug')
    if not isinstance(p,dict) or not all(isinstance(p.get(k),str) and p[k].strip() for k in ('title','summary')): raise ValueError(f'{f.name}: missing title or summary')
    content=re.sub(r'\{\{include:([a-z0-9.-]+)\}\}',lambda m:E((ROOT/'pages'/m[1]).read_text(encoding='utf-8').strip()),match[2])
    url=BASE+slug+'/'; folder=out/slug; folder.mkdir(exist_ok=True)
    head=''.join(f'<meta property="og:{k}" content="{E(v)}">' for k,v in [('title',p['title']),('description',p['summary']),('type','website'),('url',url)])
    if (folder/'share.png').exists(): head+=f'<meta property="og:image" content="{E(url)}share.png"><meta name="twitter:card" content="summary_large_image">'
    (folder/'index.html').write_text(page(p['title'],p['summary'],url,'../',content,head=head,shell=False),encoding='utf-8')
rss=ET.Element('rss',version='2.0'); ch=ET.SubElement(rss,'channel')
for k,v in [('title','Banta.pro — Notes & ramblings'),('link',BASE+'blog/'),('description','Current projects and thoughts from Chris Banta.')]: ET.SubElement(ch,k).text=v
for p in posts:
    if p['draft']: continue
    item=ET.SubElement(ch,'item'); url=BASE+'blog/'+p['slug']+'/'
    for k,v in [('title',p['title']),('link',url),('guid',url),('description',p['summary']),('pubDate',format_datetime(datetime.combine(p['date'],datetime.min.time(),tzinfo=timezone.utc)))]: ET.SubElement(item,k).text=v
ET.ElementTree(rss).write(out/'blog/feed.xml',encoding='utf-8',xml_declaration=True)
# Add analytics once to every production HTML page, not local previews.
if args.output == 'dist':
    beacon = "<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"7c99b3ed2e524697934e9dd4838ebf14\"}'></script><!-- End Cloudflare Web Analytics -->"
    for html_file in out.rglob('*.html'):
        html = html_file.read_text(encoding='utf-8')
        if 'static.cloudflareinsights.com/beacon.min.js' in html:
            continue
        if '</body>' not in html:
            raise ValueError(f'{html_file}: missing closing body tag')
        html_file.write_text(html.replace('</body>', beacon + '\n</body>', 1), encoding='utf-8')
(out/'.nojekyll').touch()
print(f'Built {len(posts)} notes to {out.name}/ ({sum(p["draft"] for p in posts)} drafts)')
