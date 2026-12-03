"""Builds the ksa.hrme.ae blog (EN + AR) from ksa/content.
- ksa/content/articles/<slug>.json : slug, date, min, image, en/ar {tag, title, h1, desc, body}
- ksa/content/blog.json is regenerated from the article files.
Rebuilds every article page, both blog index pages, the blog block in the sitemap and the footer Blog link.
Idempotent. Run from repo root: python3 ksa/tools/blog.py"""
import json, os, re, html, glob, datetime
KSA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(KSA)
PUB = os.path.join(KSA, 'public')
SHELL = 'first-hires-new-office-saudi-arabia'
HOST = 'https://ksa.hrme.ae'
ART_CSS = open(os.path.join(ROOT, 'tools', 'article_base.css'), encoding='utf-8').read() + open(os.path.join(ROOT, 'tools', 'blog_articles.css'), encoding='utf-8').read()
IDX_CSS = open(os.path.join(ROOT, 'tools', 'blog_index.css'), encoding='utf-8').read()
RTL_CSS = """html[dir=rtl] .cy blockquote{border-left:0!important;border-right:3px solid #2a2ee0!important}
html[dir=rtl] .artl,html[dir=rtl] .bl{text-align:right}
html[dir=rtl] .bl-more em{display:inline-block;transform:scaleX(-1)}"""
AR_MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
L = {
 'en': dict(pre='', crumb='Blog', by='Founder of hrme', mins='min read', also='read also', all='All', label='blog',
            h1a='Hiring in Saudi Arabia:', h1b='notes from practice',
            lead='Short practical articles for founders and managers who hire in Riyadh, Jeddah and across the Kingdom. Salaries, Saudization, timelines and mistakes, from our own searches.',
            read='Read the article', more='Read', latest='Latest', foot='Blog',
            title='Blog: hiring in Saudi Arabia | hrme',
            desc='Practical articles on hiring in Saudi Arabia: salaries in Riyadh and Jeddah, Saudization, first hires for a new office, sales teams.'),
 'ar': dict(pre='/ar', crumb='المدونة', by='مؤسسة hrme', mins='دقائق قراءة', also='اقرأ أيضاً', all='الكل', label='المدونة',
            h1a='التوظيف في السعودية:', h1b='ملاحظات من الواقع',
            lead='مقالات عملية قصيرة للمؤسسين والمديرين الذين يوظفون في الرياض وجدة وفي أنحاء المملكة. الرواتب، والسعودة، والمدد الزمنية، والأخطاء، من تجربتنا في البحث.',
            read='اقرأ المقال', more='اقرأ', latest='جديد', foot='المدونة',
            title='المدونة: التوظيف في المملكة العربية السعودية | hrme',
            desc='مقالات عملية عن التوظيف في السعودية: الرواتب في الرياض وجدة، والسعودة، والتعيينات الأولى لمكتب جديد، وفرق المبيعات.'),
}

def fmt(d, l):
    x = datetime.date.fromisoformat(d)
    return '%d %s %d' % (x.day, AR_MONTHS[x.month-1], x.year) if l == 'ar' else '%d %s %d' % (x.day, x.strftime('%B'), x.year)

def shell(l):
    return open(os.path.join(PUB, L[l]['pre'].strip('/'), SHELL, 'index.html'), encoding='utf-8').read()

def set_head(h, l, path, title, desc, schema):
    other = 'ar' if l == 'en' else 'en'
    en_url = HOST + path; ar_url = HOST + '/ar' + path
    url = en_url if l == 'en' else ar_url
    h = h.replace('/%s/' % SHELL, path).replace('/ar' + path, '/ar' + path)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, h)
    h = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', '<link rel="alternate" hreflang="en" href="%s">' % en_url, h)
    h = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">', '<link rel="alternate" hreflang="ar" href="%s">' % ar_url, h)
    h = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', '<link rel="alternate" hreflang="x-default" href="%s">' % en_url, h)
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title), h, count=1, flags=re.S)
    for k, v in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:url"', url)):
        h = re.sub(r'(<meta %s content=")[^"]*' % k, lambda m: m.group(1) + html.escape(v, quote=True), h, count=1)
    # replace page-specific JSON-LD (FAQ, Service...) with ours, keep the organisation one
    def keep(m):
        return m.group(0) if '"EmploymentAgency"' in m.group(1) or '"Organization"' in m.group(1) and '"Article"' not in m.group(1) else ''
    h = re.sub(r'<script type="application/ld\+json">(.*?)</script>', keep, h, flags=re.S)
    h = h.replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(schema, ensure_ascii=False), 1)
    # language switcher
    h = re.sub(r'<div class="hm-lang">.*?</div>', '<div class="hm-lang"><a href="%s"%s>EN</a><a href="%s"%s>AR</a></div>' % (
        path, ' class="on"' if l == 'en' else '', '/ar' + path, ' class="on"' if l == 'ar' else ''), h, count=1, flags=re.S)
    return h

def set_body(h, content, css):
    i = h.find('<div class="cy">') + len('<div class="cy">'); j = h.find('<section class="form-sec">')
    h = h[:i] + '\n' + content + '\n' + h[j:]
    h = re.sub(r'<style id="ksablog">.*?</style>', '', h, flags=re.S)
    return h.replace('</head>', '<style id="ksablog">%s\n%s</style></head>' % (css, RTL_CSS), 1)

def article_page(a, arts, l):
    t = L[l]; c = a[l]; pre = t['pre']; path = '/blog/%s/' % a['slug']
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": c['title'], "description": c['desc'],
              "datePublished": a['date'], "dateModified": a['date'], "inLanguage": l, "image": HOST + a['image'],
              "author": {"@type": "Person", "name": "Valeria Reutova", "jobTitle": "Founder, hrme", "url": HOST + "/about/"},
              "publisher": {"@type": "Organization", "name": "hrme", "url": HOST}, "mainEntityOfPage": HOST + pre + path}
    h = set_head(shell(l), l, path, c['title'] + ' | hrme', c['desc'], schema)
    others = [o for o in arts if o['slug'] != a['slug']][:2]
    rel = ''
    if others:
        rel = '<div class="rel"><span>&lt;%s&gt;</span><div class="rel-grid">%s</div></div>' % (t['also'], ''.join(
            '<a href="%s/blog/%s/"><div class="art-frame"><img src="%s" alt="" loading="lazy"></div><b>%s</b><h4>%s</h4></a>'
            % (pre, o['slug'], o['image'], html.escape(o[l]['tag']), html.escape(o[l]['title'])) for o in others))
    cta = {'en': ('Hiring in Saudi Arabia?', 'Tell us about the role. One day after the brief you get the salary range, the number of available candidates and a realistic timeline.', 'Discuss a role'),
           'ar': ('توظّف في السعودية؟', 'أخبرنا عن الوظيفة. بعد يوم واحد من الموجز تحصل على نطاق الراتب وعدد المرشحين المتاحين ومدة واقعية للتوظيف.', 'ناقش وظيفة')}[l]
    content = ('<div class="artl"><section class="art-hero"><div class="art-wrap">'
               '<span class="crumb"><a href="%s/blog/">%s</a> / %s</span><h1>%s</h1>'
               '<div class="by"><div><b>Valeria Reutova</b>, %s<br>%s &middot; %d %s</div></div>'
               '<div class="art-frame art-main"><img src="%s" alt="%s"></div></div></section>'
               '<section class="art" style="padding-top:56px"><div class="art-wrap">\n%s\n'
               '<div class="art-cta"><h3>%s</h3><p>%s</p><a class="btn" href="#popup:blog">%s</a></div>%s</div></section></div>'
               % (pre, t['crumb'], fmt(a['date'], l), c['h1'], t['by'], fmt(a['date'], l), a['min'], t['mins'],
                  a['image'], html.escape(c['title']), c['body'].strip(), cta[0], cta[1], cta[2], rel))
    return set_body(h, content, ART_CSS)

def index_page(arts, l):
    t = L[l]; pre = t['pre']; path = '/blog/'
    schema = {"@context": "https://schema.org", "@type": "Blog", "name": t['title'], "url": HOST + pre + path, "inLanguage": l}
    h = set_head(shell(l), l, path, t['title'], t['desc'], schema)
    url = lambda a: '%s/blog/%s/' % (pre, a['slug'])
    cover = lambda a, big=False: '<div class="bl-cover%s"><div class="bl-panel"><img src="%s" alt="" loading="lazy"></div></div>' % (' big' if big else '', a['image'])
    tags = []
    for a in arts:
        if a[l]['tag'] not in tags: tags.append(a[l]['tag'])
    chips = '<button class="bl-chip on" data-f="*">%s <i>%d</i></button>' % (t['all'], len(arts)) + ''.join(
        '<button class="bl-chip" data-f="%s">%s</button>' % (html.escape(x), html.escape(x)) for x in tags)
    f = arts[0]
    feat = ('<a class="bl-feat" href="%s" data-tag="%s">%s<div class="bl-ftext"><div class="bl-meta"><b>%s</b><span>%s</span><span>%s · %d %s</span></div>'
            '<h2>%s</h2><p>%s</p><span class="bl-btn">%s</span></div></a>'
            % (url(f), html.escape(f[l]['tag']), cover(f, True), t['latest'], html.escape(f[l]['tag']), fmt(f['date'], l), f['min'], t['mins'],
               html.escape(f[l]['title']), html.escape(f[l]['desc']), t['read']))
    cards = ''.join('<a class="bl-card" href="%s" data-tag="%s">%s<div class="bl-meta"><b>%s</b><span>%s</span></div><h3>%s</h3><p>%s</p><span class="bl-more">%s <em>&rarr;</em></span></a>'
                    % (url(a), html.escape(a[l]['tag']), cover(a), html.escape(a[l]['tag']), fmt(a['date'], l), html.escape(a[l]['title']), html.escape(a[l]['desc']), t['more'])
                    for a in arts[1:])
    js = """<script>(function(){var b=document.querySelectorAll('.bl-chip'),c=document.querySelectorAll('[data-tag]');b.forEach(function(x){x.addEventListener('click',function(){b.forEach(function(y){y.classList.remove('on')});x.classList.add('on');var t=x.getAttribute('data-f');c.forEach(function(k){k.style.display=(t==='*'||k.getAttribute('data-tag')===t)?'':'none'})})})})();</script>"""
    content = ('<section class="bl"><div class="bl-wrap"><div class="bl-head"><span class="bl-label">&lt;%s&gt;</span><h1>%s <mark>%s</mark></h1><p>%s</p></div>'
               '<div class="bl-chips">%s</div>%s<div class="bl-grid">%s</div></div></section>%s'
               % (t['label'], t['h1a'], t['h1b'], t['lead'], chips, feat, cards, js))
    return set_body(h, content, IDX_CSS)

def write(rel, h):
    p = os.path.join(PUB, rel.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s = h.replace(' — ', ', ').replace('—', ',').replace(' – ', ', ')
    open(p, 'w', encoding='utf-8').write(s)

def footer_links():
    for p in glob.glob(os.path.join(PUB, '**', 'index.html'), recursive=True):
        h = open(p, encoding='utf-8').read()
        if 'data-blog-link' in h: continue
        ar = '<html lang="ar"' in h
        link = '<a href="%s/blog/" data-blog-link>%s</a>' % ('/ar' if ar else '', L['ar' if ar else 'en']['foot'])
        h2 = re.sub(r'(<a href="(?:/ar)?/recruitment-fees-saudi-arabia/">[^<]*</a>)', lambda m: m.group(1) + '\n        ' + link, h, count=1)
        if h2 != h: open(p, 'w', encoding='utf-8').write(h2)

def sitemap(arts):
    p = os.path.join(PUB, 'sitemap.xml'); s = open(p, encoding='utf-8').read()
    s = re.sub(r'\s*<!--blog-start-->.*?<!--blog-end-->', '', s, flags=re.S)
    urls = ['<url><loc>%s/blog/</loc></url>' % HOST, '<url><loc>%s/ar/blog/</loc></url>' % HOST]
    for a in arts:
        for pre in ('', '/ar'):
            urls.append('<url><loc>%s%s/blog/%s/</loc><lastmod>%s</lastmod></url>' % (HOST, pre, a['slug'], a['date']))
    s = s.replace('</urlset>', '  <!--blog-start-->\n  ' + '\n  '.join(urls) + '\n  <!--blog-end-->\n</urlset>')
    open(p, 'w', encoding='utf-8').write(s)

def main():
    arts = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(KSA, 'content', 'articles', '*.json'))]
    arts.sort(key=lambda a: a['date'], reverse=True)
    json.dump([{k: a[k] for k in ('slug', 'date', 'min', 'image')} | {l: {k: a[l][k] for k in ('tag', 'title', 'desc')} for l in ('en', 'ar')} for a in arts],
              open(os.path.join(KSA, 'content', 'blog.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not arts: print('no articles'); return
    for l in ('en', 'ar'):
        for a in arts:
            write(L[l]['pre'] + '/blog/' + a['slug'], article_page(a, arts, l))
        write(L[l]['pre'] + '/blog', index_page(arts, l))
    footer_links(); sitemap(arts)
    print('built', len(arts), 'articles')

if __name__ == '__main__':
    main()
