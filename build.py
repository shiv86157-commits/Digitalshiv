#!/usr/bin/env python3
"""Digital Shivv builder. Run:  python3 build.py
Reads data/*.json + content/blog/*.json and writes every page (clean URLs) + sitemap.xml.
Shared header/footer live here, so you edit them in ONE place."""
import json,os,re,html,glob,shutil
R=os.path.dirname(os.path.abspath(__file__));SITE="https://digitalshiv.in"   # <- change to your real domain
E=lambda s:html.escape(str(s),quote=True)
def J(p):return json.load(open(os.path.join(R,p),encoding='utf-8'))
def W(path,txt):
    f=os.path.join(R,path.strip('/'),'index.html') if path.endswith('/') else os.path.join(R,path.strip('/'))
    os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(txt)
SV=J('data/services.json');PRJ=J('data/projects.json');PC=PRJ['categories'];PL=PRJ['projects'];BC=J('data/blog-categories.json')
POSTS=[dict(J(f),slug=os.path.basename(f)[:-5]) for f in glob.glob(R+'/content/blog/*.json')]
POSTS.sort(key=lambda p:p.get('date',''),reverse=True)
ALLPOSTS=list(POSTS);POSTS=[p for p in POSTS if not p.get('draft')]      # drafts (saved from the admin) are never published
SEO=J('data/seo.json') if os.path.exists(os.path.join(R,'data/seo.json')) else {}   # per-page SEO overrides, edited in /shivuu/admin/ > Page SEO
PAGES=[]
MAP=[];PROC=[("Discover","We learn about your business, audience and competitors."),("Strategize","We build a clear plan with the right channels and goals."),("Execute","We launch creative campaigns and bring the plan to life."),("Optimize","We measure, learn and keep improving.")]
SVU=[(s['name'],'/services/%s/'%s['slug']) for s in SV]
# ---- visual design system helpers (icons / scenes) ----
IMG='/assets/images/'
SVI={'seo':('search','seo'),'social-media-marketing':('megaphone','social'),'website-development':('browser','website'),'content-marketing':('document','content'),'digital-marketing':('strategy','strategy')}
SCN={'Website Development':'website','SEO':'seo','Digital Marketing':'strategy','Social Media Marketing':'social','Content Marketing':'content'}
SCL=['seo','social','website','content','strategy']
def ic(n,cls=''):return '<div class="ico ico3d%s" aria-hidden="true"><img src="%sicons/%s.webp" alt="" width="66" height="66" loading="lazy" decoding="async"></div>'%(' '+cls if cls else '',IMG,n)

# ---- Lucide-style inline icons (24x24, stroke 2, round caps) – one consistent set ----
LUC={
'search':'<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
'compass':'<circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z"/>',
'rocket':'<path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1-.1-2.9-.8-.8-2.1-.8-2.9-.1z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.8 7.5-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3 2-4c1.6-1.1 5 0 5 0"/><path d="M12 15v5s3-.6 4-2c1.1-1.6 0-5 0-5"/>',
'trending-up':'<path d="M22 7 13.5 15.5 8.5 10.5 2 17"/><path d="M16 7h6v6"/>',
'pen-line':'<path d="M12 20h9"/><path d="M16.4 3.6a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
'layout':'<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/>',
'bar-chart':'<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
'check-circle':'<path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m9 11 3 3L22 4"/>',
'calendar':'<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
'lightbulb':'<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
'target':'<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
'settings':'<path d="M12.2 2h-.4a2 2 0 0 0-2 2v.2a2 2 0 0 1-1 1.7l-.4.3a2 2 0 0 1-2 0l-.2-.1a2 2 0 0 0-2.7.7l-.2.4a2 2 0 0 0 .7 2.7l.2.1a2 2 0 0 1 1 1.7v.5a2 2 0 0 1-1 1.8l-.2.1a2 2 0 0 0-.7 2.7l.2.4a2 2 0 0 0 2.7.7l.2-.1a2 2 0 0 1 2 0l.4.3a2 2 0 0 1 1 1.7v.2a2 2 0 0 0 2 2h.4a2 2 0 0 0 2-2v-.2a2 2 0 0 1 1-1.7l.4-.3a2 2 0 0 1 2 0l.2.1a2 2 0 0 0 2.7-.7l.2-.4a2 2 0 0 0-.7-2.7l-.2-.1a2 2 0 0 1-1-1.8v-.5a2 2 0 0 1 1-1.7l.2-.1a2 2 0 0 0 .7-2.7l-.2-.4a2 2 0 0 0-2.7-.7l-.2.1a2 2 0 0 1-2 0l-.4-.3a2 2 0 0 1-1-1.7V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
'mail':'<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
'phone':'<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
'message-circle':'<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22z"/>',
'instagram':'<rect width="20" height="20" x="2" y="2" rx="5"/><path d="M16 11.4A4 4 0 1 1 12.6 8 4 4 0 0 1 16 11.4z"/><path d="M17.5 6.5h.01"/>',
'chevron-down':'<path d="m6 9 6 6 6-6"/>',
}
def li(n,cls=''):return '<svg class="li%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false" width="20" height="20">%s</svg>'%(' '+cls if cls else '',LUC[n])
_SK=[('keyword','search'),('research','search'),('discover','search'),('understand','search'),('analys','search'),('audit','search'),('strateg','compass'),('plan','compass'),('roadmap','compass'),('on-page','settings'),('technical','settings'),('optimi','trending-up'),('improv','trending-up'),('grow','trending-up'),('report','bar-chart'),('monitor','bar-chart'),('measure','bar-chart'),('track','bar-chart'),('content','pen-line'),('write','pen-line'),('creat','lightbulb'),('idea','lightbulb'),('design','layout'),('layout','layout'),('develop','layout'),('build','layout'),('calendar','calendar'),('schedul','calendar'),('launch','rocket'),('execut','rocket'),('publish','rocket'),('go live','rocket'),('test','check-circle'),('review','check-circle'),('goal','target')]
_SD=['search','compass','rocket','trending-up','bar-chart','check-circle']
def stpi(i,t):
    tl=re.sub(r'<[^>]+>','',t).lower()
    for k,v in _SK:
        if k in tl:return '<div class="step-ico">%s</div>'%li(v)
    return '<div class="step-ico">%s</div>'%li(_SD[i%len(_SD)])
def scene(k):return '%sillustrations/scene-%s.svg'%(IMG,k)
def svcvis(d):
    i,sc=SVI.get(d['slug'],('strategy','strategy'))
    return '<div class="stage"><img src="%s" alt="%s illustration" width="640" height="420" loading="lazy" decoding="async"><img class="float-ico tr" src="%sicons/%s.webp" alt="" aria-hidden="true" loading="lazy"></div>'%(scene(sc),E(d['name']),IMG,i)
ART='<img class="cta-art cta-rocket" src="/assets/images/icons/rocket.webp" alt="" aria-hidden="true" loading="lazy"><img class="cta-art cta-target" src="/assets/images/icons/bars.webp" alt="" aria-hidden="true" loading="lazy">'
def logo(n=50):return '<a class="brand" href="/" aria-label="Digital Shivv home"><img src="/assets/images/logo.png" width="%d" height="%d" alt="Digital Shivv - Marketing That Grows logo"></a>'%(n,n)
TOG='<button class="theme-toggle" id="themeToggle" type="button" aria-label="Switch theme" title="Switch theme"><svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>'
def header(path):
    def a(h,t):
        on=(path==h) if h=='/' else path.startswith(h)
        return '<a href="%s"%s>%s</a>'%(h,' class="on" aria-current="page"' if on else '',t)
    dd=''.join('<a href="%s">%s</a>'%(u,E(n)) for n,u in SVU)
    return ('<!--HEADER--><header class="site-header"><div class="container header-in"><div class="left">'+logo()+TOG+'</div><button class="menu-btn" id="menuBtn" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav">☰</button><nav class="nav" id="nav" aria-label="Main navigation">'
     +a('/','Home')+a('/about/','About Us')+'<div class="dd">'+a('/services/','Services '+li('chevron-down','caret'))+'<div class="dd-menu">'+dd+'</div></div>'+a('/portfolio/','Our Portfolio')+a('/blog/','Blog')+a('/contact/','Contact Us')
     +'<a class="btn btn-primary" data-c="header.cta" href="/contact/">Get Free Consultation</a></nav></div></header><!--/HEADER-->')
def footer():
    sv=''.join('<li><a href="%s">%s</a></li>'%(u,E(n)) for n,u in SVU)
    return ('<!--FOOTER--><footer data-label="11. Footer &amp; Contact Details"><div class="container"><div class="f-grid"><div>'+logo(64)+'<p style="margin-top:14px"><span data-c="footer.tagline">Marketing That Grows</span></p><p style="margin-top:8px;font-size:.92rem"><span data-c="footer.about">Delhi-based digital marketing brand helping businesses grow online.</span></p></div>'
     '<div><h3>Quick Links</h3><ul><li><a href="/">Home</a></li><li><a href="/about/">About Us</a></li><li><a href="/services/">Services</a></li><li><a href="/portfolio/">Our Portfolio</a></li><li><a href="/blog/">Blog</a></li><li><a href="/contact/">Contact Us</a></li></ul></div>'
     '<div><h3>Our Services</h3><ul>'+sv+'</ul></div><div><h3>Contact</h3><ul>'
     '<li class="fc">'+li('mail')+'<a data-c="contact.email" data-txt data-attr="href" data-pre="mailto:" href="mailto:shiv86157@gmail.com">shiv86157@gmail.com</a></li>'
     '<li class="fc">'+li('phone')+'<a data-c="contact.phone" data-txt data-attr="href" data-pre="tel:+91" href="tel:+919354147191">9354147191</a></li>'
     '<li class="fc">'+li('message-circle')+'<span>WhatsApp:</span> <a data-c="contact.whatsapp" data-txt data-attr="href" data-pre="https://wa.me/91" href="https://wa.me/919354147191">9354147191</a></li>'
     '<li class="fc">'+li('instagram')+'<a data-c="contact.instagram" data-txt data-attr="href" data-pre="https://www.instagram.com/" data-post="/" data-strip="@" href="https://www.instagram.com/digitalshiv606/" target="_blank" rel="noopener">@digitalshiv606</a></li></ul></div></div>'
     '<div class="f-bottom"><span>© <span id="year">2026</span> Digital Shivv. All rights reserved.</span><nav aria-label="Legal"><a href="#">Privacy Policy</a><a href="#">Terms &amp; Conditions</a></nav></div></div></footer><!--/FOOTER-->')
def head(title,desc,path,noindex=False,schema=(),img='/assets/images/logo.png'):
    ld=''.join('<script type="application/ld+json">%s</script>'%json.dumps(x,ensure_ascii=False) for x in schema);u=SITE+path
    return ('<!DOCTYPE html><html lang="en" data-theme="dark"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
     '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">%s'
     '<meta property="og:type" content="website"><meta property="og:site_name" content="Digital Shivv"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s%s">'
     '<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#090D2C"><link rel="icon" href="/assets/images/logo.png">'
     '<script src="/js/theme.js"></script><link rel="stylesheet" href="/css/style.css"><link rel="stylesheet" href="/css/pages.css"><link rel="stylesheet" href="/css/animations.css"><link rel="stylesheet" href="/css/responsive.css"><link rel="stylesheet" href="/css/design.css">%s</head>')%(E(title),E(desc),u,'<meta name="robots" content="noindex,follow">' if noindex else '',E(title),E(desc),u,SITE,img,ld)
def crumbs(items,path):
    li=''.join('<li><a href="%s">%s</a></li>'%(u,E(n)) if u else '<li aria-current="page">%s</li>'%E(n) for n,u in items)
    ld={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":SITE+(u or path)} for i,(n,u) in enumerate(items)]}
    return '<nav aria-label="Breadcrumb"><ol class="crumbs">%s</ol></nav>'%li,ld
def build(path,title,desc,body,items=None,schema=(),noindex=False,img='/assets/images/logo.png'):
    d0=dict(path=path,default_title=title,default_description=desc,default_noindex=bool(noindex),default_og=img)
    o=SEO.get(path,{});title=o.get('title') or title;desc=o.get('description') or desc;img=o.get('og_image') or img
    if 'noindex' in o:noindex=bool(o['noindex'])
    if path!='/404.html':PAGES.append(dict(d0,title=title,description=desc,noindex=bool(noindex),og_image=img))
    cr,ld=('',None)
    if items:cr,ld=crumbs(items,path)
    sch=list(schema)+([ld] if ld else [])
    W(path,head(title,desc,path,noindex,sch,img)+'<body>'+header(path)+'<main>'+body.replace('@@CRUMBS@@',cr)+'</main>'+footer()+'<script src="/js/main.js"></script></body></html>')
    if not noindex and path!='/404.html':MAP.append(path)
def hero(eb,h1,intro,v='',extra=''):return '<section class="page-hero %s"><div class="container hero-text">@@CRUMBS@@<span class="eyebrow">%s</span><h1>%s</h1><p>%s</p>%s</div></section>'%(v,E(eb),E(h1),E(intro),extra)
def head2(eb,h2,sub=''):return '<div class="sec-head reveal"><span class="eyebrow">%s</span><h2>%s</h2>%s</div>'%(E(eb),E(h2),'<p>%s</p>'%E(sub) if sub else '')
def sec(inner,cls='',id=''):return '<section class="%s"%s><div class="container">%s</div></section>'%(cls,' id="%s"'%id if id else '',inner)
def cta(h="Ready To Grow? Let's Make It Happen!",p="Tell us about your business goals and we will suggest the right next step."):
    return '<section class="final">'+ART+'<div class="container reveal"><h2>%s</h2><p>%s</p><a class="btn btn-primary" href="/contact/">Get Free Consultation</a></div></section>'%(E(h),E(p))
def chips(label,cats,allname):return '<div class="chips" data-filter-group role="group" aria-label="%s"><button class="chip on" type="button" data-filter="all">%s</button>%s</div>'%(label,E(allname),''.join('<button class="chip" type="button" data-filter="%s">%s</button>'%(E(c),E(c)) for c in cats))
def media(img,alt,label,kind=None,k=0):
    if img:return '<img src="%s" alt="%s" loading="lazy" width="600" height="400">'%(E(img),E(alt))
    base=SCN.get(kind,'content');L=SCL[(SCL.index(base)+k)%len(SCL)]
    return '<div class="ph ph-art"><img src="%s" alt="" loading="lazy" width="600" height="400" decoding="async"><span>%s</span></div>'%(scene(L),E(label))
def pcard(p):
    return '<article class="card proj reveal" data-cat="%s"><div class="thumb">%s</div><span class="tag">%s</span><h3>%s</h3><p>%s</p><a class="more" href="/portfolio/%s/">View Project →</a></article>'%(E(p['category']),media(p.get('image'),p['name'],'Sample placeholder - not a real project',p['category']),E(p['category']),E(p['name']),E(p['desc']),p['slug'])
def pdef(p):
    d=dict(client="Client name placeholder",industry="Industry placeholder",overview="Placeholder: project overview goes here.",challenge="Placeholder: describe the business challenge.",strategy="Placeholder: describe the strategy used.",delivered=["Deliverable placeholder 1","Deliverable placeholder 2","Deliverable placeholder 3"],results=["Result placeholder (add only real, verified results)"],gallery=[]);d.update(p);return d
def bdef(p):
    d=dict(author="Author name placeholder",date="",updated="",read="",intro="Placeholder introduction. Replace with a short summary of the article.",image="",body='<h2>Section Heading Placeholder</h2><p>Article content will go here.</p><h3>Sub-heading Placeholder</h3><p>More article content will go here.</p><h2>Another Section Placeholder</h2><p>Final section content will go here.</p>');d.update(p);return d
def bcard(p):
    p=bdef(p);return '<article class="card blog reveal" data-cat="%s"><a class="thumb" href="/blog/%s/" tabindex="-1" aria-hidden="true">%s</a><span class="tag">%s</span><h3><a href="/blog/%s/">%s</a></h3><p>%s</p><div class="meta"><span>%s</span><span>%s</span></div><a class="more" href="/blog/%s/">Read More →</a></article>'%(E(p['category']),p['slug'],media(p['image'],p['title'],'Featured image placeholder',p['category']),E(p['category']),p['slug'],E(p['title']),E(p['excerpt']),E(p['date'] or 'Publication date placeholder'),E(p['read'] or 'Reading time placeholder'),p['slug'])
def ticks(l):return '<ul class="ticks">%s</ul>'%''.join('<li>%s</li>'%E(x) for x in l)
def faqs(l):return '<div class="faq">%s</div>'%''.join('<details class="reveal"><summary>%s</summary><p>%s</p></details>'%(E(f['q']),E(f['a'])) for f in l)
def steps():return '<div class="steps">%s</div>'%''.join('<div class="step reveal"><div class="num">%d</div>%s<h3>%s</h3><p>%s</p></div>'%(i+1,stpi(i,t),t,d) for i,(t,d) in enumerate(PROC))
def p_about():
    # About Us: redesigned to match the visual design system (design.css). No invented achievements, years, clients or statistics.
    st=lambda f,alt,w,h,extra='':'<div class="stage"><img src="/assets/images/illustrations/%s" alt="%s" width="%d" height="%d" decoding="async"%s></div>'%(f,E(alt),w,h,extra)
    hero_s=('<section class="page-hero ab-hero"><div class="container"><div class="hero-text">@@CRUMBS@@<span class="eyebrow">ABOUT DIGITAL SHIVV</span>'
      '<h1>We Help Businesses Build a Stronger <span class="grad-text">Digital Future.</span></h1>'
      '<p>Digital Shivv is a Delhi-based digital marketing brand helping businesses strengthen their online presence through strategic marketing, creative solutions and technology-driven growth.</p>'
      '</div>'
      '<div class="ab-hero-vis">'+'<div class="stage"><img src="/assets/images/illustrations/about-hero.webp" alt="Digital growth illustration with a glass tower rising from a laptop, a globe, analytics charts and target icons" width="1200" height="800" fetchpriority="high" decoding="async"></div>'+'</div></div></section>')
    who=sec('<div class="split"><div class="reveal"><span class="eyebrow">Who We Are</span><h2>More Than Digital Marketing, We Build Digital Growth.</h2>'
      '<p>Digital Shivv is a Delhi-based digital marketing brand. We help businesses build a stronger online presence with practical, creative and technology-driven solutions, so that every digital channel supports real business growth.</p>'
      '<ul class="ticks"><li>SEO and search visibility</li><li>Social media marketing</li><li>Website development</li><li>App development</li><li>CRM solutions</li></ul>'
      '<a class="btn btn-primary" href="/services/">Explore Our Services</a></div>'
      '<div class="about-vis reveal">'+st('about.webp','Digital marketing workspace with a laptop showing growth analytics, SEO, social media and email icons',849,740,' loading="lazy"')+'</div></div>','alt')
    fnd=sec('<div class="ab-founder"><div class="ab-portrait reveal"><div class="stage"><picture><source srcset="/assets/images/shiv-kumar.webp" type="image/webp"><img src="/assets/images/shiv-kumar.png" width="1129" height="1064" alt="Shiv Kumar, Founder of Digital Shivv" loading="lazy" decoding="async"></picture>'
      '<img class="float-ico tr" src="/assets/images/icons/bars.webp" alt="" aria-hidden="true" loading="lazy"></div></div>'
      '<div class="reveal"><span class="eyebrow">Meet Our Founder</span><h2>The Vision Behind Digital Shivv</h2><h3 class="ab-name">Shiv Kumar</h3><p class="ab-role">Founder, Digital Shivv</p>'
      '<p>Shiv Kumar is the founder of Digital Shivv, a Delhi-based digital marketing brand. He started Digital Shivv in Delhi with a clear vision: to help businesses build stronger digital identities.</p>'
      '<p>He believes that growth online comes from bringing together creative thinking, practical digital marketing strategies and technology, and from keeping the approach clear and focused on each business&#x27;s goals.</p><p>Today, Digital Shivv helps businesses strengthen their online presence through SEO, social media marketing, website development, app development and CRM solutions.</p>'
      '<a class="btn btn-ghost" href="/contact/">Talk To Our Team</a></div></div>')
    mv=sec(head2('Mission &amp; Vision'.replace('&amp;','&'),'The Purpose Behind Our Work')+'<div class="ab-mv"><div class="reveal">'+st('city.webp','Illustration of a city skyline with growth arrow and business, health, education and e-commerce icons',772,420,' loading="lazy"')+'</div><div class="ab-mv-cards">'
      '<article class="card mv reveal">'+ic('target')+'<h3>Our Mission</h3><p>To help businesses build a strong digital presence through effective marketing strategies, creative thinking and practical digital solutions.</p></article>'
      '<article class="card mv reveal">'+ic('rocket')+'<h3>Our Vision</h3><p>To become a trusted digital growth partner for businesses by making digital opportunities more accessible and effective.</p></article></div></div>')
    dif=[('target','Strategy-Driven Approach','Every plan starts with your goals, audience and market.'),('megaphone','Creative Thinking','Fresh ideas and clear messaging that help your brand stand out.'),('store','Business-Focused Solutions','Digital work that is built around what your business needs.'),('people','Customer-Centric Approach','We think from your customer\'s point of view first.'),('bars','Continuous Improvement','We review, learn and keep improving what we build.'),('mail','Transparent Communication','Clear, honest updates at every step.')]
    diff=sec(head2('What Makes Us Different','Built Around Your Business')+'<div class="grid g3">%s</div>'%''.join('<article class="card reveal">%s<h3>%s</h3><p>%s</p></article>'%(ic(i),E(t),E(d)) for i,t,d in dif),'alt')
    ap=[('Understand Your Business','We learn about your goals, audience and market.'),('Plan the Right Strategy','We shape a clear plan and choose the right channels.'),('Execute Digital Solutions','We create and launch the campaigns, content and digital assets.'),('Analyze and Improve','We review performance and keep improving.')]
    app=sec(head2('Our Approach','From Understanding To Improvement')+'<div class="steps">%s</div>'%''.join('<div class="step reveal"><div class="num">%d</div>%s<h3>%s</h3><p>%s</p></div>'%(i+1,stpi(i,t),E(t),E(d)) for i,(t,d) in enumerate(ap)))
    cards=''.join('<article class="card reveal">%s<h3>%s</h3><p>%s</p><a class="more" href="/services/%s/">Learn More</a></article>'%(ic(SVI[x['slug']][0]),E(x['name']),E(x['short']),x['slug']) for x in SV)
    svc=sec(head2('Our Services','Digital Services To Grow Your Brand')+'<div class="svc-layout"><div class="stage reveal"><img src="/assets/images/illustrations/services.webp" alt="Laptop with growth chart surrounded by SEO, social media, email and marketing icons" width="622" height="700" loading="lazy" decoding="async"></div><div class="grid">%s</div></div>'%cards,'alt')
    fin='<section class="final">'+ART+'<div class="container reveal"><h2>Ready to Grow Your Business Digitally?</h2><p>Let\'s build a stronger digital presence for your business with the right strategy and solutions.</p><a class="btn btn-primary" href="/contact/">Get Free Consultation</a></div></section>'
    org={"@context":"https://schema.org","@type":"Organization","name":"Digital Shivv","url":SITE+"/","logo":SITE+"/assets/images/logo.png","description":"Delhi-based digital marketing and growth agency.","slogan":"Marketing That Grows","address":{"@type":"PostalAddress","addressLocality":"Delhi","addressCountry":"IN"},"founder":{"@type":"Person","name":"Shiv Kumar","jobTitle":"Founder"},"email":"shiv86157@gmail.com","sameAs":["https://www.instagram.com/digitalshiv606/"]}
    build('/about/','About Digital Shivv | Delhi Digital Marketing Agency','Meet Digital Shivv, a Delhi-based digital marketing agency founded by Shiv Kumar. Discover our approach to digital marketing, creative strategies, and business growth.',hero_s+who+fnd+mv+diff+app+svc+fin,[('Home','/'),('About Us',None)],[org],img='/assets/images/shiv-kumar.png')
def p_services():
    b=hero('Services','Digital Marketing Services Built for Growth','Placeholder introduction. Choose a service to learn how we can help.','v-center')
    b+=sec('<div class="grid g3">%s</div>'%''.join('<article class="card reveal">%s<h3>%s</h3><p>%s</p><a class="more" href="/services/%s/">Learn More →</a></article>'%(ic(SVI[s['slug']][0]),E(s['name']),E(s['short']),s['slug']) for s in SV))
    b+=sec(head2('How We Work','Plan Se Performance Tak')+steps(),'alt')+cta()
    build('/services/','Digital Marketing Services | Digital Shivv','SEO, social media marketing, website development, content marketing and digital marketing strategy from Digital Shivv.',b,[('Home','/'),('Services',None)])
    for s in SV:
        if s['slug']=='seo' or has_page(s['slug']):continue   # built by p_seo() / p_svcpage()
        d=dict(intro="Placeholder: introduction for %s. Final content will be written and approved separately."%s['name'],features=["Key feature placeholder %d"%i for i in (1,2,3,4)],benefits=["Benefit placeholder %d"%i for i in (1,2,3)],faqs=[{"q":"Frequently asked question placeholder %d?"%i,"a":"Answer placeholder. The approved answer will be added here."} for i in (1,2)]);d.update(s)
        oth=''.join('<a class="chip" href="/services/%s/">%s</a>'%(o['slug'],E(o['name'])) for o in SV if o is not s)
        b=hero('Service',d['name'],d['short'],'v-grid')
        b+=sec('<div class="split"><div class="reveal"><span class="eyebrow">Overview</span><h2>%s</h2><p>%s</p><a class="btn btn-primary" href="/contact/">Get Free Consultation</a></div><div class="svc-visual reveal">%s</div></div>'%(E(d['name']),E(d['intro']),svcvis(d)),'alt')
        b+=sec('<div class="split"><div class="reveal"><h2>Key Features</h2>%s</div><div class="reveal"><h2>Benefits</h2>%s</div></div>'%(ticks(d['features']),ticks(d['benefits'])))
        b+=sec(head2('Our Process','How We Work')+steps(),'alt')+sec(head2('FAQs','Questions About This Service')+faqs(d['faqs']))
        b+=sec('<div class="reveal"><h2 style="margin-bottom:18px">Explore Other Services</h2><div class="chips">%s</div></div>'%oth,'alt')+cta()
        build('/services/%s/'%s['slug'],d.get('seo_title',d['name']+' | Digital Shivv'),d.get('seo_description',d['short']),b,[('Home','/'),('Services','/services/'),(d['name'],None)],[{"@context":"https://schema.org","@type":"Service","name":d['name'],"description":d['short'],"provider":{"@type":"Organization","name":"Digital Shivv","url":SITE+"/"}}])
def p_work():
    feat=[pdef(p) for p in PL if p.get('featured')][:2]
    fr=''.join('<article class="card feat reveal"><div class="thumb">%s</div><div><span class="tag">%s</span><h3>%s</h3><p>%s</p><a class="btn btn-primary" href="/portfolio/%s/">View Project</a></div></article>'%(media(p.get('image'),p['name'],'Sample placeholder - not a real project',p['category']),E(p['category']),E(p['name']),E(p['desc']),p['slug']) for p in feat)
    hl=''.join(('<article class="card reveal"><span class="tag">%s</span><h3>%s</h3><p><b>Challenge:</b> %s</p><p><b>Strategy:</b> %s</p><p><b>%s:</b> %s</p></article>'%(E(p['category']),E(p['name']),E(p['challenge']),E(p['strategy']),E(p.get('results_title','Result')),E(p['results'][0]))) if not p.get('placeholder') else ('<article class="card reveal"><span class="tag">%s</span><h3>%s</h3><p><b>Challenge:</b> placeholder.</p><p><b>Strategy:</b> placeholder.</p><p><b>Result:</b> placeholder (real results only).</p></article>'%(E(p['category']),E(p['name']))) for p in PL[:3])
    b=hero('Our Portfolio','Ideas Se Impact Tak, Explore Our Digital Work.','A look at the SEO, digital marketing and website work by Digital Shivv. Projects labeled as samples are placeholders until more real work is added.','v-grid')
    b+=sec('<div class="note-box reveal"><b>Note:</b> projects labeled as samples are placeholders, not real clients or results.</div>'+(head2('Featured Projects','Featured Work')+'<div class="grid">%s</div>'%fr if feat else ''),'')
    b+='<div data-scope>'+sec(head2('All Projects','Browse by Category')+chips('Project categories',PC,'All Projects')+'<div class="grid g3">%s</div><p data-empty hidden class="empty">No projects in this category yet.</p>'%''.join(pcard(pdef(p)) for p in PL),'alt','projects')+'</div>'
    b+=sec(head2('Case Study Highlights','Challenge, Strategy, Result')+'<div class="grid g3">%s</div>'%hl)+sec(head2('Our Creative Process','From Idea To Impact')+steps(),'alt')+cta('Have A Project In Mind?','Share your goals and let us plan the right digital direction.')
    build('/portfolio/','Our Portfolio | Digital Marketing & SEO Work | Digital Shivv','Explore the digital marketing, SEO and website projects by Digital Shivv.',b,[('Home','/'),('Our Portfolio',None)])
    for p0 in PL:
        p=pdef(p0);rel=''.join(pcard(pdef(x)) for x in ([y for y in PL if y['slug']!=p['slug'] and y['category']==p['category']][:3] or [y for y in PL if y['slug']!=p['slug']][:3]))
        g=p['gallery'] or [None]*3;gal=''.join('<div class="thumb reveal">%s</div>'%media(i,p['name']+' gallery','Gallery image placeholder',p['category'],n) for n,i in enumerate(g))
        b=hero(p['category'],p['name'],p['desc'],'v-split')
        b+=sec('<div class="post"><div class="prose reveal"><h2>Project Overview</h2><p>%s</p><h2>Business Challenge</h2><p>%s</p><h2>Strategy</h2><p>%s</p><h2>Work Delivered</h2>%s<h2>%s</h2>%s</div><aside class="card reveal"><h3>Project Facts</h3><ul class="facts"><li><span>Client</span><b>%s</b></li><li><span>Industry</span><b>%s</b></li><li><span>Category</span><b>%s</b></li></ul>%s</aside></div>'%(E(p['overview']),E(p['challenge']),E(p['strategy']),ticks(p['delivered']),E(p.get('results_title','Results')),ticks(p['results']),E(p['client']),E(p['industry']),E(p['category']),('<a class="btn btn-primary" style="margin-top:18px;width:100%%;text-align:center" href="%s" target="_blank" rel="noopener">%s</a>'%(E(p['file']),E(p.get('file_label','Download Report (PDF)')))) if p.get('file') else ''),'')
        b+=sec(head2('Gallery','Project Gallery')+'<div class="grid g3">%s</div>'%gal,'alt')+sec(head2('Related Projects','More Work')+'<div class="grid g3">%s</div>'%rel)+cta()
        sch=[] if p.get('noindex') else [{"@context":"https://schema.org","@type":"CreativeWork","name":p['name'],"description":p['desc'],"creator":{"@type":"Organization","name":"Digital Shivv"}}]
        build('/portfolio/%s/'%p['slug'],p.get('seo_title',p['name']+' | Our Portfolio | Digital Shivv'),p.get('seo_description',p['desc']),b,[('Home','/'),('Our Portfolio','/portfolio/'),(p['name'],None)],sch,bool(p.get('noindex')))
def p_blog():
    f=bdef(next((p for p in POSTS if p.get('featured')),POSTS[0]))
    pop=''.join('<a class="card cat reveal" href="/blog/?cat=%s"><h3>%s</h3><p>%d article(s)</p></a>'%(E(c).replace(' ','+'),E(c),sum(1 for p in POSTS if p['category']==c)) for c in BC)
    b=hero('Blog','Digital Knowledge, Smart Soch, Better Growth.','Practical guides and ideas on SEO, digital marketing, website development and online growth, written for business owners in Delhi and beyond.','v-center','<input class="search" type="search" data-search placeholder="Search articles..." aria-label="Search articles">')
    b=b.replace('<section class="page-hero','<div data-scope><section class="page-hero',1)
    P_=lambda t:'<p>%s</p>'%t
    about_blog=sec('<div class="reveal prose-in" style="max-width:860px;margin:auto"><span class="eyebrow">About The Blog</span><h2>What You Will Find On The Digital Shivv Blog</h2>'
      +P_('The Digital Shivv blog is where we explain digital marketing in plain language. Digital Shivv is a Delhi-based digital marketing brand, and the articles here are meant to help business owners, founders and marketing teams understand how their online presence works and what they can do to improve it, without needing a technical background.')
      +P_('Our guides cover the areas we work in every day: <a href="/services/seo/">search engine optimization</a>, <a href="/services/digital-marketing/">digital marketing strategy</a>, <a href="/services/social-media-marketing/">social media marketing</a>, <a href="/services/website-development/">website development</a> and <a href="/services/content-marketing/">content marketing</a>. Each topic is approached from a business point of view, so the focus stays on practical steps and realistic expectations rather than shortcuts or guaranteed results.')
      +P_('You can browse by category, use the search box at the top of this page, or start with the featured article below. If you would rather talk through your own situation, you are welcome to <a href="/contact/">contact our team</a> for a free consultation.')
      +'</div>','alt')
    tp=[('SEO','How search engines find, understand and rank websites, and the technical, on-page and content work that supports visibility on Google.'),
        ('Digital Marketing','How to connect your business goals with the right channels, so each marketing activity has a clear purpose.'),
        ('Social Media Marketing','Building a consistent brand presence and community on the platforms your customers already use.'),
        ('Website Development','What makes a website fast, mobile-friendly and easy to use, and how it supports both visitors and search engines.'),
        ('Content Marketing','Creating useful, search-friendly content that builds trust and answers the questions your audience is asking.'),
        ('Business Growth','Bringing strategy, content and technology together so your online presence supports real business growth.')]
    topics=sec(head2('Topics We Cover','Guides For Every Stage Of Online Growth','Whether you are launching a new website or improving an existing one, these are the subjects you can expect to read about.')+'<div class="grid g3">%s</div>'%''.join('<article class="card reveal"><h3>%s</h3><p>%s</p></article>'%(E(t),E(d)) for t,d in tp))
    who=sec('<div class="split"><div class="reveal"><span class="eyebrow">Who It Is For</span><h2>Written For People Growing A Business Online</h2><p>Our articles are written for anyone who wants clearer answers about digital marketing. You do not need prior experience to follow them.</p><a class="btn btn-primary" href="/services/">Explore Our Services</a></div><div class="reveal"><ul class="ticks"><li>Business owners planning their first website or marketing campaign</li><li>Founders who want to understand SEO before hiring help</li><li>Marketing teams looking for practical ideas to improve results</li><li>Anyone comparing digital marketing options for their business</li></ul></div></div>','alt')
    b+=about_blog+topics
    b+=sec(head2('Featured Article','Start Here')+'<article class="card feat reveal"><a class="thumb" href="/blog/%s/" tabindex="-1" aria-hidden="true">%s</a><div><span class="tag">%s</span><h3><a href="/blog/%s/">%s</a></h3><p>%s</p><a class="btn btn-primary" href="/blog/%s/">Read Article</a></div></article>'%(f['slug'],media(f['image'],f['title'],'Featured image placeholder',f['category']),E(f['category']),f['slug'],E(f['title']),E(f['excerpt']),f['slug']))
    b+=sec(head2('Latest Articles','Fresh From The Blog')+chips('Blog categories',BC,'All')+'<div class="grid g3">%s</div><p data-empty hidden class="empty">No articles found.</p>'%''.join(bcard(p) for p in POSTS),'alt','latest')+'</div>'
    b+=sec(head2('Popular Categories','Browse Topics')+'<div class="grid g4">%s</div>'%pop)
    b+=who
    b+=sec('<div class="card reveal newsletter"><h2>Newsletter</h2><p>UI placeholder: connect this form to your email tool later.</p><form class="news" name="newsletter" method="POST" data-netlify="true"><input type="hidden" name="form-name" value="newsletter"><input type="email" name="email" placeholder="Your email" aria-label="Email" required><button class="btn btn-primary" type="submit">Subscribe</button></form></div>','alt')+cta()
    build('/blog/','Digital Marketing Blog | Digital Shivv','Guides and ideas on SEO, social media, website development, content marketing and business growth from Digital Shivv.',b,[('Home','/'),('Blog',None)],[{"@context":"https://schema.org","@type":"Blog","name":"Digital Shivv Blog","url":SITE+"/blog/"}])
def p_post(p0):
    p=bdef(p0);toc=[]
    def r(m):
        t=re.sub('<.*?>','',m.group(2));i=re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-');toc.append((m.group(1),t,i));return '<h%s id="%s">%s</h%s>'%(m.group(1),i,m.group(2),m.group(1))
    body=re.sub(r'<h([23])[^>]*>(.*?)</h\1>',r,p['body'],flags=re.S);url=SITE+'/blog/%s/'%p['slug'];q=E(url)
    rel=[x for x in POSTS if x['slug']!=p['slug']];rel=([x for x in rel if x['category']==p['category']]+[x for x in rel if x['category']!=p['category']])[:3]
    sh=''.join('<a class="chip" href="%s" target="_blank" rel="noopener">%s</a>'%(u,n) for n,u in [('X','https://twitter.com/intent/tweet?url='+q),('LinkedIn','https://www.linkedin.com/sharing/share-offsite/?url='+q),('Facebook','https://www.facebook.com/sharer/sharer.php?u='+q),('WhatsApp','https://wa.me/?text='+q)])
    meta='<div class="meta"><span>By %s</span><span>Published: %s</span><span>Updated: %s</span><span>%s</span></div>'%(E(p['author']),E(p['date'] or 'date placeholder'),E(p['updated'] or 'date placeholder'),E(p['read'] or 'Reading time placeholder'))
    b=hero(p['category'],p['title'],p['intro'],'v-dots',meta)
    tl=''.join('<a class="l%s" href="#%s">%s</a>'%(l,i,E(t)) for l,t,i in toc)
    b+=sec('<div class="thumb feat-img reveal">%s</div><div class="post"><article class="prose">%s<div class="share"><b>Share:</b> %s</div><div class="card author"><div class="avatar"></div><div><h3>%s</h3><p>Author bio placeholder.</p></div></div></article><aside class="toc card"><h3>Table of Contents</h3>%s</aside></div>'%(media(p['image'],p['title'],'Featured image placeholder',p['category']),body,sh,E(p['author']),tl))
    b+=sec(head2('Related Articles','Keep Reading')+'<div class="grid g3">%s</div>'%''.join(bcard(x) for x in rel),'alt')+cta()
    img={"image":SITE+p['image']} if p['image'] else {}
    sch=[] if p.get('noindex') else [dict({"@context":"https://schema.org","@type":"BlogPosting","headline":p['title'],"author":{"@type":"Person","name":p['author']},"datePublished":p['date'],"dateModified":p['updated'] or p['date'],"mainEntityOfPage":url,"publisher":{"@type":"Organization","name":"Digital Shivv"}},**img)]
    b=b.replace('<p>Author bio placeholder.</p>','<p>%s</p>'%E(p['bio']) if p.get('bio') else '')
    build('/blog/%s/'%p['slug'],p.get('seo_title',p['title']+' | Digital Shivv'),p.get('seo_description',p['excerpt']),b,[('Home','/'),('Blog','/blog/'),(p['title'],None)],sch,bool(p.get('noindex')),img=p['image'] or '/assets/images/logo.png')
def p_contact():
    svc=['SEO','Social Media Marketing','Website Design & Development','Content Marketing','Digital Marketing Strategy','Multiple Services','Not Sure Yet']
    goals=['Get more leads','Increase website traffic','Improve Google rankings','Build an online presence','Create a new website','Grow my business online']
    so=''.join('<option>%s</option>'%E(x) for x in svc);go=''.join('<option>%s</option>'%E(x) for x in goals)
    wa='<div class="wa-banner reveal"><div class="wa-ico" aria-hidden="true">'+li('message-circle')+'</div><div class="wa-txt"><h2>Prefer WhatsApp? Chat With Us Directly</h2><p>Connect with our team for a quick conversation.</p></div><a class="wa-btn" href="https://wa.me/919354147191" target="_blank" rel="noopener">Chat on WhatsApp</a></div>'
    form=('<form class="cf card reveal" id="contactForm" action="/.netlify/functions/contact" method="POST" novalidate><h2>Send Us a Message</h2>'
     '<p class="cf-err" id="cfErr" role="alert" hidden></p>'
     '<p class="cf-hp" aria-hidden="true"><label>Leave this empty <input name="company_website" tabindex="-1" autocomplete="off"></label></p>'
     '<input type="hidden" name="ts" id="cfTs"><input type="hidden" name="lead_id" id="cfId">'
     '<div class="cf-grid">'
     '<div class="cf-f"><label for="cf-name">Full Name <b>*</b></label><input id="cf-name" name="name" required maxlength="100" autocomplete="name"></div>'
     '<div class="cf-f"><label for="cf-email">Email Address <b>*</b></label><input id="cf-email" type="email" name="email" required maxlength="150" autocomplete="email"></div>'
     '<div class="cf-f"><label for="cf-phone">Phone Number <b>*</b></label><input id="cf-phone" type="tel" name="phone" required maxlength="20" autocomplete="tel" inputmode="tel"></div>'
     '<div class="cf-f"><label for="cf-url">Website URL <span>(optional)</span></label><input id="cf-url" type="url" name="website" maxlength="200" placeholder="https://" autocomplete="url"></div>'
     '<div class="cf-f"><label for="cf-service">Select Service <b>*</b></label><select id="cf-service" name="service" required><option value="">Select a service</option>%s</select></div>'
     '<div class="cf-f"><label for="cf-goal">Main Business Goal</label><select id="cf-goal" name="goal"><option value="">Select your main goal</option>%s</select></div>'
     '<div class="cf-f cf-full"><label for="cf-msg">Project Details <b>*</b></label><textarea id="cf-msg" name="message" rows="5" required maxlength="3000"></textarea></div>'
     '</div><button class="btn btn-primary cf-submit" type="submit" id="cfBtn">Get Free Consultation</button></form>')%(so,go)
    b=('<section class="page-hero cf-hero"><div class="container hero-text">@@CRUMBS@@<h1>Let\'s Grow Your Business Together</h1><p>Tell us about your project. We reply within 24 hours.</p></div></section>'
       +sec('<div class="cf-wrap">'+wa+form+'</div>','cf-sec')
       +sec('<div class="reveal prose-in" style="max-width:860px;margin:auto"><span class="eyebrow">Get In Touch</span><h2>How Digital Shivv Can Help You</h2>'
         '<p>Digital Shivv is a Delhi-based digital marketing brand that helps businesses strengthen their online presence. You can contact us when you are starting a project, when something on your website or marketing is not working as expected, or when you simply want an honest opinion on what to do next. The first conversation is a free consultation, so there is no pressure to commit to anything.</p>'
         '<p>Use the form above to describe your project, or chat with us directly on WhatsApp if you prefer a quicker conversation. The more you tell us about your business, your website and your goals, the more useful our first reply can be.</p></div>','alt')
       +sec(head2('What You Can Ask Us About','Services And Enquiries We Support')+'<div class="grid g3">'
         '<article class="card reveal"><h3><a href="/services/seo/">SEO</a></h3><p>Improving your visibility on Google through technical fixes, on-page work and useful content.</p></article>'
         '<article class="card reveal"><h3><a href="/services/social-media-marketing/">Social Media Marketing</a></h3><p>Building a consistent brand presence and an engaged community on the platforms your customers use.</p></article>'
         '<article class="card reveal"><h3><a href="/services/website-development/">Website Design &amp; Development</a></h3><p>Fast, mobile-friendly websites that make a strong first impression and are easy to use.</p></article>'
         '<article class="card reveal"><h3><a href="/services/content-marketing/">Content Marketing</a></h3><p>Search-friendly content that builds trust and keeps your audience coming back.</p></article>'
         '<article class="card reveal"><h3><a href="/services/digital-marketing/">Digital Marketing Strategy</a></h3><p>A clear roadmap that connects your business goals with the right channels and actions.</p></article>'
         '<article class="card reveal"><h3>Not Sure Yet?</h3><p>If you are unsure which service fits, choose "Not Sure Yet" in the form and describe your goal. We will suggest a sensible starting point.</p></article>'
         '</div>')
       +sec(head2('After You Contact Us','What To Expect')+'<div class="steps">'
         '<div class="step reveal"><div class="num">1</div><h3>You Send Your Details</h3><p>Fill in the form with your contact details, the service you are interested in and a short description of your project. A website link is optional but helpful.</p></div>'
         '<div class="step reveal"><div class="num">2</div><h3>Our Team Reviews It</h3><p>Your enquiry reaches our team by email and WhatsApp, and we read through your goals and website, if you shared one.</p></div>'
         '<div class="step reveal"><div class="num">3</div><h3>We Reply Within 24 Hours</h3><p>We get back to you with questions or a suggested next step, and the free consultation helps us understand what your business needs.</p></div>'
         '</div>','alt')
       +sec(head2('Before You Write','Tips For A Useful First Message')+'<div class="split"><div class="reveal"><ul class="ticks"><li>Tell us what your business does and who your customers are</li><li>Share your website address if you already have one</li><li>Mention your main goal, such as more leads, more traffic or a new website</li><li>Describe any timeline or specific problem you want solved</li></ul></div><div class="reveal"><p>You do not need a detailed brief or technical language. If you are not sure how to describe what you need, write it in your own words and we will ask the right follow-up questions. You can also read our <a href="/blog/">blog</a> or browse our <a href="/services/">services</a> first to see how we work.</p></div></div>'))
    build('/contact/','Contact Digital Shivv | Free Consultation','Contact Digital Shivv for a free consultation about SEO, social media, websites, content and digital marketing strategy.',b,[('Home','/'),('Contact Us',None)])
def p_thanks():
    b=('<section class="page-hero cf-hero v-center"><div class="container hero-text ty">'
       '<div class="ty-ico" aria-hidden="true">'+li('check-circle')+'</div><h1>Thank You for Contacting Us!</h1>'
       '<p>We\'ve received your enquiry. Our team will get in touch with you shortly.</p>'
       '<div class="cta-row"><a class="btn btn-primary" href="/">Back to Home</a><a class="btn btn-ghost" href="https://wa.me/919354147191" target="_blank" rel="noopener">Chat on WhatsApp</a></div></div></section>')
    build('/thank-you/','Thank You | Digital Shivv','Thank you for contacting Digital Shivv.',b,None,(),True)
def p_seo():
    IL='/assets/images/illustrations/'
    stg=lambda f,alt,w,h,hi=False:'<div class="stage"><img src="%s%s" alt="%s" width="%d" height="%d" decoding="async"%s></div>'%(IL,f,E(alt),w,h,' fetchpriority="high"' if hi else ' loading="lazy"')
    L=lambda u,t:'<a href="%s">%s</a>'%(u,t)
    P=lambda t:'<p>%s</p>'%t
    hero_s=('<section class="page-hero ab-hero"><div class="container"><div class="hero-text">@@CRUMBS@@<span class="eyebrow">SEARCH ENGINE OPTIMIZATION</span>'
      '<h1>SEO Company in Delhi That Helps Your Business Grow <span class="grad-text">Organically</span></h1>'
      '<h2 class="hero-sub">Looking for SEO Services in Delhi to Improve Your Website\'s Google Visibility?</h2>'
      '<p>Most customers begin with a search. SEO helps your website appear when people look for what you offer, so you attract relevant visitors from Google without depending only on paid ads. Digital Shivv, a Delhi-based digital marketing agency founded by Shiv Kumar, works on technical foundations, useful content and local visibility to turn organic search visits into genuine business enquiries.</p>'
      '<div class="cta-row"><a class="btn btn-primary" href="/contact/">Discuss Your SEO Goals</a></div></div>'
      '<div class="ab-hero-vis">'+stg('seo-hero.webp','SEO illustration: Google search bar and magnifying glass in front of India Gate in Delhi, with a laptop showing a growing plant and rising growth chart',1200,800,True)+'</div></div></section>')
    intro=sec('<div class="seo-split"><div class="reveal prose-in"><span class="eyebrow">Introduction</span><h2>SEO Services in Delhi Designed Around Your Business Goals</h2>'
      +P('SEO, or search engine optimization, is the work of making your website easier for search engines to understand and easier for people to use, so it can appear when potential customers search for what you offer. When someone in Delhi looks for a service, a product or a nearby business, search engines show the websites they consider relevant, useful and technically sound.')
      +P('That is why organic visibility matters. People who find you through search are already looking for a solution, so they are more likely to be relevant to your business. Unlike paid ads, which stop when the budget stops, a well-optimized website keeps building value over time.')
      +P('Effective SEO is never just one task. It needs a technically healthy website, content that answers real search intent and a clear strategy that connects both to your business goals. As an SEO company in Delhi, Digital Shivv plans each project around your website, audience and competition, and works alongside '+L('/services/website-development/','website development')+' and '+L('/services/content-marketing/','content marketing')+' so every improvement fits together.')
      +P('Done consistently, SEO supports long-term business growth through steadier, more relevant visitors and more enquiries. It does not work overnight, and no honest provider can promise a fixed ranking. What we can do is build the right foundations and keep improving them.')
      +'</div><div class="reveal">'+stg('seo-goals.webp','SEO illustration: a target with an arrow in the centre surrounded by leads, traffic, goals and rankings cards above the Delhi skyline',1200,800)+'</div></div>','alt')
    prob=[('Low visibility in Google search results','If your pages do not appear for the searches your customers make, they never get the chance to choose you. SEO works on the factors that decide whether search engines show your website.','search'),
     ('Difficulty reaching potential customers','Customers often start with a search, not a brand name. Without optimized pages for your services, it is hard to reach them at that moment.','people'),
     ('Heavy dependence on paid advertising','Relying only on ads means your visibility disappears when spending stops. Organic search adds a source of visitors that builds over time.','megaphone'),
     ('Competitors appearing above your website','When competitors rank for the searches that matter to you, they get the clicks. A competitor review shows what they do well and where you can improve.','target'),
     ('Website traffic not generating enquiries','Visitors alone are not the goal. Pages that do not match search intent or lack a clear next step attract visits but few enquiries.','mail'),
     ('Technical website issues affecting search performance','Crawl errors, slow pages, broken links, duplicate content or poor mobile usability can hold good content back from performing.','browser')]
    helps=['Better visibility for searches relevant to your services','More relevant visitors instead of generic traffic','A website that is faster and easier to use','Content that answers questions your customers actually ask','A stronger base that supports your other marketing activities']
    why=sec(head2('Why SEO Matters','Why Does Your Business Need SEO?')+'<div class="grid g3">%s</div>'%''.join('<article class="card reveal">%s<h3>%s</h3><p>%s</p></article>'%(ic(i),E(t),E(d)) for t,d,i in prob)
      +'<div class="seo-help reveal"><h3>How SEO Helps Your Business</h3>'+P('A practical SEO plan helps search engines find and understand your pages, helps the right visitors reach the right page, and makes it easier for them to contact you.')+ticks(helps)+P('Results depend on your website, your competition and the work involved, so we never promise specific rankings.')+'</div>')
    svcs=[('Technical SEO','browser','We review how search engines crawl and index your website, then fix what gets in the way: site structure, technical errors, redirects, sitemaps, mobile usability and page performance.','Helps search engines access and understand your important pages.'),
     ('On-Page SEO','document','We optimize title tags, meta descriptions, headings, content and internal links so each page matches what people are searching for.','Makes every page clearer to visitors and to search engines.'),
     ('Off-Page SEO','share','We look for relevant backlink opportunities, brand mentions and other ethical ways to build your website\'s authority, and we avoid low-quality link schemes.','Builds trust signals beyond your own website.'),
     ('Local SEO','target','We target location-based keywords, optimize your Google Business Profile and improve your visibility in local searches for the areas you serve.','Helps nearby customers find your business.'),
     ('Keyword Research','search','We find the terms your customers use, study search intent and map keywords to the right pages, which also reveals content opportunities.','Focuses effort on searches that matter to your business.'),
     ('Website SEO Audit','bars','A technical, on-page and content review that lists the issues holding your website back and the improvements to prioritize first.','Gives you a clear, prioritized action plan.'),
     ('E-commerce SEO','cart','We optimize product pages, category structure, internal linking and the technical setup of your store so shoppers can discover your products through search.','Supports product discovery through organic search.'),
     ('Content Optimization','strategy','We improve existing content and plan new, useful pages around the questions your audience is searching for.','Turns your content into a steady source of relevant visitors.')]
    svc=sec(head2('What We Offer','Our SEO Services in Delhi','Every website needs a different mix of work. We start with what your site needs most.')+'<div class="seo-svc">%s</div>'%''.join('<article class="card reveal">%s<h3>%s</h3><p>%s</p><p class="benefit">%s</p></article>'%(ic(i),E(t),E(d),E(b)) for t,i,d,b in svcs),'alt','seo-services')
    steps_=[('Website Analysis','We review your website\'s technical health, existing content and current search presence.'),('Keyword Research','We identify what your customers search for and the intent behind those searches.'),('SEO Strategy and Planning','We turn the findings into a prioritized plan for pages, keywords and fixes.'),('On-Page and Technical Optimization','We implement improvements to page elements, site structure and technical setup.'),('Content and Authority Development','We improve and create useful content and pursue relevant, ethical authority-building opportunities.'),('Performance Review and Improvements','We track organic clicks, impressions, search queries and enquiries, then refine the plan.')]
    proc=sec(head2('How We Work','Our SEO Process: From Website Analysis to Continuous Improvement')+'<div class="steps steps6">%s</div>'%''.join('<div class="step reveal"><div class="num">%d</div>%s<h3>%s</h3><p>%s</p></div>'%(i+1,stpi(i,t),E(t),E(d)) for i,(t,d) in enumerate(steps_)))
    loc=['Google Business Profile optimization','Local keyword research for the areas and services you target','Consistent business information (name, address and phone) across your website and listings','Location-specific landing pages where they are useful','Local content optimization across your website','Other relevant improvements, such as local citations and guidance on managing reviews']
    local=sec('<div class="seo-split"><div class="reveal">'+stg('seo-local-map.webp','Local SEO illustration: city map with location pins on local businesses, Near Me search cards, a star-rating magnifier and a growth chart',1200,800)+'</div><div class="reveal prose-in"><span class="eyebrow">Local SEO</span><h2>Local SEO Services for Businesses in Delhi</h2>'
      +P('When people search for a service with a Delhi location or "near me", search engines favour businesses that look relevant, nearby and trustworthy. Local SEO prepares your business and website for those searches, which can help customers in your area find and contact you.')+ticks(loc)
      +P('Local results depend on competition, location and many other factors, so we do not promise a specific Google Maps position.')+'</div></div>','alt','local-seo')
    inds=[('Startups','rocket','New websites need a clear structure and the right keywords early, so search visibility can grow with the business.'),('Small and Medium-Sized Businesses','buildings','Priorities are set around the services and locations that actually bring in enquiries.'),('Retail and Local Businesses','store','Local visibility, accurate business details and clear service pages matter most.'),('Educational Institutions','cap','Course and admission searches need clear, up-to-date information pages.'),('Healthcare Businesses','medkit','Content must be accurate, responsible and easy to understand, alongside strong local information.'),('Real Estate Companies','house','Location and property searches call for well-structured area and project pages.'),('E-commerce Brands','cart','Product and category pages, site structure and technical performance decide how products are found.'),('B2B and Professional Services','people','Longer decision cycles need content that explains your services and builds credibility.')]
    ind=sec(head2('Industries','SEO Solutions for Different Industries','Search behaviour and competition differ from one industry to another, so the SEO plan changes with them.')+'<div class="grid g4">%s</div>'%''.join('<article class="card reveal">%s<h3>%s</h3><p>%s</p></article>'%(ic(i),E(t),E(d)) for t,i,d in inds))
    wy=[('Business-focused SEO planning','Priorities follow your services, audience and enquiry goals, not a fixed checklist.'),('Website-specific SEO recommendations','Advice is based on your own site audit and competitors, not generic templates.'),('Technical and content optimization','We handle the technical foundation and the content that depends on it.'),('Local search understanding','Delhi-focused keywords and local visibility are part of the plan where relevant.'),('Clear communication','You know what is being changed on your website and why.'),('Long-term organic growth approach','We build foundations that keep working instead of chasing quick tricks.'),('Focus on relevant traffic and enquiries','We look at relevant visitors and enquiries, not traffic numbers alone.')]
    wsec=sec(head2('Why Digital Shivv','Why Choose Digital Shivv for SEO Services in Delhi?')+'<div class="seo-split"><div class="reveal">'+stg('seo-why.webp','SEO illustration: steps of SEO blocks leading to a number one podium, with a laptop showing analytics, a checklist and a security shield',1200,800)+'</div><div class="card reveal why-rows">%s</div></div>'%''.join('<div class="row"><h3>%s</h3><p>%s</p></div>'%(E(t),E(d)) for t,d in wy)
      +'<p class="seo-note reveal">Digital Shivv is a Delhi-based digital marketing agency founded by Shiv Kumar. Read more '+L('/about/','about Digital Shivv')+', or explore how SEO works with our '+L('/services/digital-marketing/','digital marketing strategy')+' and '+L('/services/social-media-marketing/','social media marketing')+' services.</p>','alt')
    faq=[('What does an SEO company in Delhi do?','An SEO company helps your website appear in organic Google results for searches relevant to your business. The work includes auditing your website, researching keywords, fixing technical issues, optimizing pages, improving content, building authority and tracking performance. A Delhi-based company can also focus on local search for customers in your area.'),
     ('How long does SEO take to show results?','SEO is gradual. Some fixes, such as technical issues, can have an effect sooner, while meaningful growth in organic traffic usually takes several months of consistent work. The timeline depends on your website\'s condition, your competition and the scope of work, and nobody can honestly guarantee a specific timeframe.'),
     ('What is included in professional SEO services?','Professional SEO usually includes a website audit, keyword research, technical fixes, on-page optimization, content improvements, off-page work and reporting. The exact scope depends on your website and goals, and it is agreed before work begins.'),
     ('What is the difference between On-Page SEO and Off-Page SEO?','On-page SEO covers what you control on your website: content, title tags, headings, internal links and page structure. Off-page SEO covers signals from outside your website, such as relevant backlinks and brand mentions. Both work together.'),
     ('Why is Technical SEO important?','If search engines cannot crawl, understand or load your pages properly, even good content may not perform. Technical SEO covers indexing, site structure, redirects, page speed and mobile usability so your pages can be found and used.'),
     ('Can SEO help a small business?','Yes. A small business can target specific services and local searches and reach customers who are already looking for them. Results still depend on competition and consistent effort, but SEO does not require a large website to be useful.'),
     ('What is Local SEO?','Local SEO improves your visibility in location-based searches, such as a service in Delhi or "near me". It includes Google Business Profile optimization, local keywords, consistent business information and location-relevant website content.'),
     ('How much do SEO services cost in Delhi?','The cost depends on your website\'s size and condition, your competition, the keywords you want to target and the scope of work. We do not publish fixed prices. After reviewing your website and goals, we can suggest a suitable plan and quote.'),
     ('Do you provide monthly SEO services?','Yes. SEO is ongoing work, so monthly SEO support covering optimization, content, authority building and reporting is available. If you only need a one-time review, a Website SEO Audit is also possible. The scope is agreed in advance.'),
     ('Can you improve the SEO of an existing website?','Yes. We start with an audit of your current website, then prioritize fixes and improvements. In many cases an existing website can be improved step by step without being rebuilt.')]
    faqs_=sec(head2('FAQs','Frequently Asked Questions About SEO Services')+'<div class="faq">%s</div>'%''.join('<details class="reveal"%s><summary>%s</summary><p>%s</p></details>'%(' open' if i==0 else '',E(q),E(a)) for i,(q,a) in enumerate(faq)),'')
    fin='<section class="final">'+ART+'<div class="container reveal"><h2>Ready to Improve Your Website\'s Search Visibility?</h2><p>Let\'s discuss your website, business goals and the SEO improvements that can help you reach the right audience.</p><a class="btn btn-primary" href="/contact/">Discuss Your SEO Goals</a></div></section>'
    sch=[{"@context":"https://schema.org","@type":"Service","name":"SEO Services in Delhi","serviceType":"Search engine optimization","description":"Technical SEO, on-page SEO, off-page SEO and local SEO services for businesses in Delhi.","url":SITE+"/services/seo/","areaServed":{"@type":"City","name":"Delhi"},"provider":{"@type":"Organization","name":"Digital Shivv","url":SITE+"/","address":{"@type":"PostalAddress","addressLocality":"Delhi","addressCountry":"IN"}}},
         {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}]
    build('/services/seo/','SEO Company in Delhi | SEO Services | Digital Shivv',"Looking for an SEO company in Delhi? Digital Shivv offers technical SEO, on-page SEO, off-page SEO and local SEO services to improve your website's organic visibility.",hero_s+intro+why+svc+proc+local+ind+wsec+faqs_+fin,[('Home','/'),('Services','/services/'),('SEO Services',None)],sch,img=IL+'seo-og.jpg')

# ---------------------------------------------------------------------------
# Data-driven service pages (Social Media, Website, Content, Digital Marketing Strategy).
# Content lives in content/services/<slug>.json; layout reuses the SEO page components.
# ---------------------------------------------------------------------------
import re
IL='/assets/images/illustrations/'
SPAGE={ # slug: (hero svg, intro scene, og image)
 'social-media-marketing':('social-hero.webp','social-intro.webp','social-og.jpg'),
 'website-development':('website-hero.webp','website-intro.webp','website-og.jpg'),
 'content-marketing':('content-hero.webp','content-intro.webp','content-og.jpg'),
 'digital-marketing':('strategy-hero.webp','strategy-intro.webp','strategy-og.jpg')}
def has_page(slug):return os.path.exists(os.path.join(R,'content/services/%s.json'%slug))
def numsplit(t):
    m=re.match(r'^((?:Step\s+\d+\s*[\u2013-]\s*)|(?:Q?\d+\.\s*))(.*)$',t);return (m.group(1).strip(),m.group(2)) if m else ('',t)
def ttl(t,tag='h3'):
    p,r=numsplit(t);return '<%s>%s%s</%s>'%(tag,'<span class="sr-only">%s </span>'%E(p) if p else '',E(r),tag)
def stage(f,alt,w,h,hi=False):return '<div class="stage"><img src="%s%s" alt="%s" width="%d" height="%d" decoding="async"%s></div>'%(IL,f,E(alt),w,h,' fetchpriority="high"' if hi else ' loading="lazy"')
def lead(t):return '<p class="svc-lead reveal">%s</p>'%E(t)
def n5(items):return ' n5' if len(items)==5 else ''
def cards(items,icons,cols='g3'):
    return '<div class="grid %s%s">%s</div>'%(cols,n5(items),''.join('<article class="card reveal">%s%s<p>%s</p></article>'%(ic(icons[i]),ttl(t),E(d)) for i,(t,d) in enumerate(items)))
def rows(items):return '<div class="card reveal reveal-r why-rows">%s</div>'%''.join('<div class="row">%s<p>%s</p></div>'%(ttl(t),E(d)) for t,d in items)
def p_svcpage(slug):
    c=J('content/services/%s.json'%slug);d=next(x for x in SV if x['slug']==slug);hero_f,scene_f,og=SPAGE[slug]
    ctas='<a class="btn btn-primary" href="/contact/">%s</a><a class="btn btn-ghost" href="%s">%s</a>'%(E(c['cta']),c['cta2_href'],E(c['cta2']))
    h1=E(c['h1']).replace(E(c['h1_accent']),'<span class="grad-text">%s</span>'%E(c['h1_accent']))
    b='<section class="page-hero ab-hero svc-hero"><div class="container"><div class="hero-text">@@CRUMBS@@<span class="eyebrow">%s</span><h1>%s</h1>%s<div class="cta-row">%s</div></div><div class="ab-hero-vis">%s</div></div></section>'%(E(c['eyebrow']),h1,''.join('<p>%s</p>'%E(x) for x in c['hero_paras']),ctas,stage(hero_f,c['hero_alt'],*((1200,800) if hero_f.endswith('.webp') else (720,560)),True))
    i=c['intro'];b+=sec('<div class="seo-split"><div class="reveal reveal-l prose-in"><span class="eyebrow">Introduction</span><h2>%s</h2>%s</div><div class="reveal reveal-r">%s</div></div>'%(E(i['h2']),''.join('<p>%s</p>'%E(x) for x in i['paras']),stage(scene_f,i['alt'],*((1200,800) if scene_f.endswith('.webp') else (640,420)))),'alt')
    w=c['why'];x=head2(w['eyebrow'],w['h2'],w['intro'])
    if w.get('intro2'):x+=lead(w['intro2'])
    if w.get('h3'):x+='<h3 class="svc-sub reveal">%s</h3>'%E(w['h3'])
    b+=sec(x+cards(w['items'],w['icons']))
    v=c['services'];b+=sec(head2(v['eyebrow'],v['h2'],v['intro'])+'<div class="seo-svc">%s</div>'%''.join('<article class="card reveal">%s%s<p>%s</p></article>'%(ic(v['icons'][k]),ttl(t),E(dd)) for k,(t,dd) in enumerate(v['items'])),'alt','services-offered')
    e=c['extra'];hx=head2(e['eyebrow'],e['h2'],e['intro'])
    if e['kind']=='split':b+=sec(hx+'<div class="seo-split"><div class="reveal reveal-l">%s</div>%s</div>'%(stage(e['img'],e['img_alt'],e['img_w'],e['img_h']),rows(e['items'])))
    else:b+=sec(hx+cards(e['items'],e['icons']))
    p=c['process'];st=''.join('<div class="step reveal"><div class="num">%d</div>%s%s<p>%s</p></div>'%(k+1,stpi(k,t),ttl(t),E(dd)) for k,(t,dd) in enumerate(p['items']))
    b+=sec(head2(p['eyebrow'],p['h2'],p['intro'])+'<div class="steps steps6%s">%s</div>'%(' steps5' if len(p['items'])==5 else '',st),'alt')
    if 'features' in c:
        f=c['features'];b+=sec(head2(f['eyebrow'],f['h2'],f['intro'])+'<div class="f-grid">%s</div>'%''.join('<article class="card reveal">%s%s<p>%s</p></article>'%(ic(f['icons'][k],'sm'),ttl(t),E(dd)) for k,(t,dd) in enumerate(f['items'])))
    n=c['industries'];hn=head2(n['eyebrow'],n['h2'],n['intro'])
    if n['items'][0][1:] :b+=sec(hn+cards(n['items'],n['icons']),'alt' if 'features' not in c else '')
    else:b+=sec(hn+lead(n['lead'])+'<div class="ind-grid cols4">%s</div>'%''.join('<div class="tile reveal"><div class="ti" aria-hidden="true"><img src="%sicons/%s.webp" alt="" width="66" height="66" loading="lazy" decoding="async"></div><h3>%s</h3></div>'%(IMG,n['icons'][k],E(t[0])) for k,t in enumerate(n['items'])),'alt')
    y=c['why_us'];hy=head2(y['eyebrow'],y['h2'],y['intro'])
    if y['style']=='rows':b+=sec(hy+'<div class="seo-split"><div class="reveal reveal-l">%s</div>%s</div>'%(stage(y['img'],y['img_alt'],y['img_w'],y['img_h']),rows(y['items'])),'alt' if 'features' in c else '')
    else:b+=sec(hy+cards(y['items'],y['icons']),'alt' if 'features' in c else '')
    q=c['faqs'];fq=[(numsplit(a)[1],bb) for a,bb in q['items']]
    b+=sec(head2(q['eyebrow'],q['h2'])+'<div class="faq">%s</div>'%''.join('<details class="reveal"%s><summary>%s</summary><p>%s</p></details>'%(' open' if k==0 else '','<span>%s%s</span>'%('<span class="sr-only">%s </span>'%E(numsplit(a)[0]) if numsplit(a)[0] else '',E(numsplit(a)[1])),E(bb)) for k,(a,bb) in enumerate(q['items'])),'alt' if 'features' not in c else '')
    oth=''.join('<a class="chip" href="/services/%s/">%s</a>'%(o['slug'],E(o['name'])) for o in SV if o['slug']!=slug)
    b+=sec('<div class="reveal"><h2 style="margin-bottom:18px">Explore Other Services</h2><div class="chips">%s</div></div>'%oth)
    fl=c['final'];b+='<section class="final">'+ART+'<div class="container reveal"><h2>%s</h2>%s<div class="cta-row"><a class="btn btn-primary" href="/contact/">%s</a>%s</div>%s</div></section>'%(E(fl['h2']),''.join('<p>%s</p>'%E(x) for x in fl['paras']),E(fl['cta']),'<a class="btn btn-ghost" href="%s">%s</a>'%(fl['cta2_href'],E(fl['cta2'])) if fl.get('cta2') else '','<p class="final-support">%s</p>'%E(fl['support']) if fl.get('support') else '')
    prov={"@type":"Organization","name":"Digital Shivv","url":SITE+"/","address":{"@type":"PostalAddress","addressLocality":"Delhi","addressCountry":"IN"}}
    sch=[{"@context":"https://schema.org","@type":"Service","name":c['primary_keyword'],"serviceType":d['name'],"description":c['seo_description'],"url":SITE+"/services/%s/"%slug,"areaServed":{"@type":"City","name":"Delhi"},"provider":prov},
         {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":a,"acceptedAnswer":{"@type":"Answer","text":bb}} for a,bb in fq]}]
    build('/services/%s/'%slug,c['seo_title'],c['seo_description'],b,[('Home','/'),('Services','/services/'),(d['name'],None)],sch,img=IL+og)

p_about();p_services();p_seo();[p_svcpage(x['slug']) for x in SV if has_page(x['slug'])];p_work();p_blog();p_contact();p_thanks()
for p in POSTS:p_post(p)
def prune():   # remove generated pages of articles/projects that were deleted or turned into drafts
    for base,keep in (('blog',{p['slug'] for p in POSTS}),('portfolio',{p['slug'] for p in PL})):
        d=os.path.join(R,base)
        for n in (os.listdir(d) if os.path.isdir(d) else []):
            q=os.path.join(d,n)
            if os.path.isdir(q) and n not in keep and os.listdir(q)==['index.html']:shutil.rmtree(q);print('removed stale page',base+'/'+n)
prune()
build('/404.html','Page Not Found | Digital Shivv','Page not found.',hero('404','Page Not Found','The page you are looking for does not exist.','v-center','<p><a class="btn btn-primary" href="/">Back To Home</a></p>'),None,(),True)
h=open(os.path.join(R,'index.html'),encoding='utf-8').read()
h=re.sub(r'<!--HEADER-->.*?<!--/HEADER-->',lambda m:header('/'),h,flags=re.S);h=re.sub(r'<!--FOOTER-->.*?<!--/FOOTER-->',lambda m:footer(),h,flags=re.S)
# homepage head: defaults are remembered in data/home-seo-default.json so an override can always be reset
hdp=os.path.join(R,'data/home-seo-default.json')
if not os.path.exists(hdp):
    g=lambda rx:re.search(rx,h,re.S).group(1)
    json.dump(dict(title=html.unescape(g(r'<title>(.*?)</title>')),description=html.unescape(g(r'<meta name="description" content="([^"]*)"')),og_title=html.unescape(g(r'property="og:title" content="([^"]*)"')),og_description=html.unescape(g(r'property="og:description" content="([^"]*)"')),og_image=g(r'property="og:image" content="https?://[^/]+(/[^"]*)"')),open(hdp,'w',encoding='utf-8'),indent=1,ensure_ascii=False)
hd=json.load(open(hdp,encoding='utf-8'));ho=SEO.get('/',{})
t_=ho.get('title') or hd['title'];d_=ho.get('description') or hd['description'];i_=ho.get('og_image') or hd['og_image'];ni_=bool(ho.get('noindex'))
rep=lambda rx,v:re.sub(rx,lambda m:m.group(1)+E(v)+m.group(2),h,count=1,flags=re.S)
h=rep(r'(<title>).*?(</title>)',t_);h=rep(r'(<meta name="description" content=")[^"]*(")',d_)
h=rep(r'(property="og:title" content=")[^"]*(")',ho.get('title') or hd['og_title']);h=rep(r'(property="og:description" content=")[^"]*(")',ho.get('description') or hd['og_description'])
h=rep(r'(property="og:image" content=")[^"]*(")',SITE+i_)
h=re.sub(r'<meta name="robots" content="[^"]*">','',h)
if ni_:h=h.replace('<link rel="canonical"','<meta name="robots" content="noindex,follow"><link rel="canonical"',1)
PAGES.insert(0,dict(path='/',default_title=hd['title'],default_description=hd['description'],default_noindex=False,default_og=hd['og_image'],title=t_,description=d_,noindex=ni_,og_image=i_))
open(os.path.join(R,'index.html'),'w',encoding='utf-8').write(h)
if not ni_:MAP.insert(0,'/')
open(os.path.join(R,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>%s%s</loc></url>\n'%(SITE,u) for u in MAP)+'</urlset>\n')
os.makedirs(os.path.join(R,'shivuu/admin'),exist_ok=True)
json.dump(dict(site=SITE,categories=BC,pages=PAGES,posts=ALLPOSTS,seo=SEO),open(os.path.join(R,'shivuu/admin/manifest.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)   # read by the admin panel
print('built',len(MAP),'indexable pages')
