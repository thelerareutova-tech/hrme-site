"""Applies the light article style to every blog article (EN and RU) from content/blog.json.
Idempotent: run after adding or changing articles. python3 tools/blog_articles.py"""
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
CSS = open(os.path.join(ROOT, 'tools', 'blog_articles.css'), encoding='utf-8').read()
T = {'en': ('', 'read also'), 'ru': ('/ru', 'читайте также')}
def main():
    arts = sorted(json.load(open(os.path.join(ROOT, 'content', 'blog.json'), encoding='utf-8')), key=lambda a: a['date'], reverse=True)
    for l, (pre, also) in T.items():
        for a in arts:
            p = os.path.join(PUB, pre.strip('/'), 'blog', a['slug'], 'index.html')
            h = open(p, encoding='utf-8').read()
            # style
            h = re.sub(r'<style id="artl">.*?</style>', '', h, flags=re.S)
            h = h.replace('</head>', '<style id="artl">%s</style></head>' % CSS, 1)
            # wrapper around hero + article
            if '<div class="artl">' not in h:
                h = h.replace('<section class="art-hero">', '<div class="artl"><section class="art-hero">', 1)
                i = h.find('<section class="art"'); j = h.find('</section>', i) + len('</section>')
                h = h[:j] + '</div>' + h[j:]
            # cover
            h = re.sub(r'<img class="art-cover"[^>]*>|<div class="art-frame art-main">.*?</div>',
                       '<div class="art-frame art-main"><img src="%s" alt="%s"></div>' % (a['image'], html.escape(a[l]['title'])), h, count=1, flags=re.S)
            # related
            h = re.sub(r'<!--rel-start-->.*?<!--rel-end-->', '', h, flags=re.S)
            others = [o for o in arts if o['slug'] != a['slug']][:2]
            if others:
                rel = '<!--rel-start--><div class="rel"><span>&lt;%s&gt;</span><div class="rel-grid">%s</div></div><!--rel-end-->' % (also, ''.join(
                    '<a href="%s/blog/%s/"><div class="art-frame"><img src="%s" alt="" loading="lazy"></div><b>%s</b><h4>%s</h4></a>'
                    % (pre, o['slug'], o['image'], html.escape(o[l]['tag']), html.escape(o[l]['title'])) for o in others))
                k = h.find('<div class="art-cta">')
                e = h.find('</div>', h.find('</a>', k)) + len('</div>')
                h = h[:e] + rel + h[e:]
            open(p, 'w', encoding='utf-8').write(h)
if __name__ == '__main__':
    main()
