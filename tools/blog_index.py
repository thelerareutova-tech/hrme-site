"""Builds the light blog index pages (EN and RU) from content/blog.json.
Run from the repo root: python3 tools/blog_index.py"""
import json, datetime, html, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
RUM = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
L = {
 'en': dict(pre='', all='All', label='blog', h1a='Hiring in the UAE:', h1b='notes from practice',
            lead='Short practical articles for founders and managers who hire in the UAE and the Gulf. Salaries, timelines, interview questions and mistakes, from our own searches.',
            read='Read the article', more='Read', mins='min read', latest='Latest', count='articles'),
 'ru': dict(pre='/ru', all='Все', label='блог', h1a='Найм в ОАЭ:', h1b='заметки из практики',
            lead='Короткие практические статьи для основателей и руководителей, которые нанимают в ОАЭ и в заливе. Зарплаты, сроки, вопросы на собеседовании и ошибки, из наших поисков.',
            read='Читать статью', more='Читать', mins='мин чтения', latest='Новое', count='статей'),
}
def fmt(d, l):
    x = datetime.date.fromisoformat(d)
    return '%d %s %d' % (x.day, RUM[x.month-1], x.year) if l == 'ru' else '%d %s %d' % (x.day, x.strftime('%B'), x.year)
def cover(a, big=False):
    return '<div class="bl-cover%s"><div class="bl-panel"><img src="%s" alt="" loading="lazy"></div></div>' % (' big' if big else '', a['image'])
CSS = open(os.path.join(ROOT, 'tools', 'blog_index.css'), encoding='utf-8').read()
JS = """<script>(function(){var b=document.querySelectorAll('.bl-chip'),c=document.querySelectorAll('[data-tag]');b.forEach(function(x){x.addEventListener('click',function(){b.forEach(function(y){y.classList.remove('on')});x.classList.add('on');var t=x.getAttribute('data-f');c.forEach(function(k){k.style.display=(t==='*'||k.getAttribute('data-tag')===t)?'':'none'})})})})();</script>"""
def build(l, arts):
    t = L[l]; pre = t['pre']
    arts = sorted(arts, key=lambda a: a['date'], reverse=True)
    tags = []
    for a in arts:
        if a[l]['tag'] not in tags: tags.append(a[l]['tag'])
    chips = '<button class="bl-chip on" data-f="*">%s <i>%d</i></button>' % (t['all'], len(arts))
    chips += ''.join('<button class="bl-chip" data-f="%s">%s</button>' % (html.escape(x), html.escape(x)) for x in tags)
    f = arts[0]; fl = f[l]
    url = lambda a: '%s/blog/%s/' % (pre, a['slug'])
    feat = ('<a class="bl-feat" href="%s" data-tag="%s">%s'
            '<div class="bl-ftext"><div class="bl-meta"><b>%s</b><span>%s</span><span>%s · %d %s</span></div>'
            '<h2>%s</h2><p>%s</p><span class="bl-btn">%s</span></div></a>'
            % (url(f), html.escape(fl['tag']), cover(f, True), t['latest'], html.escape(fl['tag']), fmt(f['date'], l), f['min'], t['mins'],
               html.escape(fl['title']), html.escape(fl['desc']), t['read']))
    cards = ''.join(
        '<a class="bl-card" href="%s" data-tag="%s">%s<div class="bl-meta"><b>%s</b><span>%s</span></div><h3>%s</h3><p>%s</p><span class="bl-more">%s <em>&rarr;</em></span></a>'
        % (url(a), html.escape(a[l]['tag']), cover(a), html.escape(a[l]['tag']), fmt(a['date'], l), html.escape(a[l]['title']), html.escape(a[l]['desc']), t['more'])
        for a in arts[1:])
    return ('<style>%s</style><section class="bl"><div class="bl-wrap">'
            '<div class="bl-head"><span class="bl-label">&lt;%s&gt;</span><h1>%s <mark>%s</mark></h1><p>%s</p></div>'
            '<div class="bl-chips">%s</div>%s<div class="bl-grid">%s</div></div></section>%s'
            % (CSS, t['label'], t['h1a'], t['h1b'], t['lead'], chips, feat, cards, JS))
def main(arts=None, out=None):
    arts = arts or json.load(open(os.path.join(ROOT, 'content', 'blog.json'), encoding='utf-8'))
    for l in ('en', 'ru'):
        p = os.path.join(PUB, ('ru/' if l == 'ru' else '') + 'blog/index.html')
        h = open(p, encoding='utf-8').read()
        s = h.find('<!--bl-start-->'); e = h.find('<!--bl-end-->')
        if s < 0:
            s = h.find('<section class="hero"'); e = h.find('<section class="form-sec">')
            new = '<!--bl-start-->' + build(l, arts) + '<!--bl-end-->'
        else:
            e += len('<!--bl-end-->'); new = '<!--bl-start-->' + build(l, arts) + '<!--bl-end-->'
        h = h[:s] + new + h[e:]
        open(out(l) if out else p, 'w', encoding='utf-8').write(h)
if __name__ == '__main__':
    main()
