#!/usr/bin/env python3
"""Builds the static noorania.org site into docs/ from data/lessons.json.

Run:  python3 build.py
GitHub Pages serves docs/ as-is. Paths match the old Google Sites addresses
(/lesson-1 ... /lesson-17) so existing search rankings carry over.
"""
import html
import json
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
SITE = "https://www.noorania.org"
SITE_NAME = "القاعدة النورانية"

GA_ID = "G-FK8Z8PG734"  # the Analytics tag the Google Sites version already loaded
APPLE_ID = "6804581435"
APPLE_PT = ""  # App Store Connect provider token; ct= is only counted when pt is set
PLAY_ID = "com.flycats.noorania_app"
SUPPORT_EMAIL = "zayedalcatel@gmail.com"
PRIVACY_URL = "https://mostafazayed.github.io/noorania/privacy.html"
TERMS_URL = "https://mostafazayed.github.io/noorania/terms.html"
SUPPORT_URL = "https://mostafazayed.github.io/noorania/support.html"

# Old Google Sites addresses that are not lessons.
OLD_HOME_SLUG = "القاعدة-النورانية-دروس-تعليم-القراءة-بالنطق-الصحيح-مرئي-وتفاعلي"
PRIVACY_SLUG = "سياسة-الخصوصية-privacy-policy"
TERMS_SLUG = "شروط-الاستخدام-terms-of-service"
CONTACT_SLUG = "اتصل-بنا-contact-us"
# Older lesson addresses Google still shows (Search Console, Dec 2026).
LEGACY_LESSON_SLUGS = {"الدرس-الخامس": 5}

ORDINALS = ["الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن",
            "التاسع", "العاشر", "الحادي عشر", "الثاني عشر", "الثالث عشر", "الرابع عشر",
            "الخامس عشر", "السادس عشر", "السابع عشر"]


def esc(text):
    return html.escape(text, quote=True)


def apple_link(campaign):
    params = f"?ct={campaign}"
    if APPLE_PT:
        params = f"?pt={APPLE_PT}&ct={campaign}"
    return f"https://apps.apple.com/app/id{APPLE_ID}{params}"


def play_link(campaign):
    referrer = quote(f"utm_source=noorania_site&utm_medium=web&utm_campaign={campaign}", safe="")
    return f"https://play.google.com/store/apps/details?id={PLAY_ID}&referrer={referrer}"


def page(*, path, title, description, body, image=None, breadcrumb=None, extra_head="", wide=False):
    canonical = SITE + ("/" if path == "" else "/" + quote(path))
    og_image = image or f"{SITE}/assets/icon-512.png"
    ld = []
    if breadcrumb:
        ld.append({
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
                for i, (name, url) in enumerate(breadcrumb)
            ],
        })
    ld_html = "".join(
        f'<script type="application/ld+json">{json.dumps(item, ensure_ascii=False)}</script>\n'
        for item in ld
    )
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="ar_AR">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-itunes-app" content="app-id={APPLE_ID}">
<link rel="icon" href="/assets/icon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&family=Noto+Naskh+Arabic:wght@400;600&display=swap">
<link rel="stylesheet" href="/assets/style.css">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>
{ld_html}{extra_head}</head>
<body>
<header class="site-header"><div class="inner">
  <a class="brand" href="/"><img src="/assets/icon-180.png" alt="" width="36" height="36">{SITE_NAME}</a>
  <a class="header-cta" href="/#app">📱 التطبيق</a>
</div></header>
<main{' class="wide"' if wide else ''}>
{body}
</main>
<footer class="site-footer"><div class="inner">
  <a href="/">الفهرس</a>
  <a href="/{CONTACT_SLUG}">اتصل بنا</a>
  <a href="{PRIVACY_URL}">سياسة الخصوصية</a>
  <a href="{TERMS_URL}">شروط الاستخدام</a>
  <span class="disclaimer">موقع تعليمي مستقل لشرح دروس القاعدة النورانية، غير تابع للمؤلف أو الناشر.</span>
</div></footer>
</body>
</html>
"""


def app_cta(campaign, heading_tag="h3", heading="📱 تدرب بشكل تفاعلي عبر تطبيق الأندرويد والآيفون",
            text="للاستماع المباشر لنطق كل حرف بمفرده وتكراره بدون إنترنت، حمل تطبيقنا مجاناً.",
            play_label="🚀 تحميل التطبيق من متجر بلاي", apple_label="🍎 تحميل التطبيق من App Store"):
    return f"""<section class="app-cta" id="app">
  <{heading_tag}>{heading}</{heading_tag}>
  <p>{text}</p>
  <a class="store-btn play" href="{esc(play_link(campaign))}">{play_label}</a>
  <a class="store-btn apple" href="{esc(apple_link(campaign))}">{apple_label}</a>
</section>"""


def lesson_page(lesson, lessons):
    n = lesson["n"]
    prev_l = next((x for x in lessons if x["n"] == n - 1), None)
    next_l = next((x for x in lessons if x["n"] == n + 1), None)
    learn_heading = lesson.get("learnHeading", "ماذا نتعلم في هذا الدرس؟")
    note_icon = lesson.get("noteIcon", "⚠️")
    note_label = lesson.get("noteLabel", "ملاحظة أدائية هامة:")

    if prev_l:
        prev_html = f'<a class="prev" href="/lesson-{n - 1}">⬅️ الدرس السابق ({esc(lesson["prevLabel"])})</a>'
    else:
        prev_html = '<span class="edge">⬅️ بداية الدورة</span>'
    if next_l:
        label = "الدرس التالي والأخير" if next_l["n"] == len(lessons) else "الدرس التالي"
        next_html = f'<a class="next" href="/lesson-{n + 1}">{label} ({esc(lesson["nextLabel"])}) ➡️</a>'
    else:
        next_html = '<span class="edge done">🎉 تم بحمد الله ختم الدروس</span>'

    body = f"""<section class="hero">
  <span class="badge">القاعدة النورانية التفاعلية</span>
  <h1>{esc(lesson["title"])}</h1>
  <p>{esc(lesson["subtitle"])}</p>
</section>

<section class="card">
  <h2>💡 {esc(learn_heading)}</h2>
  <p>{lesson["learn"]}</p>
  <div class="note">
    <strong>{note_icon} {esc(note_label)}</strong>
    {esc(lesson["note"])}
  </div>
</section>

<section class="card video-card">
  <h2>📺 {esc(lesson["videoHeading"])}</h2>
  <div class="video">
    <iframe src="https://www.youtube.com/embed/{lesson["video"]}?rel=0" title="{esc(lesson["videoTitle"])}" loading="lazy"
      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
      referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
  </div>
</section>

<nav class="lesson-nav" aria-label="التنقل بين الدروس">
  {prev_html}
  <a class="home" href="/">🏠 الفهرس الرئيسي</a>
  {next_html}
</nav>

{app_cta(f"site_l{n}")}"""

    return page(
        path=f"lesson-{n}",
        title=f"{lesson['title']} | {SITE_NAME}",
        description=f"{lesson['subtitle']}. شرح الدرس {ORDINALS[n - 1]} من القاعدة النورانية بالفيديو مع طريقة الهجاء الصحيحة.",
        body=body,
        image=f"https://i.ytimg.com/vi/{lesson['video']}/hqdefault.jpg",
        breadcrumb=[(SITE_NAME, SITE + "/"), (lesson["title"], f"{SITE}/lesson-{n}")],
    )


def index_page(lessons):
    cards = "\n".join(
        f"""  <a href="/lesson-{x['n']}">
    <div class="num">الدرس {x['n']:02d}</div>
    <h2>{esc(x['short'])}</h2>
  </a>"""
        for x in lessons
    )
    body = f"""<section class="hero">
  <h1>📖 الفهرس الشامل لدروس القاعدة النورانية</h1>
  <p>تعلّم القاعدة النورانية من الصفر بالنطق الصحيح: حروف الهجاء، الحركات، التنوين، المدود، الشدة والسكون، مع شرح مرئي وتدريبات تفاعلية.
اختر الدرس لبدء التعلم بالنطق الصحيح ومتابعة الشرح المرئي والتفاعلي</p>
</section>

<section class="lesson-grid" aria-label="دروس القاعدة النورانية">
{cards}
</section>

{app_cta("site_home", heading_tag="h2",
         heading="📱 تطبيق القاعدة النورانية للأندرويد والآيفون",
         text="للحصول على تجربة تعليمية متكاملة مع إمكانية الاستماع الفردي لكل حرف ونطق الكلمات بدون إنترنت، حمل تطبيقنا الآن.",
         play_label="🚀 تحميل التطبيق مجاناً من متجر بلاي",
         apple_label="🍎 تحميل التطبيق مجاناً من App Store")}"""

    website_ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "url": SITE + "/",
        "inLanguage": "ar",
    }
    extra = f'<script type="application/ld+json">{json.dumps(website_ld, ensure_ascii=False)}</script>\n'
    return page(
        path="",
        title="دروس القاعدة النورانية بالنطق الصحيح | شرح مرئي وتفاعلي",
        description="تعلّم القاعدة النورانية من الصفر بالنطق الصحيح: حروف الهجاء، الحركات، التنوين، المدود، الشدة والسكون، مع شرح مرئي وتدريبات تفاعلية في 17 درساً.",
        body=body,
        extra_head=extra,
        wide=True,
    )


def contact_page():
    body = f"""<section class="hero">
  <h1>اتصل بنا</h1>
  <p>لأي سؤال عن الدروس أو التطبيق، أو لاقتراح تحسين</p>
</section>
<section class="card">
  <h2>✉️ البريد الإلكتروني</h2>
  <p>راسلنا على <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>، وسنرد عليك في أقرب وقت بإذن الله.</p>
  <p>للدعم الفني للتطبيق: <a href="{SUPPORT_URL}">صفحة الدعم</a>.</p>
</section>
{app_cta("site_contact")}"""
    return page(path=CONTACT_SLUG, title=f"اتصل بنا | {SITE_NAME}",
                description="تواصل معنا بخصوص دروس القاعدة النورانية أو تطبيق القاعدة النورانية.",
                body=body)


def redirect_page(target, title):
    """A page that sends the visitor (and search engines, via canonical) to target."""
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<link rel="canonical" href="{target}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body><p><a href="{target}">{esc(title)}</a></p></body>
</html>
"""


def not_found_page():
    body = f"""<section class="hero">
  <h1>الصفحة غير موجودة</h1>
  <p>ربما تغيّر عنوان الصفحة. اختر الدرس من الفهرس.</p>
</section>
<p style="text-align:center"><a class="store-btn apple" href="/">🏠 الفهرس الرئيسي</a></p>"""
    return page(path="404", title=f"الصفحة غير موجودة | {SITE_NAME}",
                description="الصفحة غير موجودة.", body=body,
                extra_head='<meta name="robots" content="noindex">\n')


def sitemap(lessons):
    urls = [SITE + "/"] + [f"{SITE}/lesson-{x['n']}" for x in lessons] + [f"{SITE}/{quote(CONTACT_SLUG)}"]
    items = "\n".join(f"  <url><loc>{u}</loc></url>" for u in urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{items}
</urlset>
"""


def main():
    lessons = json.loads((ROOT / "data" / "lessons.json").read_text(encoding="utf-8"))
    lessons.sort(key=lambda x: x["n"])
    assert [x["n"] for x in lessons] == list(range(1, 18)), "expected lessons 1..17"
    for x in lessons:
        missing = [k for k in ("title", "subtitle", "learn", "note", "video") if not x.get(k)]
        assert not missing, f"lesson {x['n']} is missing {missing}"

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (ROOT / "assets").iterdir():
        shutil.copy(f, OUT / "assets" / f.name)

    def write(name, text):
        (OUT / name).write_text(text, encoding="utf-8")

    write("index.html", index_page(lessons))
    for x in lessons:
        write(f"lesson-{x['n']}.html", lesson_page(x, lessons))
    write(f"{CONTACT_SLUG}.html", contact_page())
    write(f"{OLD_HOME_SLUG}.html", redirect_page(SITE + "/", SITE_NAME))
    write(f"{PRIVACY_SLUG}.html", redirect_page(PRIVACY_URL, "سياسة الخصوصية"))
    write(f"{TERMS_SLUG}.html", redirect_page(TERMS_URL, "شروط الاستخدام"))
    for slug, n in LEGACY_LESSON_SLUGS.items():
        write(f"{slug}.html", redirect_page(f"{SITE}/lesson-{n}", f"الدرس {ORDINALS[n - 1]}"))
    write("404.html", not_found_page())
    write("sitemap.xml", sitemap(lessons))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("CNAME", "www.noorania.org\n")
    write(".nojekyll", "")
    print(f"built {len(list(OUT.glob('*.html')))} pages into {OUT}")


if __name__ == "__main__":
    main()
