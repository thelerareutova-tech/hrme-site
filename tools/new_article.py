"""Create EN+RU article pages from a content file, using an existing article as the template.
Usage: python3 tools/new_article.py content/articles/<slug>.json
The JSON holds: slug, date, min, image, en/ru {tag,title,h1 (with <span class="hl">), desc, body (html)}.
Adds the entry to content/blog.json (replacing one with the same slug), then run blog_index.py and blog_articles.py."""
import json, os, re, sys, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
TEMPLATE = 'first-hires-dubai-office'
RU_MONTHS = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
EN_MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']

def date_str(d, lang):
    y, m, dd = [int(x) for x in d.split('-')]
    return '%d %s %d' % (dd, (RU_MONTHS if lang == 'ru' else EN_MONTHS)[m-1], y)

def main(path):
    a = json.load(open(path, encoding='utf-8'))
    for lang, pre in (('en', ''), ('ru', '/ru')):
        tpl_path = os.path.join(PUB, pre.strip('/'), 'blog', TEMPLATE, 'index.html')
        h = open(tpl_path, encoding='utf-8').read()
        c = a[lang]
        h = h.replace(TEMPLATE, a['slug'])
        # title / description / og
        h = re.sub(r'<title>.*?</title>', '<title>%s | hrme</title>' % html.escape(c['title']), h, count=1)
        h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(c['desc'], quote=True), h, count=1)
        h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(c['title'] + ' | hrme', quote=True), h, count=1)
        h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(c['desc'], quote=True), h, count=1)
        # article schema
        schema = {"@context": "https://schema.org", "@type": "Article", "headline": c['title'], "description": c['desc'],
                  "datePublished": a['date'], "dateModified": a['date'], "inLanguage": lang,
                  "image": "https://hrme.ae" + a['image'],
                  "author": {"@type": "Person", "name": "Valeria Reutova", "jobTitle": "Founder, hrme", "url": "https://hrme.ae/about/"},
                  "publisher": {"@type": "Organization", "name": "hrme", "url": "https://hrme.ae"},
                  "mainEntityOfPage": "https://hrme.ae%s/blog/%s/" % (pre, a['slug'])}
        h = re.sub(r'(<script type="application/ld\+json">\s*)\{"@context": "https://schema.org", "@type": "Article".*?(\s*</script>)',
                   lambda m: m.group(1) + json.dumps(schema, ensure_ascii=False) + m.group(2), h, count=1, flags=re.S)
        # hero
        i = h.find('<section class="art-hero">'); j = h.find('</section>', i) + len('</section>')
        hero = h[i:j]
        hero = re.sub(r'(<span class="crumb"><a href="[^"]*">[^<]*</a> / )[^<]*', lambda m: m.group(1) + date_str(a['date'], lang), hero)
        hero = re.sub(r'<h1>.*?</h1>', '<h1>%s</h1>' % c['h1'], hero, flags=re.S)
        hero = re.sub(r'(<div class="by"><div><b>Valeria Reutova</b>, [^<]*<br>)[^<]*', lambda m: m.group(1) + '%s &middot; %d %s' % (date_str(a['date'], lang), a['min'], 'мин чтения' if lang == 'ru' else 'min read'), hero)
        hero = re.sub(r'<div class="art-frame art-main">.*?</div>', '<div class="art-frame art-main"><img src="%s" alt="%s"></div>' % (a['image'], html.escape(c['title'])), hero, flags=re.S)
        h = h[:i] + hero + h[j:]
        # body: everything between <div class="art-wrap"> of section.art and <div class="art-cta">
        k = h.find('<section class="art"'); w = h.find('<div class="art-wrap">', k) + len('<div class="art-wrap">')
        e = h.find('<div class="art-cta">', w)
        h = h[:w] + '\n' + c['body'].strip() + '\n    ' + h[e:]
        # drop old related block (blog_articles.py regenerates)
        h = re.sub(r'<!--rel-start-->.*?<!--rel-end-->', '', h, flags=re.S)
        out = os.path.join(PUB, pre.strip('/'), 'blog', a['slug'], 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8').write(h)
        print('wrote', out)
    # blog.json
    bp = os.path.join(ROOT, 'content', 'blog.json')
    blog = [b for b in json.load(open(bp, encoding='utf-8')) if b['slug'] != a['slug']]
    blog.append({'slug': a['slug'], 'date': a['date'], 'min': a['min'], 'image': a['image'],
                 'en': {k: a['en'][k] for k in ('tag', 'title', 'desc')}, 'ru': {k: a['ru'][k] for k in ('tag', 'title', 'desc')}})
    json.dump(blog, open(bp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('blog.json updated')

if __name__ == '__main__':
    main(sys.argv[1])
