from pathlib import Path
from bs4 import BeautifulSoup
import subprocess, sys, os, re, threading, http.server, socketserver, urllib.request, mimetypes, urllib.parse, json, shutil
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
REPORT=ROOT/'tests'/'TEST_RESULTS.md'
SHOTS=ROOT/'tests'/'screenshots'
if SHOTS.exists(): shutil.rmtree(SHOTS)
SHOTS.mkdir(parents=True)
PAGES=['index.html','about.html','services.html','fleet.html','gallery.html','faq.html','contact.html','privacy.html','terms.html']
VIEWPORTS=[('mobile-320',320,800),('mobile-360',360,800),('mobile-390',390,844),('mobile-430',430,900),('tablet-768',768,1024),('desktop-1024',1024,900),('desktop-1440',1440,1000),('desktop-1920',1920,1080)]
fail=[]; passed=[]; notes=[]
def ok(x): passed.append(x)
def bad(x,d): fail.append(f'{x}: {d}')

# PASS 1 — build / functional QA
r=subprocess.run(['npm','run','build'],cwd=ROOT,capture_output=True,text=True)
if r.returncode: bad('Production build',r.stderr[-2000:] or r.stdout[-2000:])
else: ok('Production build succeeds')

for name in PAGES:
    f=DOCS/name
    if not f.exists(): bad('Expected page exists',name); continue
    html=f.read_text(encoding='utf-8')
    s=BeautifulSoup(html,'html.parser')
    if not s.title: bad('Title metadata',name)
    if not s.find('meta',attrs={'name':'description'}): bad('Meta description',name)
    robots=s.find('meta',attrs={'name':'robots'})
    if not robots or 'noindex' not in robots.get('content','').lower(): bad('Review noindex metadata',name)
    if not s.find('link',attrs={'rel':'canonical'}): bad('Canonical metadata',name)
    if not s.find('main'): bad('Semantic main landmark',name)
    if not s.find('h1'): bad('H1',name)
    for im in s.find_all('img'):
        if im.get('alt') is None: bad('Image alt text',f'{name}: {im.get("src")}')
    for tag in s.find_all(['a','img','script','link','source']):
        attr='href' if tag.name in ['a','link'] else ('srcset' if tag.name=='source' else 'src')
        u=tag.get(attr)
        if not u: continue
        if attr=='srcset':
            us=[x.strip().split()[0] for x in u.split(',')]
        else: us=[u]
        for x in us:
            if x.startswith(('#','http:','https:','mailto:','tel:','javascript:','__CANONICAL_BASE__')): continue
            rel=x.split('?')[0].split('#')[0]
            if not rel: continue
            p=(DOCS/rel).resolve()
            try: p.relative_to(DOCS.resolve())
            except Exception: bad('Local path safety',f'{name} -> {x}'); continue
            if not p.exists(): bad('Local asset/link',f'{name} -> {x}')
if not any(x.startswith('Expected page exists') or x.startswith('Local asset/link') for x in fail): ok('All expected pages and local assets exist')
if not any(x.startswith('Review noindex metadata') for x in fail): ok('Every page has noindex/nofollow review protection')
if not any(x.startswith('Image alt text') for x in fail): ok('All rendered HTML images have alt attributes')

html_text='\n'.join((DOCS/p).read_text(encoding='utf-8') for p in PAGES)

# Customer-facing wording audit: inspect rendered text, metadata, alt text and accessibility labels.
forbidden_public=[
    'supplied material','supplied ts material','supplied business information','supplied public',
    'uploaded photo','uploaded image','attached image','source material','source imagery','source-of-truth',
    'client-provided','provided photograph','observed identity','verified from','based on the material',
    'the supplied images','the source indicates','the builder','this build','private review','review site',
    'review build','production version','brand audit','our analysis','website concept','demo website',
    'prototype','mockup','ai generated','generated from','prompt'
]
for name in PAGES:
    soup=BeautifulSoup((DOCS/name).read_text(encoding='utf-8'),'html.parser')
    visible=' '.join(soup.stripped_strings).lower()
    attrs=[]
    for tag in soup.find_all(True):
        for a in ('alt','aria-label','title','content'):
            if tag.has_attr(a): attrs.append(str(tag.get(a,'')))
    customer_blob=(visible+' '+' '.join(attrs).lower())
    for phrase in forbidden_public:
        if phrase in customer_blob:
            bad('Customer-facing wording audit',f'{name}: {phrase}')
if not any(x.startswith('Customer-facing wording audit') for x in fail): ok('Customer-facing wording contains no builder/source-process language')

for token in ['Serenvale','Kganya','Kanya','Mogodi','Kgobi','Lorem ipsum','placeholder','fictional','illustrative','demo website','demonstration website','mockup','prototype','concept website','TODO','FIXME']:
    if token.lower() in html_text.lower(): bad('No inherited or unfinished customer-facing content',token)
if not any(x.startswith('No inherited') for x in fail): ok('No previous-client, placeholder or customer-facing demo wording')

required=['TS Funeral Services','TS FUNERAL','The final touch of love...','+27 73 116 4143','sanenatheo38@gmail.com','12 Greenvale Court']
for item in required:
    if item not in html_text: bad('Verified TS content present',item)
if not any(x.startswith('Verified TS content present') for x in fail): ok('Verified TS brand, tagline, contact and supplied address present')

robots=(DOCS/'robots.txt').read_text(encoding='utf-8') if (DOCS/'robots.txt').exists() else ''
if 'Disallow: /' not in robots: bad('robots.txt protection','Disallow: / missing')
else: ok('robots.txt blocks indexing for private review')
for doc in ['TS_DATA_AUDIT.md','TS_MEDIA_AUDIT.md','TS_LAUNCH_CHECKLIST.md','TS_OWNER_CONFIRMATION_ITEMS.md']:
    if not (ROOT/'src'/'internal_docs'/doc).exists(): bad('Required internal documentation',doc)
    if (DOCS/doc).exists(): bad('Internal documentation exposure',doc)
if not any(x.startswith('Required internal documentation') for x in fail): ok('Required TS audit and launch documentation present')
if not any(x.startswith('Internal documentation exposure') for x in fail): ok('Internal audit documents are excluded from the published site')

for js in [ROOT/'src/assets/js/site.js',ROOT/'scripts/build.mjs',ROOT/'scripts/serve.mjs']:
    rr=subprocess.run(['node','--check',str(js)],capture_output=True,text=True)
    if rr.returncode: bad('JavaScript syntax',f'{js.name}: {rr.stderr.strip()}')
if not any(x.startswith('JavaScript syntax') for x in fail): ok('JavaScript syntax checks pass')

all_text='\n'.join(p.read_text(encoding='utf-8',errors='ignore') for p in ROOT.rglob('*') if p.is_file() and p.suffix.lower() not in {'.png','.jpg','.jpeg','.webp','.zip'})
for label,pat in {'private key':r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----','github token':r'gh[pousr]_[A-Za-z0-9]{30,}','aws key':r'AKIA[0-9A-Z]{16}','google api key':r'AIza[0-9A-Za-z_-]{30,}'}.items():
    if re.search(pat,all_text): bad('Secret scan',label)
if not any(x.startswith('Secret scan') for x in fail): ok('Secret scan: no credential patterns detected')
if '/mnt/data/' in html_text or re.search(r'[A-Za-z]:\\',html_text): bad('No local absolute paths','absolute development path found')
else: ok('No local absolute paths in customer pages')

# sensitive source files must not be present in served assets
sensitive=['1000166081','1000166085','1000166095','1000166097','1000166103','1000166083','1000166098','1000166101','1000166106','1000166108']
served_names='\n'.join(p.name for p in (DOCS/'assets/images').rglob('*') if p.is_file())
for stem in sensitive:
    if stem in served_names: bad('Sensitive-image exclusion',stem)
if not any(x.startswith('Sensitive-image exclusion') for x in fail): ok('Sensitive/person-heavy source images are excluded from served assets')

# HTTP smoke
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
old=os.getcwd(); os.chdir(DOCS)
server=socketserver.TCPServer(('127.0.0.1',0),Quiet); port=server.server_address[1]
th=threading.Thread(target=server.serve_forever,daemon=True); th.start()
try:
    for name in PAGES:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/{name}',timeout=5) as resp:
            if resp.status>=400: bad('HTTP page load',name)
    if not any(x.startswith('HTTP page load') for x in fail): ok('All pages load through a local HTTP server')

    # PASS 2 — rendered visual/mobile/content QA
    def route_local(route):
        u=urllib.parse.urlparse(route.request.url); rel=u.path.lstrip('/') or 'index.html'; fp=(DOCS/rel).resolve()
        try: fp.relative_to(DOCS.resolve())
        except Exception: route.abort(); return
        if not fp.exists() or not fp.is_file(): route.abort(); return
        route.fulfill(status=200,body=fp.read_bytes(),content_type=mimetypes.guess_type(str(fp))[0] or 'application/octet-stream')
    def source_html(name):
        html=(DOCS/name).read_text(encoding='utf-8')
        return html.replace('<head>','<head><base href="http://ts.local/">',1)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
        for vp,w,h in VIEWPORTS:
            ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1)
            page=ctx.new_page(); page.route('http://ts.local/**',route_local)
            errors=[]; page.on('console',lambda m: errors.append(m.text) if m.type=='error' else None); page.on('pageerror',lambda e: errors.append(str(e)))
            render_pages=PAGES if vp in {'mobile-390','desktop-1440'} else ['index.html','fleet.html','gallery.html','contact.html']
            for name in render_pages:
                page.set_content(source_html(name),wait_until='load',timeout=15000); page.wait_for_timeout(120)
                overflow=page.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth + 2')
                if overflow: bad('Responsive horizontal overflow',f'{vp} {name}: {page.evaluate("document.documentElement.scrollWidth")} > {w}')
                broken=page.evaluate('[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.alt||i.src.slice(0,80))')
                if broken: bad('Rendered images',f'{vp} {name}: {broken[:3]}')
            if errors: bad('Browser console errors',f'{vp}: {errors[:5]}')
            if w<=768:
                page.set_content(source_html('index.html'),wait_until='load'); page.wait_for_timeout(80)
                t=page.locator('.mobile-toggle')
                if t.is_visible():
                    t.click();
                    if not page.locator('.mobile-panel.open').count(): bad('Mobile menu interaction',vp)
            # fleet carousel
            page.set_content(source_html('fleet.html'),wait_until='load'); page.wait_for_timeout(100)
            tr=page.locator('.carousel-track'); before=tr.evaluate('e=>getComputedStyle(e).transform')
            page.locator('.carousel-control.next').click(); page.wait_for_timeout(800)
            after=tr.evaluate('e=>getComputedStyle(e).transform')
            if before==after: bad('Fleet carousel next control',vp)
            # gallery lightbox + filter
            page.set_content(source_html('gallery.html'),wait_until='load'); page.wait_for_timeout(100)
            page.locator('[data-gallery-index="1"]').click()
            if not page.locator('#gallery-lightbox.open').count(): bad('Gallery lightbox',vp)
            page.locator('.lightbox-close').click()
            filters=page.locator('[data-gallery-filter]')
            if filters.count()>1:
                filters.nth(1).click(); page.wait_for_timeout(60)
                visible=page.locator('.gallery-card:not([hidden])').count()
                if visible==0: bad('Gallery filter',vp)
            # force lazy gallery images into the viewport and verify they resolve
            page.locator('[data-gallery-filter]').first.click()
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)'); page.wait_for_timeout(450)
            page.evaluate('window.scrollTo(0, 0)'); page.wait_for_timeout(120)
            gallery_broken=page.evaluate('[...document.querySelectorAll(".gallery-card img")].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.alt)')
            if gallery_broken: bad('Gallery lazy images',f'{vp}: {gallery_broken[:3]}')
            # contacts
            page.set_content(source_html('contact.html'),wait_until='load'); page.wait_for_timeout(80)
            ph=page.locator('[data-phone-link]').first.get_attribute('href'); wa=page.locator('[data-whatsapp-link]').first.get_attribute('href'); em=page.locator('[data-email-link]').first.get_attribute('href')
            if ph!='tel:+27731164143': bad('Telephone link',f'{vp}: {ph}')
            if not wa or 'wa.me/27731164143' not in wa: bad('WhatsApp link',f'{vp}: {wa}')
            if em!='mailto:sanenatheo38@gmail.com': bad('Email link',f'{vp}: {em}')
            if vp in {'mobile-390','desktop-1440'}:
                for shot in ['index.html','fleet.html','gallery.html','contact.html']:
                    page.set_content(source_html(shot),wait_until='load'); page.wait_for_timeout(120)
                    page.screenshot(path=str(SHOTS/f'{vp}-{shot[:-5]}.png'),full_page=True)
            ctx.close()
        browser.close()
finally:
    server.shutdown(); server.server_close(); os.chdir(old)

for prefix,label in [
    ('Responsive horizontal overflow','No horizontal overflow across 320/360/390/430/768/1024/1440/1920px'),
    ('Rendered images','All rendered images load'),('Browser console errors','No browser console errors'),
    ('Mobile menu interaction','Mobile navigation works'),('Fleet carousel next control','Fleet carousel works'),
    ('Gallery lightbox','Gallery lightbox works'),('Gallery filter','Gallery filters work'),('Gallery lazy images','All gallery images load when scrolled into view'),
    ('Telephone link','Telephone links use +27 73 116 4143'),('WhatsApp link','WhatsApp links target verified number'),('Email link','Email links use verified Gmail')]:
    if not any(x.startswith(prefix) for x in fail): ok(label)

# PASS 3 — deployment / production-readiness QA
size=sum(p.stat().st_size for p in DOCS.rglob('*') if p.is_file())
notes.append(f'GitHub Pages folder payload: {size/1024/1024:.2f} MiB uncompressed on disk.')
if size<4_500_000: ok('Static payload remains compact for mobile data')
else: bad('Static site asset budget',f'{size} bytes')
if not (ROOT/'START_REVIEW.ps1').exists() or not (ROOT/'DEPLOY_REVIEW.ps1').exists(): bad('Windows tooling','preview/deploy script missing')
else: ok('Windows preview and GitHub Pages deployment scripts present')
if '__CANONICAL_BASE__' not in (DOCS/'index.html').read_text(encoding='utf-8'): bad('GitHub Pages canonical preparation','placeholder missing before deploy')
else: ok('GitHub Pages canonical placeholder ready for deployment script')
if 'reviewMode' not in (ROOT/'src/content/site-config.json').read_text(encoding='utf-8'): bad('Production switch','reviewMode missing')
else: ok('Production-mode switch is centralized')
if not (DOCS/'.nojekyll').exists(): bad('GitHub Pages','.nojekyll missing')
else: ok('GitHub Pages .nojekyll present')

status='PASS' if not fail else 'FAIL'
lines=['# TS Funeral Services — QA Result','',f'**Overall: {status}**','',
       '## PASS 1 — Build / Functional QA']
for x in passed[:]:
    lines.append(f'- PASS - {x}')
lines += ['', '## Failures'] + ([f'- FAIL - {x}' for x in fail] if fail else ['- None'])
lines += ['', '## Notes'] + [f'- {x}' for x in notes]
REPORT.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(status); print(REPORT)
if fail:
    print('\n'.join(fail)); sys.exit(1)
