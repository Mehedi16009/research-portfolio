"""Build a project-path-independent static site. Run from repository root."""
from pathlib import Path
import json, shutil, os, base64, subprocess
from html import escape as e
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
from io import BytesIO
OUT=Path('dist')
OUT.mkdir(exist_ok=True)
CACHE=Path('.cache')
CACHE.mkdir(exist_ok=True)
read=lambda f:json.loads(Path(f+'.json').read_text())
D=read('profile')
P=read('projects')
B=read('publications')
F=D['profile']
R=D['repositories']
BASE=os.getenv('SITE_URL','https://mehedi16009.github.io/research-portfolio/').rstrip('/')+'/'
def fetch(url):
 return subprocess.check_output(['curl','-fLsS','--retry','2','--max-time','45',url])
def photo(item):
 k,url=item
 path=OUT/(k+'.webp')
 src=Path('images')/(k+'.webp')
 if src.exists():shutil.copy(src,path);return
 cached=CACHE/url.split('/')[-1]
 if not cached.exists():cached.write_bytes(fetch(url))
 im=ImageOps.exif_transpose(Image.open(cached))
 if im.mode=='RGBA':
  bg=Image.new('RGB',im.size,'white');bg.paste(im,mask=im.getchannel('A'));im=bg
 im.thumbnail((760,760) if k=='portrait' else (1600,1450))
 im.convert('RGB').save(path,quality=89,method=5)
with ThreadPoolExecutor(6) as pool:list(pool.map(photo,D['images'].items()))
if Path('cv.pdf').exists():shutil.copy('cv.pdf',OUT/'cv.pdf')
else:(OUT/'cv.pdf').write_bytes(base64.b64decode(Path('cv.b64').read_text()))
assert (OUT/'cv.pdf').read_bytes().startswith(b'%PDF')
shutil.copy('style.css',OUT/'style.css')
icon='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><path fill="#8c1515" d="M0 0H48V48H0Z"/><path d="M9 36h7m16 0h7M9 12h6l9 18 9-18h6M13 13v22m22-22v22" fill="none" stroke="#fff9ec" stroke-width="2"/><path d="M18 12h12" stroke="#d8b78a" stroke-width="2"/></svg>'
(OUT/'icon.svg').write_text(icon)
nav={'':'Home','about':'About','research':'Research','publications':'Publications','projects':'Projects','experience':'Experience','resources':'Resources','skills':'Expertise','updates':'Updates','contact':'Contact'}
names=list(nav)
pages=[]
script=r"""
const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s))
const theme=$('#theme'),menu=$('#menu'),nav=$('nav'),more=$('#more')
theme.onclick=()=>{const v=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=v;try{localStorage.setItem('mh-theme',v)}catch{}}
function toggle(open){menu.setAttribute('aria-expanded',open);nav.classList.toggle('open',open)}
menu.onclick=()=>toggle(menu.getAttribute('aria-expanded')!=='true')
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'){if(more.open){more.open=false;more.querySelector('summary').focus()}else if(nav.classList.contains('open')){toggle(false);menu.focus()}}})
document.addEventListener('click',ev=>{if(!more.contains(ev.target))more.open=false;if(!ev.target.closest('header')||ev.target.closest('nav a'))toggle(false)})
document.addEventListener('focusin',ev=>{if(!more.contains(ev.target))more.open=false;if(!ev.target.closest('header'))toggle(false)})
all('[data-filter]').forEach(box=>{
 const fields=Array.from(box.querySelectorAll('input,select')),items=Array.from(box.querySelectorAll('[data-row]'))
 function update(){let n=0;items.forEach(el=>{let ok=fields.every(f=>!f.value||(f.tagName==='INPUT'?el.textContent.toLowerCase().includes(f.value.toLowerCase().trim()):el.dataset[f.name]===f.value));el.hidden=!ok;if(ok)n++})
 box.querySelector('output').textContent=n?n+' of '+items.length+' '+box.dataset.filter:'No matches. Try a different search.'
 box.querySelectorAll('.group').forEach(g=>g.hidden=!g.querySelector('[data-row]:not([hidden])'))}
 fields.forEach(f=>f.addEventListener('input',update));box.querySelector('button').onclick=()=>{fields.forEach(f=>f.value='');update()};update()
})
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches
if(!reduce && 'IntersectionObserver' in window){const watch=new IntersectionObserver(entries=>entries.forEach(({target,isIntersecting})=>{if(isIntersecting){target.classList.add('appear');watch.unobserve(target)}}));all('.reveal').forEach(el=>watch.observe(el))}
"""
(OUT/'site.js').write_text(script)
def url(path):
 if path.startswith(('https:','mailto:','#')):return path
 return root+path+('/' if path and '.' not in path.split('#')[0] and '#' not in path else '')
def link(path,label,cls=''):
 return f'<a class="{cls}" href="{e(url(path))}"'+(' download="Md-Mehedi-Hasan-CV.pdf"' if path=='cv.pdf' else '')+'>'+e(label)+'</a>'
def links(rows):return '<div class="links">'+''.join(link(a,b) for a,b in rows)+'</div>'
def ribbon():
 return '<svg aria-hidden="true" class="ribbon" viewBox="0 0 840 600" fill="none" stroke="currentColor" stroke-width=".82">'+''.join(f'<path d="M {i*4} 610 C {120+i*5} {170+i*7} {395+i*3} {653-i*5} 535 {222+i*5} S 855 {68+i*6} 886 {110+i*3}"/>' for i in range(38))+'</svg>'
def start(path):
 global root,here
 here=path;root='../'*(path.count('/')+1) if path else './'
def write(title,summary,body,photo='portrait'):
 path=here
 pages.append(path)
 dest=OUT/path;dest.mkdir(parents=True,exist_ok=True)
 canonical=BASE+path+('/' if path else '')
 label=title+' · '+F['name'] if path else F['name']+' · Trustworthy AI and Medical Imaging'
 def n(key):
  on=' aria-current="page"' if path.split('/')[0]==key else ''
  return f'<a href="{url(key)}"{on}>{nav[key]}</a>'
 person={'@type':'Person','name':F['name'],'affiliation':{'@type':'CollegeOrUniversity','name':'Northern Arizona University'},'url':BASE,'image':BASE+'portrait.webp','sameAs':list(F['profiles'].values()),'jobTitle':F['role']}
 schema={'@context':'https://schema.org','@type':'ProfilePage' if path in ['','about'] else 'CollectionPage' if path in ['publications','projects'] else 'WebPage','name':label,'url':canonical,'description':summary,'author':person}
 if path in ['','about']:schema['mainEntity']=person
 if path=='publications':schema['mainEntity']=[{'@type':'ScholarlyArticle','headline':b['title'],'author':[{'@type':'Person','name':s} for s in b['authors']],'url':'https://doi.org/'+b['doi']} for b in B if b['doi']]
 html=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(label)}</title><meta name="description" content="{e(summary)}"><link rel="canonical" href="{canonical}">
<meta property="og:title" content="{e(label)}"><meta property="og:description" content="{e(summary)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE}{photo}.webp"><meta property="og:type" content="website">
<link rel="icon" href="{root}icon.svg"><script>try{{document.documentElement.dataset.theme=localStorage.getItem('mh-theme')||'light'}}catch{{}}</script>
<link rel="stylesheet" href="{root}style.css"><script defer src="{root}site.js"></script><script type="application/ld+json">{json.dumps(schema).replace('<','&lt;')}</script></head>
<body><a class="skip" href="#main">Skip to content</a><header><div class="wrap bar"><a class="brand" href="{root}">{icon}Mehedi Hasan</a>
<nav id="nav" aria-label="Main">{''.join(n(k) for k in names[:6])}<div class="mobileLinks">{"".join(n(k) for k in names[6:9])}</div><details id="more"><summary>More</summary><div>{''.join(n(k) for k in names[6:9])}</div></details>{n('contact')}</nav>
<div class="tools"><button id="theme" aria-label="Switch light and dark themes" title="Switch theme"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7"><path class="moon" d="M20.8 14A9 9 0 0 1 10 3.2 9 9 0 1 0 20.8 14Z"/><g class="sun"><circle cx="12" cy="12" r="4"/><path d="M12 1v4m0 14v4M1 12h4m14 0h4M4 4l3 3m10 10 3 3M4 20l3-3M17 7l3-3"/></g></svg></button>{link('cv.pdf','CV ↓','cv')}<button id="menu" aria-controls="nav" aria-expanded="false" aria-label="Toggle navigation">☰</button></div></div></header>
<main id="main">{body}</main>
<footer><div class="wrap"><div class="foot"><div><span class="tag">Collaboration</span><h2>Get in touch</h2><p>Open to Summer 2027 PhD internships, visiting research opportunities and collaborations.</p>{link('mailto:'+F['email'],F['email'],'email')}</div><div><b>Research</b>{''.join(n(k) for k in ('research','publications','projects','resources','updates'))}</div><div><b>Profile</b>{''.join(n(k) for k in ('about','experience','skills','contact'))}{link('cv.pdf','Download CV ↓')}</div><div><b>Elsewhere</b>{''.join(link(v,k) for k,v in F['profiles'].items())}</div></div><div class="end">© {e(F['name'])} <a href="#main">Back to top ↑</a></div></div></footer></body></html>"""
 (dest/'index.html').write_text(html)
def intro(tag,title,desc):
 return f'<section class="head"><div class="wrap"><div class="tag">{e(tag)}</div><h1>{e(title)}</h1><p class="lead">{e(desc)}</p></div></section>'
def sec(title,body,to='',label='See all'):
 return '<section class="band reveal"><div class="wrap"><div class="heading"><h2>'+e(title)+'</h2>'+(link(to,label+' →') if to else '')+'</div>'+body+'</div></section>'
def photofig(k,caption):
 return f'<figure><a href="{root}{k}.webp"><img loading="lazy" src="{root}{k}.webp" alt="{e(caption)}"></a><figcaption>{e(caption)} · Open full image →</figcaption></figure>'
def fig(k):
 titles={'audit':'Held-out mammography audit, signed and absolute score changes','sign':'Gesture detection pipeline','tumor':'Brain tumor detection workflow','redag':'Concurrent ROS 2 computation graphs','clinical':'CLIN-LLM architecture','vit':'Proposed mammography analysis pipeline','sentra':'Sentra-Guard detection pipeline','faarm':'Firmware integrity checks','f1':'Mixed-criticality scheduling model'}
 return photofig(k,titles[k]) if k in titles else ''
def pj(k):return 'projects/'+k
def pubrow(b,short=False):
 k=b['id'];p=P[k];doi=b['doi'];year=str(b['year']);kind=b['status'];venue=b['venue']
 author=', '.join('<b>'+e(x)+'</b>' if x in ('Md. Mehedi Hasan','Md Mehedi Hasan','Mehedi Hasan') else e(x) for x in b['authors'])
 targets=[(pj(k),'Project →')]
 if doi:targets.append(('https://doi.org/'+doi,'DOI' if short else doi))
 if b['pdf']:targets.append((b['pdf'],'PDF'))
 if p['repo']!=None:targets.append((R[p['repo']][1],'Code'))
 if any(r[0]==k for r in D['resources']):targets.append(('resources/#'+k,'Data'))
 desc='' if short else '<p>'+e(p['method'])+'</p>'
 return f'''<article class="pub" data-row data-year="{year}" data-area="{e(p['area'])}" data-status="{kind}"><div class="meta">{year} <br>{kind}</div><div><span class="tag">{e(venue)}</span><h3>{link(pj(k),b['title'])}</h3><div class="authors">{author}</div>{desc}{links(targets)}</div></article>'''
def flow(k):
 p=P[k]
 return '<div class="flow" aria-label="Research stages">'+''.join(f'<details><summary><small>0{i+1}</small>{e(t)}</summary><p>{e(p[name])}</p></details>' for i,(t,name) in enumerate(zip(p['steps'],['method','test','limit'])))+'</div>'
def tiles(keys):
 return '<div class="tiles">'+''.join(f'''<article><a href="{url(pj(k))}"><img src="{root}{k}.webp" loading="lazy" alt=""><span class="tag">{e(P[k]['area'])}</span><h3>{e(P[k]['title'])} →</h3></a><p>{e(P[k]['question'])}</p></article>''' for k in keys)+'</div>'
def timeline(rows):
 return ''.join(f'<article class="pub time"><div class="meta">{e(t)}</div><div><h3>{e(title)}</h3><b>{e(org)}</b><p>{e(desc)}</p>'+(link(pic[0]+'.webp','View certificate →') if pic else '')+'</div></article>' for t,title,org,desc,*pic in rows)
def notes(rows):
 return ''.join(f'<article class="pub"><div class="meta">{e(t)}</div><div><span class="tag">{e(tag)}</span><h3>{link(pj(k) if k in P else k,title+" →")}</h3><p>{e(desc)}</p></div></article>' for t,tag,title,desc,k in rows)
def filters(label,options={}):
 return f'<div data-filter="{label}"><div class="filters"><label>Search<input type="search" placeholder="Search {label}"></label>'+''.join('<label>'+name.title()+'<select name="'+name+'"><option value="">All</option>'+''.join('<option>'+e(str(x))+'</option>' for x in dict.fromkeys(values))+'</select></label>' for name,values in options.items())+'<button>Reset</button></div><output aria-live="polite"></output>'
start('')
body=f"""<section class="hero">{ribbon()}<div class="wrap heroGrid"><div><div class="tag">Artificial intelligence &amp; medicine</div><h1>{F['name']}</h1><div class="role">{F['role']}</div><div class="univ">{F['institution']}</div><p class="lead">{F['intro']}</p><div class="actions">{link('research','Explore research →','primary')}{link('publications','View publications','secondary')}</div>{links([('projects','Explore projects →'),('cv.pdf','Download CV ↓')])}</div>
<figure class="portrait"><div><img fetchpriority="high" width="600" height="600" src="{root}portrait.webp" alt="Portrait of Md Mehedi Hasan"></div><figcaption>{F['lab']}</figcaption></figure></div></section>"""
body+=sec('Current research','''<div class="split"><div><span class="tag">Medical imaging · Field note</span><h3 class="big">Same mammogram,<br>different marker.</h3><p>What happens to a cancer prediction when only the lettering in the corner changes? I compared each redraw with an equally large edit away from the tissue.</p>'''+link(pj('audit'),'Read the paired audit →')+'''</div><div class="plot"><div class="tag">Change in malignancy score</div><svg viewBox="0 0 460 155" role="img" aria-label="Mean +0.73 percentage points. Bootstrap interval from minus 0.32 to plus 1.90 crosses zero."><path stroke="currentColor" opacity=".4" d="M36 110H428M148 25V115" stroke-dasharray="4 4"/><path stroke="currentColor" stroke-width="3" d="M112 76H361M112 69v14M361 69v14"/><circle cx="230" cy="76" r="8" fill="currentColor"/><g text-anchor="middle" fill="currentColor" font-size="15"><text x="230" y="49" font-size="23">+0.73 pp</text><text x="112" y="100">−0.32</text><text x="361" y="100">+1.90</text><text x="148" y="135">0</text></g></svg><p>78 participants · 95% bootstrap interval includes zero</p></div></div>''','research','All research')
body+=sec('Research interests','<div class="focus"><h3>Biology-informed multimodal AI for explainable healthcare</h3><p>Can we distinguish a patient’s biological change from a change in scanner? My doctoral work connects imaging physics, biological knowledge and uncertainty estimates to study when that distinction is possible.</p></div>'+links([(pj('biotrace'),'Longitudinal MRI →'),(pj('mri'),'Incomplete MRI →'),('research','All six themes →')]))
body+=sec('Featured publications',''.join(pubrow(b,True) for b in B if b['status']=='Journal article'),'publications','Publication archive')
body+=sec('Selected projects',tiles(['sentra','sign','redag']),'projects','Explore projects')
body+=sec('Academic experience',timeline(D['experience'][:2]),'experience','Full timeline')
body+=sec('Recent updates',notes(D['updates'][:3]),'updates','All updates')
write('',F['intro'],body)
def page(k,title,desc,fn):
 start(k);write(title,desc,intro('Md Mehedi Hasan / '+nav[k],title,desc)+fn())
page('about','About me',F['bio'],lambda:sec('Academic journey',timeline(D['education']))+sec('Research and teaching','<div class="split"><div>'+photofig('portrait',F['name'])+'</div><div><h3 class="big">What would change my conclusion?</h3><p>I ask this question when I compare two algorithms and when I teach students to compare a simulated circuit with one they have wired. A useful experiment makes the alternative explanations visible.</p><p>In a mammography study, that meant pairing a marker redraw with an equally large edit elsewhere. In brain imaging, it means considering what evidence a missing sequence would have supplied.</p>'+links([('research','Research interests →'),('skills','Technical expertise →')])+'</div></div>')+sec('Appointments',timeline([D['experience'][i] for i in [0,1,3]]),'experience'))
def research():
 body=''
 for i,(title,desc,*ids) in enumerate(D['research']):
  k=ids[0]
  visual=fig(k) if k in D['images'] else flow(k)
  cited=[b for b in B if b['id'] in ids and b['doi']]
  body+=f'<section class="band reveal"><div class="wrap split"><div><span class="tag">Research theme / 0{i+1}</span><h2>{e(title)}</h2><p>{e(desc)}</p>'+links([(pj(x),P[x]['title']) for x in ids])+('<p class="meta">Related papers</p>'+links([('https://doi.org/'+b['doi'],P[b['id']]['title']+' →') for b in cited]) if cited else '')+'</div><div>'+visual+'</div></div></section>'
 return body
page('research','Research themes','I study which evidence a model uses, how to test its limits and when the right decision is to defer to a person.',research)
page('publications','Publications and manuscripts','Journal articles, public preprints and manuscripts in progress. Preprints are listed by the year of first posting.',lambda:sec('Research archive',filters('records',{'year':[b['year'] for b in B],'area':[P[b['id']]['area'] for b in B],'status':[b['status'] for b in B]})+''.join(pubrow(b) for b in B)+'</div>')+sec('Book chapter','<h3>Strategies for Deep Learning-Based Multimodal Image Segmentation</h3><p>Md Mehedi Hasan, first author · Manuscript under review</p><p>Methods for learning from multiple imaging sequences in segmentation tasks.</p>'))
def projects():
 rows=filters('projects',{'area':[p['area'] for p in P.values()]})
 for k,p in P.items():
  rows+=f'''<article data-row class="pub" data-area="{e(p['area'])}"><div class="meta">{e(p['area'])}</div><div><span class="tag">{e(p['stage'])}</span><h3>{link(pj(k),p['title']+' →')}</h3><p>{e(p['question'])}</p></div></article>'''
 body=sec('Project index',rows+'</div>')
 body+=sec('Earlier prototypes','<p>Friday, a Python speech and language assistant, accompanied a series of experiments with Arduino biometric attendance, the Forky food delivery interface and the Mapty geolocation activity tracker.</p>'+links([(R[14][1],'Friday'),('https://www.facebook.com/100007577161371/videos/2526623644266850/','Friday demo'),(R[12][1],'Forky'),(R[28][1],'Mapty')]))
 rows=filters('repositories')
 for cat in dict.fromkeys(r[2] for r in R):
  rows+='<div class="group"><h3>'+cat+'</h3>'+''.join('<div class="repo" data-row>'+link(l,n+' →')+'<small>'+lang+' · '+date+'</small></div>' for n,l,c,lang,date in R if c==cat)+'</div>'
 return body+sec('GitHub archive','<p>Research code, companion implementations, coursework and personal sites. Dates reflect the last push at the December 2026 inventory.</p>'+rows+'</div>')
page('projects','Projects and code','Explore the question, method and limitations behind each project. The repository index includes companion implementations and earlier software.',projects)
for i,(k,p) in enumerate(P.items()):
 start(pj(k))
 nextid=list(P)[(i+1)%len(P)]
 body=intro(p['area']+' / '+p['stage'],p['title'] if k!='audit' else 'Same Mammogram, Different Marker: A Paired Reliability Test for Breast Cancer AI',p['question'])
 refs=[(v,n) for n,v in p['links'].items()]
 if p['repo']!=None:refs.insert(0,(R[p['repo']][1],'GitHub repository →'))
 if any(x[0]==k for x in D['resources']):refs.append(('resources/#'+k,'Dataset details →'))
 b=next((x for x in B if x['id']==k),None)
 if b:
  if b['doi']:refs.append(('https://doi.org/'+b['doi'],'Read paper →'))
  if b['pdf']:refs.append((b['pdf'],'PDF'))
 if k in D['images']:body+=sec('Study design','<div class="split"><div><h3>Approach</h3><p>'+e(p['method'])+'</p>'+links(refs)+'</div>'+fig(k)+'</div>')
 else:body+=sec('Approach','<p class="lead">'+e(p['method'])+'</p>'+links(refs))
 body+=sec('Method and evidence','<p>Open a stage for details on the approach, evaluation or limits.</p>'+flow(k)+f'''<div class="article"><h3>Data and evaluation</h3><p>{e(p['test'])}</p><h3>Findings and contribution</h3><p>{e(p['result'])}</p><h3>Limits</h3><p>{e(p['limit'])}</p></div>''')
 if b:body+=sec('Research record','<h3>'+e(b['title'])+'</h3><p>'+e(', '.join(b['authors']))+'</p><p>'+e(b['venue'])+' · '+str(b['year'])+'</p>'+links([('publications','Publication archive →')]))
 body+=sec('Continue exploring',links([('projects','← All projects'),(pj(nextid),P[nextid]['title']+' →')]))
 write(p['title'],p['question'],body,k if k in D['images'] else 'portrait')
page('resources','Datasets and resources','Image annotations, public benchmarks and reproducibility materials. Each source sets its own access and reuse conditions.',lambda:sec('Collections',''.join(f'<article class="pub" id="{k}"><div class="meta">{e(P[k]["area"])}</div><div><h3>{e(title)}</h3><p>{e(desc)}</p>'+links([(v,n+' →') for n,v in targets.items()]+[(pj(k),'View project →')])+'</div></article>' for k,title,desc,targets in D['resources'])))
page('experience','Experience and service','Research appointments, teaching, professional development and student-led workshops in the United States and Bangladesh.',lambda:sec('Academic timeline',timeline(D['experience'])))
page('skills','Technical expertise','My research workflow spans experiment design, implementation, statistical analysis and communication.',lambda:sec('Methods and tools',''.join('<article class="pub"><h3>'+e(k)+'</h3><p>'+e(v)+'</p></article>' for k,v in D['skills'].items()),'projects','See applications'))
page('updates','Research updates','Notes on experiments, new papers, milestones and academic activities.',lambda:sec('Notebook',notes(D['updates'])))
page('contact','Contact','I welcome conversations about medical imaging, multimodal learning, language model safety and reliable computing.',lambda:sec('Reach me','<div class="split"><div><h3>Flagstaff, Arizona, USA</h3><p>Clinical Vision and AI Lab<br>School of Informatics, Computing, and Cyber Systems<br>Northern Arizona University</p>'+link('mailto:'+F['email'],F['email'],'email')+'</div><div><h3>Academic profiles</h3>'+links([(v,k+' →') for k,v in F['profiles'].items()])+links([('cv.pdf','Download public CV ↓')])+'</div></div>'))
(OUT/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+p+('/' if p else '')+'</loc></url>' for p in pages)+'</urlset>')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
(OUT/'404.html').write_text(f'<!doctype html><html lang="en"><title>Page not found</title><h1>Page not found</h1><a href="{BASE}">Return to Md Mehedi Hasan’s portfolio</a></html>')
print(len(pages),'pages generated')
def font(family):
 for suffix,source in [('woff2','files/'+family+'-latin-wght-normal.woff2'),('txt','LICENSE')]:
  file=family+'.'+suffix
  target=CACHE/file
  if not target.exists():target.write_bytes(fetch('https://cdn.jsdelivr.net/npm/@fontsource-variable/'+family+'/'+source))
  shutil.copy(target,OUT/file)
with ThreadPoolExecutor(2) as pool:list(pool.map(font,['inter','source-serif-4']))
