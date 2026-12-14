#!/usr/bin/env python3
"""Build the salary guide page (EN + RU): /salary-guide-uae-2026/.

  python3 tools/salary_guide.py && python3 tools/sitemap_fix.py

The figures must stay equal to the ones on the hub and role pages
(content/roles/*.json). Change them in both places together.
"""
import html
import json
import os
import re

from role_pages import A_ST, L, PUB, SITE, TPL_POPUP, TPL_SLUG, Tpl, update_redirects, update_sitemap, write

SLUG = "salary-guide-uae-2026"
POP = "#popup:salary-guide"

# (label en, label ru, range, role page slug or None)
TABLES = [
    {"en": "Assistants and office support", "ru": "Ассистенты и офисная поддержка", "hub": "assistants-recruitment-uae",
     "note": {"en": "Monthly, AED. Arabic or Russian at business level usually adds AED 1,000-2,000.",
              "ru": "В месяц, AED. Арабский или русский на деловом уровне обычно добавляет AED 1,000-2,000."},
     "fee": 4000,
     "rows": [
         ("Receptionist", "Ресепшн", "4,000-6,000", "office-administrator-recruitment-dubai"),
         ("Office administrator", "Администратор офиса", "5,000-8,000", "office-administrator-recruitment-dubai"),
         ("Team assistant", "Тим-ассистент", "6,000-10,000", "office-administrator-recruitment-dubai"),
         ("Office manager, small office", "Офис-менеджер, небольшой офис", "8,000-13,000", "office-manager-recruitment-dubai"),
         ("Office manager, 30+ people or several sites", "Офис-менеджер, 30+ человек или несколько площадок", "13,000-20,000", "office-manager-recruitment-dubai"),
         ("Personal or executive assistant", "Личный или executive ассистент", "10,000-18,000", "personal-assistant-recruitment-dubai"),
         ("Assistant to a CEO or an owner", "Ассистент CEO или собственника", "18,000-30,000", "personal-assistant-recruitment-dubai"),
         ("Chief of Staff", "Chief of Staff", "35,000-60,000", None),
     ]},
    {"en": "Sales and commercial", "ru": "Продажи и коммерция", "hub": "sales-recruitment-uae",
     "note": {"en": "Monthly base, AED. Commission or bonus comes on top; the usual target total is 1.5-2 times the base.",
              "ru": "Оклад в месяц, AED. Комиссия или бонус идут сверху, обычный целевой доход 1,5-2 оклада."},
     "fee": 6000,
     "rows": [
         ("Sales executive", "Sales executive", "6,000-10,000", "sales-manager-recruitment-dubai"),
         ("Sales manager", "Менеджер по продажам", "12,000-20,000", "sales-manager-recruitment-dubai"),
         ("Senior sales manager", "Старший менеджер по продажам", "18,000-25,000", "sales-manager-recruitment-dubai"),
         ("Account manager", "Аккаунт-менеджер", "10,000-16,000", "account-manager-recruitment-dubai"),
         ("Key account manager", "Key account manager", "12,000-25,000", "account-manager-recruitment-dubai"),
         ("Business development manager", "Менеджер по развитию бизнеса (BDM)", "18,000-25,000", "business-development-manager-recruitment-dubai"),
         ("Senior or regional BDM", "Старший или региональный BDM", "25,000-32,000", "business-development-manager-recruitment-dubai"),
         ("Head of Sales", "Head of Sales", "25,000-45,000", "head-of-sales-recruitment-dubai"),
         ("Sales Director", "Sales Director", "40,000-60,000", "head-of-sales-recruitment-dubai"),
         ("Commercial Director", "Commercial Director", "45,000-80,000", "head-of-sales-recruitment-dubai"),
     ]},
    {"en": "Finance and accounting", "ru": "Финансы и бухгалтерия", "hub": "finance-recruitment-uae",
     "note": {"en": "Monthly, AED. Consolidation, hands-on UAE corporate tax and VAT, and audit experience move the figure up.",
              "ru": "В месяц, AED. Консолидация, практика по корпоративному налогу и НДС ОАЭ и опыт аудита двигают цифру вверх."},
     "fee": 8000,
     "rows": [
         ("Junior accountant, AP/AR", "Младший бухгалтер, AP/AR", "5,000-8,000", "accountant-recruitment-dubai"),
         ("Accountant", "Бухгалтер", "8,000-14,000", "accountant-recruitment-dubai"),
         ("Senior accountant", "Старший бухгалтер", "10,000-16,000", "accountant-recruitment-dubai"),
         ("Chief accountant", "Главный бухгалтер", "15,000-25,000", "chief-accountant-recruitment-dubai"),
         ("Finance manager", "Финансовый менеджер", "18,000-30,000", "finance-manager-recruitment-dubai"),
         ("Financial controller", "Финансовый контролёр", "18,000-35,000", "financial-controller-recruitment-dubai"),
         ("FP&amp;A manager", "FP&amp;A менеджер", "22,000-38,000", "finance-manager-recruitment-dubai"),
         ("Head of Finance", "Head of Finance", "45,000-60,000", "cfo-recruitment-dubai"),
         ("CFO of a group", "CFO группы", "60,000-90,000", "cfo-recruitment-dubai"),
     ]},
]

T = {
    "en": {
        "title": "UAE Salary Guide 2026: Dubai Salaries by Role | hrme",
        "desc": "Monthly salaries in Dubai and the UAE in 2026 for assistants, office managers, sales, accountants, finance managers and CFOs. Ranges in AED from our own searches.",
        "h1": 'UAE salary guide <span class="hl">2026</span>',
        "sub": "What employers in Dubai and Abu Dhabi pay in 2026: monthly salary ranges in AED for assistants and office staff, sales and finance. These are the ranges we see in our own searches, role by role.",
        "alt": "hrme: UAE salary guide 2026",
        "name": "Salary guide 2026",
        "answer": "In Dubai in 2026 an office manager earns AED 8,000-20,000 a month, an executive assistant AED 10,000-18,000, a B2B sales manager AED 12,000-20,000 plus commission, an accountant AED 8,000-14,000, a financial controller AED 18,000-35,000 and a CFO AED 60,000-90,000.",
        "col": "AED per month", "fee": "Our fixed fee for these roles: from AED {fee} per hire. All roles: <a {st} href=\"/{hub}/\">{name}</a>.",
        "moves_h2": 'What moves the <span class="hl">salary</span>',
        "moves_intro": "The same title covers very different jobs. Four things move the figure more than the title does.",
        "moves": [("Experience in the Gulf", "A candidate who has already done the job in the UAE costs more than one who relocates, and starts faster. For most roles this is worth paying for."),
                  ("Languages", "Arabic, Russian, Mandarin or a European language on top of English narrows the pool and adds to the salary."),
                  ("Scope of the role", "Company size, number of entities, team to manage, regional coverage. A controller of one company and a controller of a group are different budgets."),
                  ("Commission and bonus", "In sales the base is only part of the income. A low base with no clear commission plan brings candidates nobody else hired.")],
        "faq": [("Are these salaries per month?", "Yes. All figures are monthly, in AED, for Dubai and Abu Dhabi in 2026. In sales the figure is the base; commission or bonus comes on top."),
                ("What is included in the figure?", "The monthly amount in the offer: basic salary plus allowances. The visa, medical insurance and end-of-service gratuity are employer costs on top."),
                ("Why are the ranges so wide?", "Because the same title covers different jobs. Gulf experience, languages, company size and the scope of the role move the figure more than the title does."),
                ("Where do the numbers come from?", "These are the ranges we see in our own searches in 2026."),
                ("How do I get the exact range for my role?", "Send us the brief. One day later you get market analytics for your role: the salary range, the number of available candidates and a realistic timeline.")],
        "home": "Home",
    },
    "ru": {
        "title": "Зарплаты в ОАЭ 2026: вилки в Дубае по ролям | hrme",
        "desc": "Зарплаты в Дубае и ОАЭ в 2026 году: ассистенты, офис-менеджеры, продажи, бухгалтеры, финансовые менеджеры и CFO. Вилки в AED в месяц из наших поисков.",
        "h1": 'Зарплаты в ОАЭ <span class="hl">2026</span>',
        "sub": "Сколько платят работодатели в Дубае и Абу-Даби в 2026 году: месячные вилки в AED для ассистентов и офиса, продаж и финансов. Это вилки, которые мы видим в своих поисках, по каждой роли.",
        "alt": "hrme: зарплаты в ОАЭ 2026",
        "name": "Зарплаты в ОАЭ 2026",
        "answer": "В Дубае в 2026 году офис-менеджер зарабатывает AED 8,000-20,000 в месяц, executive ассистент AED 10,000-18,000, B2B-менеджер по продажам AED 12,000-20,000 плюс комиссия, бухгалтер AED 8,000-14,000, финансовый контролёр AED 18,000-35,000, CFO AED 60,000-90,000.",
        "col": "AED в месяц", "fee": "Наша фиксированная цена на эти роли: от AED {fee} за найм. Все роли направления: <a {st} href=\"/ru/{hub}/\">{name}</a>.",
        "moves_h2": 'Что двигает <span class="hl">зарплату</span>',
        "moves_intro": "За одной и той же должностью стоят очень разные работы. Четыре вещи влияют на цифру сильнее, чем название роли.",
        "moves": [("Опыт в Заливе", "Кандидат, который уже делал эту работу в ОАЭ, стоит дороже того, кто переезжает, и быстрее выходит на результат. Для большинства ролей за это стоит платить."),
                  ("Языки", "Арабский, русский, китайский или европейский язык в дополнение к английскому сужает рынок и добавляет к зарплате."),
                  ("Объём роли", "Размер компании, число юрлиц, команда в подчинении, охват региона. Контролёр одной компании и контролёр группы это разные бюджеты."),
                  ("Комиссия и бонус", "В продажах оклад только часть дохода. Низкий оклад без понятной схемы комиссии приводит кандидатов, которых больше никто не взял.")],
        "faq": [("Это зарплаты в месяц?", "Да. Все цифры месячные, в AED, для Дубая и Абу-Даби в 2026 году. В продажах указан оклад, комиссия или бонус идут сверху."),
                ("Что входит в цифру?", "Месячная сумма в оффере: базовая зарплата плюс надбавки. Виза, медицинская страховка и выходное пособие это расходы работодателя сверху."),
                ("Почему вилки такие широкие?", "Потому что за одной должностью стоят разные работы. Опыт в Заливе, языки, размер компании и объём роли влияют на цифру сильнее, чем название."),
                ("Откуда цифры?", "Это вилки, которые мы видим в своих поисках в 2026 году."),
                ("Как получить точную вилку под мою роль?", "Пришлите бриф. Через день вы получите аналитику рынка по вашей роли: вилку, число доступных кандидатов и реальный срок.")],
        "home": "Главная",
    },
}


def build(lang):
    t = Tpl(lang)
    x = T[lang]
    pre = "/" + L[lang]["pre"]

    sec0 = t.secs[0]
    sec0 = re.sub(r"<h1>.*?</h1>", lambda m: "<h1>%s</h1>" % x["h1"], sec0, flags=re.S)
    sec0 = re.sub(r'<p class="hero-sub">.*?</p>', lambda m: '<p class="hero-sub">%s</p>' % x["sub"], sec0, flags=re.S)

    out = sec0 + """<section style="padding:0 0 20px">
  <div class="wrap">
    <p class="ev-intro" style="max-width:900px;margin:0">%s</p>
  </div>
</section>

""" % x["answer"]

    for tb in TABLES:
        rows = ""
        for en, ru, rng, slug in tb["rows"]:
            label = en if lang == "en" else ru
            if slug:
                label = '<a style="color:#E7EAF3;text-decoration:underline" href="%s%s/">%s</a>' % (pre, slug, label)
            rows += ('<div class="an-row" style="grid-template-columns:1fr 1fr"><span class="k" style="font-size:13.5px;color:#E7EAF3">%s</span>'
                     '<span class="v">AED %s</span></div>') % (label, rng)
        fee = x["fee"].format(fee="{:,}".format(tb["fee"]), st=A_ST, hub=tb["hub"], name=tb[lang].lower() if lang == "en" else tb[lang][0].lower() + tb[lang][1:])
        out += """<section style="padding-top:60px">
  <div class="wrap">
    <span class="sec-label">&lt;%s&gt;</span>
    <div class="an-card" style="max-width:860px">
      <div class="ttl">%s &middot; %s</div>
      %s
    </div>
    <p class="ev-outro" style="margin-top:28px;max-width:860px">%s</p>
    <p class="ev-outro" style="margin-top:18px;max-width:860px">%s</p>
  </div>
</section>

""" % (tb[lang].lower(), tb[lang], x["col"], rows, tb["note"][lang], fee)

    steps = "\n".join('      <div class="pstep"><div class="pt"><span>/%02d</span><b>%s</b></div><p>%s</p></div>' % (i + 1, b, p)
                      for i, (b, p) in enumerate(x["moves"]))
    out += """<section>
  <div class="wrap">
    <div class="h2-linerow"><h2>%s</h2><span class="lr-bin">00000010</span><svg viewBox="0 0 700 60" preserveAspectRatio="none" fill="none"><path d="M0 50 H240 L290 8 H700" stroke="rgba(255,255,255,.85)" stroke-width="1.2"/></svg></div>
    <p class="ev-intro">%s</p>
    <div class="psteps">
%s
    </div>
    <div class="mid-cta"><a class="btn" href="%s">%s</a></div>
  </div>
</section>

""" % (x["moves_h2"], x["moves_intro"], steps, POP, re.search(r'<a class="btn" href="[^"]*">(.*?)</a>', t.an_side).group(1))

    items = "\n".join('      <div class="faq-item"><button class="faq-q">%s</button><div class="faq-a"><p>%s</p></div></div>' % (html.escape(q, quote=False), html.escape(a, quote=False))
                      for q, a in x["faq"])
    out += """<section>
  <div class="wrap">
    <div class="faq-wrap">
      <div class="h2-linerow" style="margin-bottom:60px"><h2 style="white-space:normal">%s</h2></div>
%s
    </div>
  </div>
</section>

""" % (t.h2[3], items)

    s = t.s[:t.c0] + out + t.s[t.c1:]
    s = s.replace(TPL_SLUG, SLUG).replace(TPL_POPUP, POP)
    s = s.replace('alt="%s"' % t.alt, 'alt="%s"' % html.escape(x["alt"], quote=True))
    title, desc = html.escape(x["title"], quote=True), html.escape(x["desc"], quote=True)
    s = re.sub(r"<title>.*?</title>", lambda m: "<title>%s</title>" % title, s, count=1, flags=re.S)
    for prop in ('name="description"', 'property="og:description"'):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % prop, lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in x["faq"]]}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": x["home"], "item": SITE + pre},
        {"@type": "ListItem", "position": 2, "name": x["name"], "item": "%s%s%s/" % (SITE, pre, SLUG)}]}
    ld = '<script type="application/ld+json">\n%s\n</script>\n<script type="application/ld+json">\n%s\n</script>' % (
        json.dumps(faq_ld, ensure_ascii=False), json.dumps(crumbs, ensure_ascii=False))
    s = re.sub(r'<script type="application/ld\+json">\s*\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', lambda m: ld, s, count=1, flags=re.S)
    assert '"BreadcrumbList"' in s
    write(os.path.join(PUB, L[lang]["pre"], SLUG, "index.html"), s)


def main():
    for lang in ("en", "ru"):
        build(lang)
    update_sitemap(["%s/%s/" % (SITE, SLUG), "%s/ru/%s/" % (SITE, SLUG)])
    update_redirects(["/" + SLUG, "/ru/" + SLUG])
    print("salary guide built")


if __name__ == "__main__":
    main()
