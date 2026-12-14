#!/usr/bin/env python3
"""Build the role pages (one page per role, EN + RU) from content/roles/*.json.

  python3 tools/role_pages.py

The page shell (head, header, footer, popup, scripts, standard sections) is
taken from the existing narrow page russian-speaking-accountant-dubai, so the
role pages always look like the rest of the site. The script also:
  - links the role pages from their hub page (between role-links markers),
  - adds them to public/sitemap.xml and public/_redirects.
It is safe to run again: everything is rebuilt in place.
"""
import datetime
import glob
import html
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PUB = os.path.join(ROOT, "public")
TPL_SLUG = "russian-speaking-accountant-dubai"
TPL_POPUP = "#popup:ru-accountant"
SITE = "https://hrme.ae"

L = {
    "en": {
        "pre": "", "hl": "in the UAE", "home": "Home",
        "fee_adv": "Fixed fee from AED {fee}",
        "guar_q": "What if the person does not work out?",
        "guar_a": "If the person does not pass probation, we replace them at no cost, once. The guarantee is {g} months.",
        "five": [("First candidates in 3 working days", "First candidates in 5 working days"),
                 ("First candidates (3 working days)", "First candidates (5 working days)"),
                 ("Three working days after the contract", "Five working days after the contract")],
        "fees_link": "How the fee is set and what it includes: <a {st} href=\"/recruitment-fees-uae/\">recruitment fees in the UAE</a>. All roles in this area: <a {st} href=\"/{hub}/\">{hub_link}</a>.",
        "roles_intro": "Pages by role: ",
        "blog_intro": "From our blog: ",
        "hub_roles_intro": "Separate pages by role: ",
        "guide": "All roles in one table: <a {st} href=\"/salary-guide-uae-2026/\">UAE salary guide 2026</a>.",
    },
    "ru": {
        "pre": "ru/", "hl": "в ОАЭ", "home": "Главная",
        "fee_adv": "Фикс от AED {fee}",
        "guar_q": "Что если человек не подойдёт?",
        "guar_a": "Если человек не пройдёт испытательный срок, заменим бесплатно, один раз. Гарантия {g}.",
        "five": [("Первые кандидаты через 3 рабочих дня", "Первые кандидаты через 5 рабочих дней"),
                 ("Первые кандидаты (3 рабочих дня)", "Первые кандидаты (5 рабочих дней)"),
                 ("Через три рабочих дня после договора", "Через пять рабочих дней после договора")],
        "fees_link": "Как считается цена и что в неё входит: <a {st} href=\"/ru/recruitment-fees-uae/\">стоимость подбора в ОАЭ</a>. Все роли направления: <a {st} href=\"/ru/{hub}/\">{hub_link}</a>.",
        "roles_intro": "Страницы по ролям: ",
        "blog_intro": "Из нашего блога: ",
        "hub_roles_intro": "Отдельные страницы по ролям: ",
        "guide": "Все роли в одной таблице: <a {st} href=\"/ru/salary-guide-uae-2026/\">зарплаты в ОАЭ 2026</a>.",
    },
}
A_ST = 'style="color:#fff;text-decoration:underline"'


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


def money(n):
    return "{:,}".format(n)


def ru_months(g):
    return "%d месяца" % g if g in (2, 3, 4) else "%d месяцев" % g


def block(s, start_marker, tag="div"):
    """Return the full <tag ...>...</tag> element that starts at start_marker."""
    i = s.index(start_marker)
    depth, j = 0, i
    pat = re.compile(r"<(/?)%s\b" % tag)
    for m in pat.finditer(s, i):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            j = s.index(">", m.start()) + 1
            break
    return s[i:j]


class Tpl:
    def __init__(self, lang):
        self.lang = lang
        s = read(os.path.join(PUB, L[lang]["pre"], TPL_SLUG, "index.html"))
        self.s = s
        self.c0 = s.index('<section class="hero">')
        self.c1 = s.index('<section class="form-sec">')
        body = s[self.c0:self.c1]
        self.secs = ["<section" + x for x in body.split("<section")[1:]]
        self.alt = re.search(r'class="stick"[^>]*><img[^>]*alt="([^"]*)"', s).group(1)
        self.labels = re.findall(r'<span class="sec-label">(.*?)</span>', body)
        self.h2 = re.findall(r"<h2[^>]*>(.*?)</h2>", body)
        self.keys = re.findall(r'<div class="an-row"><span class="k">(.*?)</span>', body)[:5]
        self.btn = re.search(r'<a class="btn" href="[^"]*">(.*?)</a>', self.secs[0]).group(1)
        self.btn_mini = re.search(r'class="btn-mini"[^>]*>(.*?)</a>', body).group(1)
        self.terms = re.search(r'<div class="terms">(.*?)</div>', body).group(1)
        self.hero_loc = re.search(r'<p class="hero-loc".*?</p>', self.secs[0], re.S).group(0)
        self.an_side = block(self.secs[5], '<div class="an-side">')
        outros = re.findall(r'<p class="ev-outro"[^>]*>.*?</p>', body, re.S)
        self.price_outro = outros[0]
        self.sal_outro = outros[-1]
        self.cm = re.findall(r'<span class="cm">(.*?)</span>', body)[:2]

    def terms_for(self, fee, days):
        t = re.sub(r"AED [\d,]+", "AED " + money(fee), self.terms)
        if days == 5:
            t = t.replace("3 days", "5 days").replace("3 дней", "5 дней")
        return t


def hub_blocks(lang, hub):
    s = read(os.path.join(PUB, L[lang]["pre"], hub, "index.html"))
    cond = block(s, '<div class="cond">')
    chan = block(s, '<div class="chan">') if '<div class="chan">' in s else None
    # The cases block of the hub page holds real hrme cases. It is copied as is:
    # never rewrite, relabel or shorten it here.
    body = s[s.index('<div class="cy">'):s.index('<section class="form-sec">')]
    cases = [x for x in ["<section" + y for y in body.split("<section")[1:]] if 'class="case-big"' in x]
    assert len(cases) == 1, "expected one cases section in hub " + hub
    cases = cases[0][:cases[0].index("</section>") + len("</section>")] + "\n\n"
    return cond, chan, cases


def build_page(t, cl, role, siblings):
    lang = t.lang
    ll = L[lang]
    d = role[lang]
    slug = role["slug"]
    pop = "#popup:" + role["key"]
    pre = "/" + ll["pre"]
    alt = html.escape(d["alt"], quote=True)
    cond, chan, hub_cases = hub_blocks(lang, cl["hub"])
    if chan is None:
        chan = block(t.secs[6], '<div class="chan">')

    def img(src, w=512, h=512):
        return '<img loading="lazy" decoding="async" width="%d" height="%d" src="%s" alt="%s">' % (w, h, src, alt)

    # 0 hero
    sec0 = t.secs[0]
    sec0 = re.sub(r'<img[^>]*>', img(cl["img"]), sec0, count=1)
    sec0 = re.sub(r"<h1>.*?</h1>", lambda m: '<h1>%s <span class="hl">%s</span></h1>' % (d["h1"], ll["hl"]), sec0, flags=re.S)
    sec0 = re.sub(r'<p class="hero-sub">.*?</p>', lambda m: '<p class="hero-sub">%s</p>' % d["sub"], sec0, flags=re.S)

    # 1 advantages (standard, fee swapped)
    sec1 = re.sub(r"<b>[^<]*AED [\d,]+</b>", "<b>%s</b>" % ll["fee_adv"].format(fee=money(role["fee"])), t.secs[1], count=1)

    # 1b short direct answer (price, speed, salary) for Bing and AI assistants
    sn0 = d["snap"]
    level = sn0["ttl"].split(" &middot; ")[0]
    if lang == "en":
        ans = ("%s in Dubai through hrme costs a fixed fee from AED %s per hire, not a percentage of salary. "
               "You see the first candidates in %d working days, and an accepted offer usually takes %s. "
               "Market salary (%s): %s.") % (
            d["h1"], money(role["fee"]), role["days"], sn0["time"].replace(" to an accepted offer", ""),
            level, sn0["salary"].replace("/month", " a month"))
    else:
        ans = ("%s в Дубае через hrme стоит от AED %s за найм: цена фиксированная и не зависит от зарплаты. "
               "Первые кандидаты через %s, принятый оффер обычно за %s. "
               "Рыночная зарплата (%s): %s.") % (
            d["h1"], money(role["fee"]), "5 рабочих дней" if role["days"] == 5 else "3 рабочих дня",
            sn0["time"].replace(" до принятого оффера", ""), level, sn0["salary"])
    sec1 += """<section style="padding:0 0 20px">
  <div class="wrap">
    <p class="ev-intro" style="max-width:900px;margin:0">%s</p>
  </div>
</section>

""" % ans

    # 2 who it is for
    cards = "\n".join(
        '      <div class="card"><span class="m">/%02d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, h, p)
        for i, (h, p) in enumerate(d["for"]))
    sec2 = """<section>
  <div class="glow g-deep" style="left:20%%;top:-8%%;width:1250px;height:1150px"></div>
  <div class="wrap">
    <span class="sec-label">%s</span>
    <div class="cards3">
%s
    </div>
    <div class="mid-cta"><a class="btn" href="%s">%s</a></div>
  </div>
</section>

""" % (t.labels[0], cards, pop, t.btn)

    # 3 what we check
    steps = "\n".join(
        '      <div class="pstep"><div class="pt"><span>/%02d</span><b>%s</b></div><p>%s</p></div>' % (i + 1, b, p)
        for i, (b, p) in enumerate(d["check"]))
    sec3 = """<section>
  <div class="wrap">
    <div class="h2-linerow"><h2>%s</h2><span class="lr-bin">00000010</span><svg viewBox="0 0 700 60" preserveAspectRatio="none" fill="none"><path d="M0 50 H240 L290 8 H700" stroke="rgba(255,255,255,.85)" stroke-width="1.2"/></svg></div>
    <p class="ev-intro">%s</p>
    <div class="psteps">
%s
    </div>
  </div>
</section>

""" % (t.h2[0], d["check_intro"], steps)

    # 4 who we place
    rls = []
    for lv in d["levels"]:
        lis = "".join("<li>%s</li>" % x for x in lv["li"])
        rls.append("""      <div class="rl">
        <div class="rl-head"><h3>%s</h3><div class="prev">%s</div><div class="pl">+</div></div>
        <div class="rl-body"><div class="inner">
          <div><p class="rd">%s</p><div class="terms">%s</div><a class="btn-mini" href="%s">%s</a></div>
          <ul>%s</ul>
        </div></div>
      </div>""" % (lv["h"], lv["prev"], lv["rd"], t.terms_for(lv["fee"], lv["days"]), pop, t.btn_mini, lis))
    sec4 = """<section>
  <div class="wrap">
    <span class="sec-label">%s</span>
    <div class="roles-wrap">
%s
    </div>
  </div>
</section>

""" % (t.labels[1], "\n".join(rls))

    # 5 market snapshot
    sn = d["snap"]
    rows = "\n".join(
        '        <div class="an-row"><span class="k">%s</span><span class="v">%s</span></div>' % (k, v)
        for k, v in zip(t.keys, [sn["salary"], sn["cand"], sn["time"], sn["donors"], sn["fix"]]))
    sec5 = """<section style="padding-top:40px">
  <div class="glow g-blue" style="right:-10%%;top:-6%%;width:1050px;height:1000px"></div>
  <div class="stick" style="left:2%%;bottom:4%%;width:180px;height:180px;z-index:5">%s</div>
  <div class="wrap">
    <div class="circuit c-right"><span class="bin">00000011</span><svg viewBox="0 0 1440 70" preserveAspectRatio="none" fill="none"><path d="M0 56 H560 L620 12 H1440" stroke="rgba(255,255,255,.85)" stroke-width="1.2"/></svg></div>
    <div class="an-grid">
      <div class="an-card">
        <div class="ttl">%s</div>
%s
      </div>
      %s
    </div>
  </div>
</section>

""" % (img("/assets/planet.webp"), sn["ttl"], rows, t.an_side)

    # 6 where we search (from the hub page)
    sec6 = """<section>
  <div class="glow g-teal" style="right:-12%%;top:6%%;width:1000px;height:950px"></div>
  <div class="wrap">
    <span class="sec-label">%s</span>
    %s
  </div>
</section>

""" % (t.labels[2], chan)

    # 7 how we work (standard)
    sec7 = t.secs[7]

    # 8 pricing (cards from the hub page) + links
    sib = ", ".join('<a %s href="%s%s/">%s</a>' % (A_ST, pre, r["slug"], link_name(r, lang))
                    for r in siblings if r["slug"] != slug)
    blog = ", ".join('<a %s href="%sblog/%s/">%s</a>' % (A_ST, pre, b["slug"], b[lang]) for b in cl["blog"])
    links1 = ll["fees_link"].format(st=A_ST, hub=cl["hub"], hub_link=cl["hub_link"][lang])
    sec8 = """<section>
  <div class="wrap">
    <div class="circuit c-left"><span class="bin">00000100</span><svg viewBox="0 0 1440 70" preserveAspectRatio="none" fill="none"><path d="M0 20 H1000 L1060 58 H1440" stroke="rgba(255,255,255,.85)" stroke-width="1.2"/></svg></div>
    <span class="sec-label">%s</span>
    %s
    %s
    <p class="ev-outro" style="margin-top:18px">%s</p>
    <p class="ev-outro" style="margin-top:18px">%s%s.</p>
    <p class="ev-outro" style="margin-top:18px">%s%s.</p>
  </div>
</section>

""" % (t.labels[3], cond, t.price_outro, links1, ll["roles_intro"], sib, ll["blog_intro"], blog)

    # 9 salaries
    srow = "".join(
        '<div class="an-row" style="grid-template-columns:1fr 1fr"><span class="k" style="font-size:13.5px;color:#E7EAF3">%s</span><span class="v">%s</span></div>' % (k, v)
        for k, v in d["sal"])
    sec9 = """<section>
  <div class="wrap">
    <span class="sec-label">%s</span>
    <div class="an-card" style="max-width:860px">
      <div class="ttl">%s</div>
      %s
    </div>
    %s
    <p class="ev-outro" style="margin-top:18px;max-width:860px">%s</p>
  </div>
</section>

""" % (t.labels[4], d["sal_ttl"], srow, t.sal_outro, ll["guide"].format(st=A_ST))

    # 10 real cases, copied from the hub page of the cluster
    sec10 = hub_cases

    # 11 faq
    g = role["guarantee"]
    guar = ll["guar_a"].format(g=g) if lang == "en" else ll["guar_a"].format(g=ru_months(g))
    faq = [tuple(x) for x in d["faq"]] + [(ll["guar_q"], guar)]
    items = "\n".join(
        '      <div class="faq-item"><button class="faq-q">%s</button><div class="faq-a"><p>%s</p></div></div>' % (html.escape(q, quote=False), html.escape(a, quote=False))
        for q, a in faq)
    sec11 = """<section>
  <div class="wrap">
    <div class="faq-wrap">
      <div class="h2-linerow" style="margin-bottom:60px"><h2 style="white-space:normal">%s</h2></div>
%s
    </div>
  </div>
</section>

""" % (t.h2[3], items)

    content = sec0 + sec1 + sec2 + sec3 + sec4 + sec5 + sec6 + sec7 + sec8 + sec9 + sec10 + sec11

    s = t.s[:t.c0] + content + t.s[t.c1:]
    s = s.replace(TPL_SLUG, slug).replace(TPL_POPUP, pop)
    s = s.replace('alt="%s"' % t.alt, 'alt="%s"' % alt)
    if role["days"] == 5:
        for a, b in ll["five"]:
            s = s.replace(a, b)

    # head
    title = html.escape(d["title"], quote=True)
    desc = html.escape(d["desc"], quote=True)
    s = re.sub(r"<title>.*?</title>", lambda m: "<title>%s</title>" % title, s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)

    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": ll["home"], "item": SITE + pre},
        {"@type": "ListItem", "position": 2, "name": cl["hub_name"][lang], "item": "%s%s%s/" % (SITE, pre, cl["hub"])},
        {"@type": "ListItem", "position": 3, "name": d["name"], "item": "%s%s%s/" % (SITE, pre, slug)}]}
    ld = "<script type=\"application/ld+json\">\n%s\n</script>\n<script type=\"application/ld+json\">\n%s\n</script>" % (
        json.dumps(faq_ld, ensure_ascii=False), json.dumps(crumbs, ensure_ascii=False))
    s = re.sub(r'<script type="application/ld\+json">\s*\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>',
               lambda m: ld, s, count=1, flags=re.S)
    assert '"BreadcrumbList"' in s, "FAQ block not found in template"
    return s


def link_name(r, lang):
    n = r[lang]["name"]
    if n.split()[0] in ("CFO", "Head"):
        return n
    return n[0].lower() + n[1:]


def update_hub(cl, lang):
    ll = L[lang]
    pre = "/" + ll["pre"]
    path = os.path.join(PUB, ll["pre"], cl["hub"], "index.html")
    s = read(path)
    links = ", ".join('<a %s href="%s%s/">%s</a>' % (A_ST, pre, r["slug"], link_name(r, lang)) for r in cl["roles"])
    para = '<!-- role-links --><p class="ev-outro" style="margin-top:18px">%s%s. %s</p><!-- /role-links -->' % (ll["hub_roles_intro"], links, ll["guide"].format(st=A_ST))
    if "<!-- role-links -->" in s:
        s = re.sub(r"<!-- role-links -->.*?<!-- /role-links -->", lambda m: para, s, flags=re.S)
    else:
        m = re.search(r'<p class="ev-outro" style="margin-top:18px">.*?recruitment-fees-uae.*?</p>', s, re.S)
        assert m, "fees outro not found in " + path
        s = s[:m.end()] + "\n    " + para + s[m.end():]
    write(path, s)


def update_sitemap(urls):
    path = os.path.join(PUB, "sitemap.xml")
    s = read(path)
    today = datetime.date.today().isoformat()
    add = ""
    for u in urls:
        if "<loc>%s</loc>" % u not in s:
            add += "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (u, today)
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        write(path, s)


def update_redirects(paths):
    path = os.path.join(PUB, "_redirects")
    s = read(path)
    lines = s.splitlines()
    for p in paths:
        line = "%s %s/ 301" % (p, p)
        if line not in lines:
            lines.append(line)
    write(path, "\n".join(lines) + "\n")


def main():
    tpls = {lang: Tpl(lang) for lang in ("en", "ru")}
    urls, redirs, n = [], [], 0
    for f in sorted(glob.glob(os.path.join(ROOT, "content", "roles", "*.json"))):
        cl = json.loads(read(f))
        for lang in ("en", "ru"):
            for role in cl["roles"]:
                page = build_page(tpls[lang], cl, role, cl["roles"])
                p = L[lang]["pre"] + role["slug"]
                write(os.path.join(PUB, p, "index.html"), page)
                urls.append("%s/%s/" % (SITE, p))
                redirs.append("/" + p)
                n += 1
            update_hub(cl, lang)
    update_sitemap(urls)
    update_redirects(redirs)
    print("built %d pages" % n)


if __name__ == "__main__":
    main()
