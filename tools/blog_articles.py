"""Applies the light article style to every blog article (EN and RU) from content/blog.json.
Idempotent: run after adding or changing articles. python3 tools/blog_articles.py"""
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
CSS = open(os.path.join(ROOT, 'tools', 'blog_articles.css'), encoding='utf-8').read()
T = {'en': ('', 'read also'), 'ru': ('/ru', 'читайте также')}
# links from every article to the matching service pages (by tag, with per-article overrides)
SVC = {
 'Sales': [('/sales-recruitment-uae/', 'Sales recruitment agency in Dubai', 'Подбор продавцов в Дубае'), ('/sales-manager-recruitment-dubai/', 'Sales manager recruitment', 'Подбор менеджера по продажам')],
 'Assistants': [('/assistants-recruitment-uae/', 'Executive assistant recruitment in Dubai', 'Подбор ассистентов в Дубае'), ('/office-manager-recruitment-dubai/', 'Office manager recruitment', 'Подбор офис-менеджера')],
 'Finance': [('/finance-recruitment-uae/', 'Finance recruitment agency in Dubai', 'Подбор финансистов в Дубае'), ('/accountant-recruitment-dubai/', 'Accountant recruitment', 'Подбор бухгалтера')],
 'Marketing': [('/marketing-ecommerce-recruitment-uae/', 'Marketing recruitment in Dubai', 'Подбор маркетологов в Дубае')],
 'Hiring': [('/first-hires-new-office-uae/', 'First hires for a new UAE office', 'Первые сотрудники в новый офис в ОАЭ'), ('/executive-search-uae/', 'Executive search in Dubai', 'Подбор руководителей в Дубае')],
 'New office': [('/first-hires-new-office-uae/', 'First hires for a new UAE office', 'Первые сотрудники в новый офис в ОАЭ'), ('/assistants-recruitment-uae/', 'Executive assistant recruitment in Dubai', 'Подбор ассистентов в Дубае')],
 'Russian-speaking': [('/cis-talent-uae/', 'Russian-speaking staff in Dubai', 'Русскоязычные сотрудники в Дубае'), ('/multilingual-teams-uae/', 'Multilingual teams', 'Многоязычные команды')],
 'Compliance': [('/compliance-recruitment-uae/', 'Compliance and MLRO recruitment in Dubai', 'Подбор compliance и MLRO в Дубае')],
 'HR': [('/hr-recruitment-uae/', 'HR recruitment agency in Dubai', 'Подбор HR в Дубае')],
 'Fees': [],
}
SVC_SLUG = {'hiring-europeans-dubai-relocation-salary': [('/europe-talent-uae/', 'Hiring European talent in Dubai', 'Подбор европейских специалистов в Дубае'), ('/executive-search-uae/', 'Executive search in Dubai', 'Подбор руководителей в Дубае')]}
FEES = ('/recruitment-fees-uae/', 'Recruitment agency fees in Dubai', 'Стоимость подбора в Дубае')
def svc_block(a, l, pre):
    items = SVC_SLUG.get(a['slug']) or SVC.get(a['en']['tag'], [])
    links = ['<a href="%s%s">%s</a>' % (pre, u, ru if l == 'ru' else en) for u, en, ru in items if os.path.isdir(os.path.join(PUB, pre.strip('/'), u.strip('/')))]
    links.append('<a href="%s%s">%s</a>' % (pre, FEES[0], FEES[2] if l == 'ru' else FEES[1]))
    lead = 'Наши услуги по теме: ' if l == 'ru' else 'Our services on this topic: '
    return '<!--svc-start--><p class="art-svc">%s%s.</p><!--svc-end-->' % (lead, ', '.join(links))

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
            # service links before the call to action
            h = re.sub(r'<!--svc-start-->.*?<!--svc-end-->', '', h, flags=re.S)
            h = h.replace('<div class="art-cta">', svc_block(a, l, pre) + '<div class="art-cta">', 1)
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
