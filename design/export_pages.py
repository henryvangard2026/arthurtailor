"""Split the single-page design into a multi-page static site."""
import sys, re, os
src, outdir = sys.argv[1], sys.argv[2]
s = open(src).read()
body = s[s.index('<x-dc>') + 6:s.index('</x-dc>')]
helmet = body[body.index('<helmet>') + 8:body.index('</helmet>')]
body = body[body.index('</helmet>') + 9:]
body = body.replace('{{accent}}', '#C41A1A')
body = body.replace('/_blob/7df209d1dba5395db2e829ebbb6f6a28', 'man.png').replace('/_blob/c9b33452a392a2e40ac7f7f2fdd20ac4', 'woman.png').replace('/_blob/07e150841883c135f48bba211a7bb842', 'tailor-at-work-2.jpg').replace('/_blob/dbde84dd9b8d234c9c64a521f3442ad4', 'svc-suits.jpg').replace('/_blob/b386a0ff4b20a225fc67675a7e5149cb', 'svc-bridal.jpg').replace('/_blob/dbeb2546a1e892c5c8589dcd38fcade0', 'svc-coats.jpg').replace('/_blob/b488f3408e25280d5b6d20753dbc26f6', 'svc-uniforms.jpg')
assert '{{' not in body and '_blob' not in body
import re as _re
body = _re.sub(r'<div class="photo" data-src="([^"]+)" data-alt="([^"]*)" style="([^"]*)"></div>',
               lambda m: f'<img src="{m.group(1)}" alt="{m.group(2)}" loading="lazy" style="{m.group(3)}; display: block; object-fit: cover">', body)
assert 'class="photo"' not in body
body = _re.sub(r'class="hero-photo" data-bg="([^"]+)" style="background: #14234F; color: #FFFFFF"',
               lambda m: f'class="hero-photo" style="background: linear-gradient(100deg, rgba(14,24,56,0.92) 0%, rgba(20,35,79,0.80) 45%, rgba(20,35,79,0.45) 100%), url(\'{m.group(1)}\') center / cover no-repeat #14234F; color: #FFFFFF"', body)
from urllib.parse import quote_plus as _q
body = _re.sub(r'<div class="map" data-q="([^"]+)" style="([^"]*)"></div>',
               lambda m: f'<iframe title="Map to Arthur Tailor" src="https://www.google.com/maps?q={_q(m.group(1))}&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" style="{m.group(2)}; border: 0; display: block"></iframe>', body)
body = body.replace('<header style="', '<header class="site-header" style="', 1)
body = _re.sub(r'class="bg-photo" data-bg="([^"]+)" style="([^"]*)"',
               lambda m: f'class="bg-photo" style="{m.group(2)}; background-image: linear-gradient(180deg, rgba(10,16,40,0.15) 0%, rgba(10,16,40,0.88) 100%), url(\'{m.group(1)}\'); background-size: cover; background-position: center"', body)
assert 'data-bg=' not in body
assert 'data-bg=' not in body and 'class="map"' not in body

# working quote form (FormSubmit)
fs = body.index('<div id="contact"')
io = body.index('>', fs) + 1
new_form = body[fs:io].replace('<div id="contact"', '<form id="contact" action="https://formsubmit.co/arthurtailorwbl@gmail.com" method="POST"')
be = body.index('</button>', fs) + 9
cl = body.index('</div>', be)
sec = body[io:be]
sec = sec.replace('id="q-name" type="text"', 'id="q-name" name="name" type="text" required')
sec = sec.replace('id="q-phone" type="text"', 'id="q-phone" name="contact" type="text" required')
sec = sec.replace('id="q-msg" rows="4"', 'id="q-msg" name="message" rows="4" required')
sec = sec.replace('<button type="button"', '<button type="submit"')
hidden = ('\n<input type="hidden" name="_subject" value="New quote request — arthurtailor.com">'
          '\n<input type="hidden" name="_template" value="table">'
          '\n<input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off" aria-hidden="true">')
body = body[:fs] + new_form + hidden + sec + '\n</form>' + body[cl + 6:]

# outer wrapper
wrap_open = body[:body.index('<!-- Header -->')]
wrap_close = '</div>'
inner = body[body.index('<!-- Header -->'):body.rindex('</div>')]

names = ['Header', 'Hero', 'Trust strip', 'Services', 'Pricing', 'How it works', 'Craft', 'Before After', 'FAQ', 'Visit + Contact', 'Partners', 'Footer']
pos = [inner.index(f'<!-- {n} -->') for n in names] + [len(inner)]
S = {n: inner[pos[i]:pos[i + 1]] for i, n in enumerate(names)}

link = 'style="color: #14234F; text-decoration: none; padding: 10px 0{extra}"'
def nav(active):
    items = [('index.html', 'Home'), ('services.html', 'Services'), ('pricing.html', 'Pricing'),
             ('before-after.html', 'Before & After'), ('faq.html', 'FAQ'), ('contact.html', 'Contact')]
    out = []
    for href, label in items:
        on = label == active
        extra = '; font-weight: 700; border-bottom: 2px solid #C41A1A' if on else ''
        cur = ' aria-current="page"' if on else ''
        out.append(f'<a href="{href}"{cur} {link.format(extra=extra)}>{label.replace("&", "&amp;")}</a>')
    return '\n'.join(out)

hdr = S['Header']
n0 = hdr.index('<nav'); n1 = hdr.index('>', n0) + 1; n2 = hdr.index('<a href="tel:', n1)
def header(active):
    h = hdr[:n1] + '\n' + nav(active) + '\n' + hdr[n2:]
    return h.replace('href="#top"', 'href="index.html"')

def fix(x):
    return (x.replace('href="#contact"', 'href="contact.html#contact"')
             .replace('href="#tech-er"', 'href="index.html#tech-er"'))

def to_h1(x):
    return x.replace('<h2 ', '<h1 ', 1).replace('</h2>', '</h1>', 1)

cta = '''<!-- CTA -->
<section style="background: #FFFFFA; border-top: 1px solid #E3DFCC; padding: 64px 24px">
<div style="max-width: 1200px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 24px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: 'Libre Caslon Text', Georgia, serif; font-size: 32px; line-height: 1.2; font-weight: 700; color: #14234F">Ready to get it fitted?</h2>
<p style="margin: 0; font-size: 17px; color: #4A4F63">Walk-ins welcome — or call and we&rsquo;ll answer your questions.</p>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 14px">
<a href="tel:+19522017133" style="background: #C41A1A; color: #FFFFFF; text-decoration: none; padding: 16px 28px; border-radius: 4px; font-weight: 600; font-size: 16px">Call (952) 201-7133</a>
<a href="contact.html" style="border: 2px solid #14234F; color: #14234F; text-decoration: none; padding: 14px 26px; border-radius: 4px; font-weight: 600; font-size: 16px">Visit the shop</a>
</div>
</div>
</section>

'''
more = '''<div style="display: flex; justify-content: center"><a href="services.html" style="border: 2px solid #14234F; color: #14234F; text-decoration: none; padding: 14px 26px; border-radius: 4px; font-weight: 600; font-size: 16px">See all services &amp; pricing</a></div>'''

home_how = S['How it works']
# add a link under "How it works" on Home
home_how = home_how[:home_how.rindex('</div>\n</section>')] + more + '\n</div>\n</section>\n\n'

foot = fix(S['Footer'])
import json as _json
_gpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gallery.json')
_pairs = _json.load(open(_gpath)) if os.path.exists(_gpath) else []
ba = S['Before After']
if _pairs:
    cards = []
    for g in _pairs:
        cap = g.get('caption', '')
        cards.append(f'''<figure style="margin: 0; background: #FFFFFA; border: 1px solid #E3DFCC; border-radius: 10px; overflow: hidden">
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 2px; background: #E3DFCC">
<div style="position: relative"><img src="/gallery/{g['before']}" alt="Before: {g['title']}" loading="lazy" style="width: 100%; height: 300px; object-fit: cover; display: block"><span style="position: absolute; top: 10px; left: 10px; background: #14234F; color: #FFFFFF; font-size: 12px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; padding: 4px 8px; border-radius: 3px">Before</span></div>
<div style="position: relative"><img src="/gallery/{g['after']}" alt="After: {g['title']}" loading="lazy" style="width: 100%; height: 300px; object-fit: cover; display: block"><span style="position: absolute; top: 10px; left: 10px; background: #C41A1A; color: #FFFFFF; font-size: 12px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; padding: 4px 8px; border-radius: 3px">After</span></div>
</div>
<figcaption style="padding: 16px 20px; display: flex; flex-direction: column; gap: 4px"><strong style="font-family: 'Libre Caslon Text', Georgia, serif; font-size: 20px; color: #14234F">{g['title']}</strong><span style="font-size: 15px; color: #4A4F63">{cap}</span></figcaption>
</figure>''')
    g0 = ba.index('<div class="ba-gallery"')
    depth, i = 0, g0
    while True:
        o = ba.find('<div', i); c = ba.find('</div>', i)
        if o != -1 and o < c: depth += 1; i = o + 4
        else:
            depth -= 1; i = c + 6
            if depth == 0: break
    ba = ba[:g0] + '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 24px">' + '\n'.join(cards) + '</div>' + ba[i:]
aside = S['Partners']
a0 = aside.index('<section id="partners"'); a1 = aside.index('>', a0) + 1
aside = aside[:a0] + '<aside id="partners" class="partners" aria-label="Our Partners">' + aside[a1:]
aside = aside[:aside.rindex('</section>')] + '</aside>' + aside[aside.rindex('</section>') + 10:]
layout_css = ('.layout{display:flex;flex-wrap:wrap;align-items:stretch}'
              '.main-col{flex:999 1 640px;min-width:0}'
              '.partners{flex:1 1 420px;max-width:100%;background:#FFFFFA;border-left:1px solid #E3DFCC;padding:48px 28px}'
              '.partners-inner{position:sticky;top:124px}'
              '.site-header{position:sticky;top:0;z-index:50;box-shadow:0 2px 12px rgba(20,35,79,0.06)}'
              '.js .reveal{opacity:0;transform:translateY(18px);transition:opacity .7s ease,transform .7s ease}.js .reveal.in{opacity:1;transform:none}'
              '@media (prefers-reduced-motion: reduce){.js .reveal{opacity:1;transform:none;transition:none}}'
              '.main-col>section{padding-left:48px!important;padding-right:48px!important}'
              '@media (max-width: 1099px){.site-header{position:static}.partners{border-left:0;border-top:1px solid #E3DFCC}.partners-inner{position:static}}'
              '@media (max-width: 640px){.main-col>section{padding-left:24px!important;padding-right:24px!important}.hero-photo h1{font-size:40px!important}.hero-photo>div{padding-top:64px!important;padding-bottom:72px!important}}')
pages = {
    'index.html': ('Home', 'Arthur Tailor — Clothing Alterations in White Bear Lake, MN',
                   'Clothing alterations in White Bear Lake, MN. Hems, suits, wedding and prom dresses, zippers, and repairs. Walk-ins welcome, free fittings, most work ready within one week.',
                   [fix(S['Hero']), S['Trust strip'], home_how, S['Craft'], cta]),
    'services.html': ('Services', 'Services — Arthur Tailor, White Bear Lake MN',
                      'Alterations for everyday clothes, suits and formal wear, bridal and prom dresses, zippers, and repairs, coats and uniforms in White Bear Lake, MN.',
                      [to_h1(S['Services']), S['How it works'], cta]),
    'pricing.html': ('Pricing', 'Pricing — Arthur Tailor, White Bear Lake MN',
                     'Starting prices for hems, suit alterations, bridal and prom dresses, zippers, and repairs. Free fittings and quotes; most alterations ready within one week.',
                     [to_h1(S['Pricing']), cta]),
    'before-after.html': ('Before & After', 'Before &amp; After — Arthur Tailor, White Bear Lake MN',
                 'Before-and-after photos of alterations done at Arthur Tailor in White Bear Lake, MN.',
                 [to_h1(ba), cta]),
    'faq.html': ('FAQ', 'FAQ — Arthur Tailor, White Bear Lake MN',
                 'Answers about walk-ins, turnaround, fittings, quotes and payment at Arthur Tailor in White Bear Lake, MN.',
                 [to_h1(S['FAQ']), cta]),
    '404.html': ('', 'Page not found — Arthur Tailor',
                 'This page could not be found on arthurtailor.com.',
                 ['''<section style="padding: 120px 24px; text-align: center">
<div style="max-width: 640px; margin: 0 auto; display: flex; flex-direction: column; gap: 18px; align-items: center">
<h1 style="margin: 0; font-family: 'Libre Caslon Text', Georgia, serif; font-size: 48px; line-height: 1.1; font-weight: 700; color: #14234F">This page doesn&rsquo;t fit.</h1>
<p style="margin: 0; font-size: 18px; color: #4A4F63">We couldn&rsquo;t find that page. Try the menu above, or head back home.</p>
<a href="index.html" style="background: #C41A1A; color: #FFFFFF; text-decoration: none; padding: 16px 28px; border-radius: 4px; font-weight: 600; font-size: 16px">Back to home</a>
</div>
</section>
''']),
    'contact.html': ('Contact', 'Contact & Hours — Arthur Tailor, White Bear Lake MN',
                     'Visit Arthur Tailor at 947 Wildwood Rd, White Bear Lake, MN 55110. Open Mon–Fri 10–5:30, Sat 11–3. Call (952) 201-7133 or request a free quote.',
                     [to_h1(S['Visit + Contact'])]),
}
ld = ('{"@context":"https://schema.org","@type":"LocalBusiness","name":"Arthur Tailor","slogan":"alter to fit",'
      '"description":"Clothing alterations: hems, suits, wedding and prom dresses, zippers, and repairs.",'
      '"url":"https://arthurtailor.com","telephone":"+1-952-201-7133","email":"arthurtailorwbl@gmail.com",'
      '"address":{"@type":"PostalAddress","streetAddress":"947 Wildwood Rd","addressLocality":"White Bear Lake","addressRegion":"MN","postalCode":"55110","addressCountry":"US"},'
      '"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"10:00","closes":"17:30"},'
      '{"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"11:00","closes":"15:00"}]}')
os.makedirs(outdir, exist_ok=True)
for fn, (active, title, desc, parts) in pages.items():
    path = '' if fn == 'index.html' else fn.replace('.html', '')
    if fn == '404.html': path = ''
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">{'<meta name="robots" content="noindex">' if fn == '404.html' else ''}
<link rel="canonical" href="https://arthurtailor.com/{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://arthurtailor.com/{path}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
{helmet.strip()}
REVEALJS
<style>html{{scroll-behavior:smooth}}*{{box-sizing:border-box}}{layout_css}</style>
{'<script type="application/ld+json">' + ld + '</script>' if fn == 'index.html' else ''}
</head>
<body>
{wrap_open}{header(active)}<div class="layout">\n<main class="main-col">\n{''.join(parts)}</main>\n{aside}</div>\n{foot}{wrap_close}
</body>
</html>
'''
    for a in ['index.html','services.html','pricing.html','before-after.html','faq.html','contact.html','favicon.svg','man.png','woman.png','tailor-at-work-2.jpg','svc-suits.jpg','svc-bridal.jpg','svc-coats.jpg','svc-uniforms.jpg']:
        html = html.replace(f'href="{a}', f'href="/{a}').replace(f'src="{a}', f'src="/{a}')
    html = html.replace('href="/index.html#', 'href="/#').replace('href="/index.html"', 'href="/"')
    for a in ['services','pricing','before-after','faq','contact']:
        html = html.replace(f'href="/{a}.html', f'href="/{a}')
    assert 'href="#services"' not in html and 'href="#visit"' not in html
    html = html.replace('REVEALJS', "<script>document.documentElement.classList.add('js');addEventListener('DOMContentLoaded',function(){var els=[].slice.call(document.querySelectorAll('.main-col > section')).slice(1);if(!('IntersectionObserver' in window)){return;}var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target);}});},{rootMargin:'0px 0px -8% 0px'});els.forEach(function(el){el.classList.add('reveal');io.observe(el);});setTimeout(function(){els.forEach(function(el){el.classList.add('in');});},2500);});</script>")
    open(os.path.join(outdir, fn), 'w').write(html)
    print(fn, len(html))
