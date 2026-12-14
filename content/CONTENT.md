# hrme.ae blog: how articles are written and published

Author voice: Valeria Reutova, founder of hrme, a recruitment agency working in the UAE, Saudi Arabia and Europe. She writes the way she talks to a client in person.

## Voice rules (hard)
- Never use an em dash or en dash (— or –) anywhere in an article, title or description. Use a comma, colon or full stop.
- Direct, short sentences. No corporate language ("leverage", "seamless", "best-in-class", "in today's fast-paced world"). No motivational intros. Start with the owner's situation in the second sentence at the latest.
- Address the reader as "you". The reader is a business owner or managing director who is hiring in the UAE and is not an HR person.
- Numbers over adjectives. Every salary claim is a range in AED per month, with the level it applies to.
- Opinions are allowed and expected ("Take the experienced one. The reason is simple."). One clear recommendation per section.
- Examples are composite cases and must be labelled as such ("composite cases, details changed"). Never invent a named client or a quote from a real person.
- Mention Dubai, Abu Dhabi and the UAE naturally where there is something different to say about each. Never list emirates for keyword stuffing.
- Every article ends with a short "What to do now" section, then one paragraph inviting the reader to write to us (no hard sell), then an italic Saudi paragraph with a link to https://ksa.hrme.ae/ when the topic has a Saudi angle.
- Length: 900-1300 words in English, 5-7 min read. Russian version is a faithful translation in the same voice (informal "вы", no bureaucratic Russian), not a summary.
- Title: the owner's question answered, with the key promise, in sentence case. Description: 150-200 characters, concrete.

## Facts
- Salary and cost figures: check current public sources with web search (PayScale, Jooble, GulfTalent, Cooper Fitch, Robert Half, Hays Gulf salary guides, Indeed UAE) for the current year before writing, then give ranges a recruiter would quote. Do not cite the sources in the text, this is an experience article, but the ranges must be defensible.
- Rules and procedures (visas, MOHRE, probation, gratuity, insurance): verify with current official or reputable sources before stating them, and prefer "as of 2026" wording.
- Nothing about nationality is a stereotype or a joke. Differences in expectations are explained through home market, Gulf experience and visa situation.

## Structure of an article
1. Opening: the owner's situation in 2-4 sentences, then "Here is what we tell owners who ask us the same question."
2. 4-6 H2 sections, each answering one sub-question with a recommendation.
3. One `<blockquote><span>&lt;remember&gt;</span>...</blockquote>` with the one-line takeaway (RU: `&lt;запомните&gt;`).
4. One `<div class="pay">...</div>` block with salary ranges where relevant (use `<br>` between lines).
5. "Two typical stories" section with composite cases, when the topic allows.
6. "What to do now", invitation paragraph, Saudi italic paragraph.
7. Internal links: link to 1-2 existing articles where it is natural (see content/blog.json for slugs; EN path /blog/<slug>/, RU path /ru/blog/<slug>/).
8. Service links: every article links once or twice to the matching service page, in the text where it helps the reader, not in a list at the end. Use the role page when there is one (slugs are in content/roles/*.json, for example /office-manager-recruitment-dubai/, RU: /ru/office-manager-recruitment-dubai/), otherwise the hub page of the cluster (/assistants-recruitment-uae/, /sales-recruitment-uae/, /finance-recruitment-uae/). The plan entry notes name the pages and the search queries the article is written for: answer those queries directly in the first paragraphs and use their wording in the title or one H2, without stuffing.

## Publishing
1. Pick the first entry with `"status": "todo"` in content/plan.json.
2. Write content/articles/<slug>.json with: slug (kebab-case, English, 3-5 words), date (today, YYYY-MM-DD), min, image (/assets/blog/<name>.svg), en and ru blocks with tag, title, h1 (title with one `<span class="hl">...</span>` on the key phrase), desc, body (HTML: p, h2, strong, em, blockquote, div.pay, a). Tags in use: Sales/Продажи, Finance/Финансы, Fees/Стоимость, New office/Новый офис, Assistants/Ассистенты, Marketing/Маркетинг, Hiring/Найм, Russian-speaking/Русскоязычные, Europe/Европа.
3. Draw the cover: public/assets/blog/<name>.svg, viewBox 0 0 800 550, black background #0b0b0c, hand-drawn flat shapes in lime #d6fa54, blue #2a2ee0, white, black outlines stroke-width 6, one short monospace caption in caps. Unique per article, thematic, no text-heavy design. Look at the existing SVGs in that folder for the style.
4. Run: `python3 tools/new_article.py content/articles/<slug>.json && python3 tools/blog_index.py && python3 tools/blog_articles.py`
5. Add both URLs to public/sitemap.xml before `</urlset>` with `<lastmod>`.
6. Mark the plan entry: status "published", add date and slug.
7. Check: no em dashes in the new pages (`grep -c '—'` must only hit the one old CSS comment line, if any), titles and h1 correct in EN and RU, blog index lists the article first.
8. Commit and push to main. Cloudflare deploys in about a minute. Verify with curl that https://hrme.ae/blog/<slug>/ and https://hrme.ae/ru/blog/<slug>/ return 200 and the h1 is there.

## ksa.hrme.ae (Saudi Arabia) articles
The Saudi site lives in `ksa/` in the same repo (`ksa/public` is the site, deployed by its own Cloudflare worker gentle-truth-3c0c with deploy command `npx wrangler deploy -c ksa/wrangler.jsonc`). Languages: English and Arabic (no Russian).
- Plan: `ksa/content/plan.json`. Article files: `ksa/content/articles/<slug>.json` with en and ar blocks (tag, title, h1, desc, body), same fields as the UAE ones.
- Same voice rules as above. Currency SAR. Mention Riyadh, Jeddah and Dammam/Khobar naturally. Saudization is part of almost every hiring topic: check current MHRSD rules with search before stating any quota.
- Arabic is Modern Standard Arabic, clear and direct, a full translation in the same voice, not a summary. Tags: Sales/المبيعات, Hiring/التوظيف, Assistants/المساعدون, Marketing/التسويق, New office/مكتب جديد, Saudization/السعودة, Talent/المواهب.
- End with an italic paragraph linking the matching UAE article on https://hrme.ae/blog/ when one exists.
- Cover: `ksa/public/assets/blog/<name>.svg`, same style as the UAE covers.
- Build: `python3 ksa/tools/blog.py` (rebuilds all KSA article pages, both blog indexes, sitemap block and footer link). Then mark the plan entry published.
- Check: no em dashes, EN and AR title/h1 correct, then curl https://ksa.hrme.ae/blog/<slug>/ and https://ksa.hrme.ae/ar/blog/<slug>/ after push.

## Role pages (one page per role)
Pages like /accountant-recruitment-dubai/ and /ru/accountant-recruitment-dubai/ are built from `content/roles/<cluster>.json` (assistants, sales, finance) by `python3 tools/role_pages.py`. The script takes the page shell from /russian-speaking-accountant-dubai/, rebuilds every role page in EN and RU, links them from the hub page (between `<!-- role-links -->` markers), and adds them to sitemap.xml and _redirects.
- To add a role: add an entry to the cluster file (same fields as the existing ones, EN and RU), run the script, add the page to public/llms.txt, commit and push.
- Rules: the pages speak to employers, never to job seekers. Headings say "in the UAE" (RU: "в ОАЭ"), Dubai goes into the title and the text. No em or en dashes. Fees and salary ranges must match the hub page of the cluster. Cases: role pages show real hrme cases only, never "typical requests" or invented examples. The cases block is copied by the script from the hub page of the cluster as is. New cases are written by Valeria's team; do not write, change or relabel cases yourself.
- Role pages stay out of the top menus. They are linked only from the hub page, from each other and from articles.
- New and changed pages are sent to Bing and Yandex automatically after every push (tools/indexnow.py, GitHub Action "IndexNow").
- Phone on the site: +971 56 284 7783 (footer of every page, About page, llms.txt, EmploymentAgency markup). No legal entity details on the site for now.
- After adding URLs to public/sitemap.xml run `python3 tools/sitemap_fix.py`: it adds the EN/RU alternates and missing lastmod dates.
- Salary guide (/salary-guide-uae-2026/, EN and RU) is built by `cd tools && python3 salary_guide.py`. Its figures are kept in that script and must match the hub and role pages; change them together. Salary articles in the blog should link to it.
