#!/usr/bin/env python3
"""Builds the static noorania.org site into docs/.

Run:  python3 build.py
GitHub Pages serves docs/ as-is.

Content comes from two places:
  data/lessons.json  the owner's Arabic lesson pages (from the old Google Sites), served at /lesson-N
  the iOS app        lesson explanations in 15 languages and the app's own UI translations
                     (../nooraniaios/Noorania/Resources/Content, Localizable.xcstrings, store texts)
Arabic pages show the owner's text followed by the app's detailed explanation. Every other language
is served at /<lang>/lesson-N from the app's explanation alone. Nothing here is translated by hand
except the short labels in LANG_EXTRA.
"""
import hashlib
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
APP = ROOT.parent / "nooraniaios"
APP_CONTENT = APP / "Noorania" / "Resources" / "Content"
APP_STRINGS = APP / "Noorania" / "Localizable.xcstrings"
STORE_TEXTS = APP / "store" / "appstore" / "appstore-texts.json"

SITE = "https://www.noorania.org"
GA_ID = "G-FK8Z8PG734"  # the Analytics tag the Google Sites version already loaded
APPLE_ID = "6804581435"
APPLE_PT = "129351695"  # App Store Connect provider token (Analytics > Campaigns)
PLAY_ID = "com.flycats.noorania_app"
SUPPORT_EMAIL = "mostafa@noorania.org"
PRIVACY_URL = "https://mostafazayed.github.io/noorania/privacy.html"
TERMS_URL = "https://mostafazayed.github.io/noorania/terms.html"
SUPPORT_URL = "https://mostafazayed.github.io/noorania/support.html"

OLD_HOME_SLUG = "القاعدة-النورانية-دروس-تعليم-القراءة-بالنطق-الصحيح-مرئي-وتفاعلي"
PRIVACY_SLUG = "سياسة-الخصوصية-privacy-policy"
TERMS_SLUG = "شروط-الاستخدام-terms-of-service"
CONTACT_SLUG = "اتصل-بنا-contact-us"
LEGACY_LESSON_SLUGS = {"الدرس-الخامس": 5}

AR_ORDINALS = ["الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن",
               "التاسع", "العاشر", "الحادي عشر", "الثاني عشر", "الثالث عشر", "الرابع عشر",
               "الخامس عشر", "السادس عشر", "السابع عشر"]

BASE_FONTS = "family=IBM+Plex+Sans+Arabic:wght@400;600;700&family=Noto+Naskh+Arabic:wght@400;600"

# Per-language settings that the app does not hold: page direction, the script's font, the
# method's name, and the native name shown in the language list.
# brand: the method's name as the App Store listing in that language spells it.
LANG_EXTRA = {
    "ar": {"native": "العربية", "dir": "rtl", "xc": "ar", "brand": "القاعدة النورانية", "font": None},
    "en": {"native": "English", "dir": "ltr", "xc": "en", "brand": "Noorani Qaida", "font": None},
    "ur": {"native": "اردو", "dir": "rtl", "xc": "ur", "brand": "نورانی قاعدہ", "font": ("Noto Nastaliq Urdu", "family=Noto+Nastaliq+Urdu:wght@400;600")},
    "bn": {"native": "বাংলা", "dir": "ltr", "xc": "bn", "brand": "নূরানী কায়দা", "font": ("Noto Sans Bengali", "family=Noto+Sans+Bengali:wght@400;600")},
    "hi": {"native": "हिन्दी", "dir": "ltr", "xc": "hi", "brand": "नूरानी क़ायदा", "font": ("Noto Sans Devanagari", "family=Noto+Sans+Devanagari:wght@400;600")},
    "fr": {"native": "Français", "dir": "ltr", "xc": "fr", "brand": "Qaida Nourania", "font": None},
    "id": {"native": "Bahasa Indonesia", "dir": "ltr", "xc": "id", "brand": "Qaidah Nuraniyah", "font": None},
    "ms": {"native": "Bahasa Melayu", "dir": "ltr", "xc": "ms", "brand": "Qaedah Nuraniyah", "font": None},
    "tr": {"native": "Türkçe", "dir": "ltr", "xc": "tr", "brand": "Elif Ba", "font": None},
    "de": {"native": "Deutsch", "dir": "ltr", "xc": "de", "brand": "Noorani Qaida", "font": None},
    "es": {"native": "Español", "dir": "ltr", "xc": "es", "brand": "Qaida Nurania", "font": None},
    "ru": {"native": "Русский", "dir": "ltr", "xc": "ru", "brand": "Нурания Каида", "font": ("Noto Sans", "family=Noto+Sans:wght@400;600")},
    "fa": {"native": "فارسی", "dir": "rtl", "xc": "fa", "brand": "قاعده نورانیه", "font": ("Vazirmatn", "family=Vazirmatn:wght@400;600")},
    "sw": {"native": "Kiswahili", "dir": "ltr", "xc": "sw", "brand": "Noorani Qaida", "font": None},
    "zh": {"native": "中文", "dir": "ltr", "xc": "zh-Hans", "brand": "努拉尼字母课", "font": ("Noto Sans SC", "family=Noto+Sans+SC:wght@400;600")},
}
LANG_ORDER = list(LANG_EXTRA)

SECTIONS = [  # (explanation field, xcstrings key, list?)
    ("simpleExplanation", "explanation_section_simple", False),
    ("learningSteps", "explanation_section_steps", True),
    ("pronunciationTips", "explanation_section_pronunciation_tips", True),
    ("commonMistakes", "explanation_section_common_mistakes", True),
    ("parentTeacherTips", "explanation_section_parent_tips", True),
    ("quickExercise", "explanation_section_exercise", False),
    ("masteryCriteria", "explanation_section_mastery", False),
    ("shortSummary", "explanation_section_summary", False),
]

DISCLAIMER_AR = "موقع تعليمي مستقل لشرح دروس القاعدة النورانية، غير تابع للمؤلف أو الناشر."
DISCLAIMER_OTHER = "An independent site that explains the Noorani Qaida lessons. Not affiliated with the author or publisher."


def esc(text):
    return html.escape(text, quote=True)


def rich(text):
    """Escapes app text and marks «Arabic» examples so they get the naskh face."""
    out = esc(text)
    out = re.sub(r"«([^»]*)»", r'«<span lang="ar" dir="rtl">\1</span>»', out)
    # Latin transliterations inside right-to-left text, e.g. "(Al-Ḥurūf Al-Mufardah)"
    out = re.sub(r"\(([A-Za-z][^()]*)\)", r'<bdi dir="ltr">(\1)</bdi>', out)
    return out


def paragraphs(text):
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    return "\n".join(f"<p>{rich(p).replace(chr(10), '<br>')}</p>" for p in parts)


def apple_link(campaign):
    # The shape App Store Connect's "Generate Campaign Link" produces.
    return f"https://apps.apple.com/app/apple-store/id{APPLE_ID}?pt={APPLE_PT}&ct={campaign}&mt=8"


def play_link(campaign):
    referrer = quote(f"utm_source=noorania_site&utm_medium=web&utm_campaign={campaign}", safe="")
    return f"https://play.google.com/store/apps/details?id={PLAY_ID}&referrer={referrer}"


def url_for(path):
    return SITE + ("/" if path == "" else "/" + quote(path))


def prefix(lang):
    return "" if lang == "ar" else f"{lang}/"


def lesson_path(lang, n):
    return f"{prefix(lang)}lesson-{n}"


class Strings:
    """The app's own UI translations (Localizable.xcstrings)."""

    def __init__(self):
        self.data = json.loads(APP_STRINGS.read_text(encoding="utf-8"))["strings"]

    def get(self, key, lang):
        xc = LANG_EXTRA[lang]["xc"]
        loc = self.data[key].get("localizations", {})
        value = (loc.get(xc) or loc.get("en") or {}).get("stringUnit", {}).get("value")
        return value or key

    def lesson_label(self, lang, n):
        return self.get("lessonNumber", lang).replace("%1$lld", str(n))


def head(lang, title, description, path, alternates, image, extra_head, css_version):
    canonical = url_for(path)
    fonts = BASE_FONTS
    if LANG_EXTRA[lang]["font"]:
        fonts += "&" + LANG_EXTRA[lang]["font"][1]
    alt_html = ""
    if alternates:
        for code in LANG_ORDER:
            if code in alternates:
                hl = "zh-Hans" if code == "zh" else code
                alt_html += f'<link rel="alternate" hreflang="{hl}" href="{url_for(alternates[code])}">\n'
        alt_html += f'<link rel="alternate" hreflang="x-default" href="{url_for(alternates["ar"])}">\n'
    return f"""<!doctype html>
<html lang="{'zh-Hans' if lang == 'zh' else lang}" dir="{LANG_EXTRA[lang]['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
{alt_html}<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(LANG_EXTRA[lang]['brand'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{image or SITE + '/assets/icon-512.png'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-itunes-app" content="app-id={APPLE_ID}">
<link rel="icon" href="/assets/icon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap">
<link rel="stylesheet" href="/assets/style.css?v={css_version}">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>
{extra_head}</head>"""


def page(ctx, *, lang, path, title, description, body, alternates=None, image=None, breadcrumb=None,
         extra_head="", wide=False):
    st = ctx["strings"]
    if breadcrumb:
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": name, "item": url}
                                  for i, (name, url) in enumerate(breadcrumb)]}
        extra_head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' + extra_head
    font = LANG_EXTRA[lang]["font"]
    body_style = f' style="--script-font: \'{font[0]}\'"' if font else ""
    home = "/" + prefix(lang)
    langs_html = ""
    if alternates:
        links = []
        for code in LANG_ORDER:
            if code in alternates and code != lang:
                hl = "zh-Hans" if code == "zh" else code
                links.append(f'<a href="/{quote(alternates[code])}" hreflang="{hl}" lang="{hl}">{LANG_EXTRA[code]["native"]}</a>')
        langs_html = f'<nav class="languages" id="languages" aria-label="Languages">🌐 {" · ".join(links)}</nav>'
    privacy = st.get("store_legal_privacy", lang)
    terms = st.get("store_legal_terms", lang)
    contact = (f'<a href="/{quote(CONTACT_SLUG)}">اتصل بنا</a>' if lang == "ar"
               else f'<a href="mailto:{SUPPORT_EMAIL}">✉️ {SUPPORT_EMAIL}</a>')
    disclaimer = DISCLAIMER_AR if lang == "ar" else DISCLAIMER_OTHER
    return f"""{head(lang, title, description, path, alternates, image, extra_head, ctx['css_version'])}
<body{body_style}>
<header class="site-header"><div class="inner">
  <a class="brand" href="{home}"><img src="/assets/icon-180.png" alt="" width="36" height="36">{esc(LANG_EXTRA[lang]['brand'])}</a>
  <div class="header-actions">
    {'<a class="lang-link" href="#languages" aria-label="Languages">🌐</a>' if alternates else ''}
    <a class="header-cta" href="{home}#app">📱 {esc(st.get('startPronunciationPractice', lang))}</a>
  </div>
</div></header>
<main{' class="wide"' if wide else ''}>
{body}
</main>
<footer class="site-footer"><div class="inner">
  {langs_html}
  <a href="{home}">{esc(st.get('viewAllLessons', lang))}</a>
  {contact}
  <a href="{PRIVACY_URL}">{esc(privacy)}</a>
  <a href="{TERMS_URL}">{esc(terms)}</a>
  <span class="disclaimer">{esc(disclaimer)}</span>
</div></footer>
</body>
</html>
"""


def app_cta(ctx, lang, campaign, heading=None, text=None):
    st = ctx["strings"]
    if lang == "ar":
        heading = heading or "📱 تدرب بشكل تفاعلي عبر تطبيق الأندرويد والآيفون"
        text = text or "للاستماع المباشر لنطق كل حرف بمفرده وتكراره بدون إنترنت، حمل تطبيقنا مجاناً."
        play, apple = "🚀 تحميل التطبيق من متجر بلاي", "🍎 تحميل التطبيق من App Store"
    else:
        heading = heading or "📱 " + st.get("startPronunciationPractice", lang)
        text = text or ctx["promo"].get(lang) or st.get("onboardingPracticeDesc", lang)
        play, apple = "▶ Google Play", " App Store"
    return f"""<section class="app-cta" id="app">
  <h2>{esc(heading)}</h2>
  <p>{esc(text)}</p>
  <a class="store-btn play" href="{esc(play_link(campaign))}">{play}</a>
  <a class="store-btn apple" href="{esc(apple_link(campaign))}">{apple}</a>
</section>"""


def explanation_cards(ctx, lang, ex):
    st = ctx["strings"]
    cards = []
    for field, key, is_list in SECTIONS:
        value = ex.get(field)
        if not value:
            continue
        if is_list:
            tag = "ol" if field == "learningSteps" else "ul"
            items = "\n".join(f"<li>{rich(v).replace(chr(10), '<br>')}</li>" for v in value)
            inner = f"<{tag}>\n{items}\n</{tag}>"
        else:
            inner = paragraphs(value)
        cards.append(f'<section class="card explain">\n  <h2>{esc(st.get(key, lang))}</h2>\n  {inner}\n</section>')
    return "\n".join(cards)


def topic_of(title):
    for sep in (":", "："):
        if sep in title:
            return title.split(sep, 1)[1].strip()
    return title


def video_card(heading, video, title):
    return f"""<section class="card video-card">
  <h2>📺 {esc(heading)}</h2>
  <div class="video">
    <iframe src="https://www.youtube.com/embed/{video}?rel=0" title="{esc(title)}" loading="lazy"
      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
      referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
  </div>
</section>"""


def nav(ctx, lang, n, count, prev_label=None, next_label=None):
    st = ctx["strings"]
    pre = "/" + prefix(lang)
    rtl = LANG_EXTRA[lang]["dir"] == "rtl"
    back, fwd = ("➡️", "⬅️") if rtl else ("←", "→")
    if lang == "ar":
        back, fwd = "⬅️", "➡️"  # the owner's original arrows
    if n > 1:
        label = prev_label or st.lesson_label(lang, n - 1)
        prev_text = f"الدرس السابق ({prev_label})" if lang == "ar" else f"{st.get('previous', lang)}: {label}"
        prev_html = f'<a class="prev" href="{pre}lesson-{n - 1}">{back} {esc(prev_text)}</a>'
    else:
        prev_html = f'<span class="edge">{back} {"بداية الدورة" if lang == "ar" else esc(st.lesson_label(lang, 1))}</span>'
    if n < count:
        if lang == "ar":
            lead = "الدرس التالي والأخير" if n + 1 == count else "الدرس التالي"
            next_text = f"{lead} ({next_label})"
        else:
            next_text = f"{st.get('nextLesson', lang)}: {st.lesson_label(lang, n + 1)}"
        next_html = f'<a class="next" href="{pre}lesson-{n + 1}">{esc(next_text)} {fwd}</a>'
    else:
        done = "🎉 تم بحمد الله ختم الدروس" if lang == "ar" else "🎉"
        next_html = f'<span class="edge done">{done}</span>'
    home_label = "🏠 الفهرس الرئيسي" if lang == "ar" else "🏠 " + st.get("viewAllLessons", lang)
    return f"""<nav class="lesson-nav">
  {prev_html}
  <a class="home" href="{pre}">{esc(home_label)}</a>
  {next_html}
</nav>"""


def arabic_lesson(ctx, lesson, alternates):
    n = lesson["n"]
    ex = ctx["explanations"]["ar"][str(n)]
    body = f"""<section class="hero">
  <span class="badge">القاعدة النورانية التفاعلية</span>
  <h1>{esc(lesson["title"])}</h1>
  <p>{esc(lesson["subtitle"])}</p>
</section>

<section class="card">
  <h2>💡 {esc(lesson.get("learnHeading", "ماذا نتعلم في هذا الدرس؟"))}</h2>
  <p>{lesson["learn"]}</p>
  <div class="note">
    <strong>{lesson.get("noteIcon", "⚠️")} {esc(lesson.get("noteLabel", "ملاحظة أدائية هامة:"))}</strong>
    {esc(lesson["note"])}
  </div>
</section>

{video_card(lesson["videoHeading"], lesson["video"], lesson["videoTitle"])}

{explanation_cards(ctx, "ar", ex)}

{nav(ctx, "ar", n, 17, lesson["prevLabel"], lesson["nextLabel"])}

{app_cta(ctx, "ar", f"site_l{n}")}"""
    return page(ctx, lang="ar", path=lesson_path("ar", n),
                title=f"{lesson['title']} | القاعدة النورانية",
                description=f"{lesson['subtitle']}. شرح الدرس {AR_ORDINALS[n - 1]} من القاعدة النورانية بالفيديو مع طريقة الهجاء الصحيحة.",
                body=body, alternates=alternates,
                image=f"https://i.ytimg.com/vi/{lesson['video']}/hqdefault.jpg",
                breadcrumb=[("القاعدة النورانية", SITE + "/"), (lesson["title"], url_for(lesson_path("ar", n)))])


def other_lesson(ctx, lang, n, video, alternates):
    st = ctx["strings"]
    ex = ctx["explanations"][lang][str(n)]
    brand = LANG_EXTRA[lang]["brand"]
    topic = topic_of(ex["title"])
    label = st.lesson_label(lang, n)
    h1 = f"{brand} – {label}: {topic}"
    summary = ex.get("shortSummary") or ex.get("objective", "")
    body = f"""<section class="hero">
  <span class="badge">{esc(brand)} · {esc(label)}</span>
  <h1>{rich(topic)}</h1>
  <p>{rich(ex.get("objective", ""))}</p>
</section>

{video_card(label, video, f"{brand} {label}")}

{explanation_cards(ctx, lang, ex)}

{nav(ctx, lang, n, 17)}

{app_cta(ctx, lang, f"site_{lang}_l{n}")}"""
    return page(ctx, lang=lang, path=lesson_path(lang, n), title=h1,
                description=summary[:300], body=body, alternates=alternates,
                image=f"https://i.ytimg.com/vi/{video}/hqdefault.jpg",
                breadcrumb=[(brand, url_for(prefix(lang))), (h1, url_for(lesson_path(lang, n)))])


def arabic_index(ctx, lessons, alternates):
    cards = "\n".join(
        f"""  <a href="/lesson-{x['n']}">
    <div class="num">الدرس {x['n']:02d}</div>
    <h2>{esc(x['short'])}</h2>
  </a>""" for x in lessons)
    body = f"""<section class="hero">
  <h1>📖 الفهرس الشامل لدروس القاعدة النورانية</h1>
  <p>تعلّم القاعدة النورانية من الصفر بالنطق الصحيح: حروف الهجاء، الحركات، التنوين، المدود، الشدة والسكون، مع شرح مرئي وتدريبات تفاعلية.
اختر الدرس لبدء التعلم بالنطق الصحيح ومتابعة الشرح المرئي والتفاعلي</p>
</section>

<section class="lesson-grid" aria-label="دروس القاعدة النورانية">
{cards}
</section>

{app_cta(ctx, "ar", "site_home", heading="📱 تطبيق القاعدة النورانية للأندرويد والآيفون",
         text="للحصول على تجربة تعليمية متكاملة مع إمكانية الاستماع الفردي لكل حرف ونطق الكلمات بدون إنترنت، حمل تطبيقنا الآن.")}"""
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "القاعدة النورانية",
          "url": SITE + "/", "inLanguage": "ar"}
    return page(ctx, lang="ar", path="", title="دروس القاعدة النورانية بالنطق الصحيح | شرح مرئي وتفاعلي",
                description="تعلّم القاعدة النورانية من الصفر بالنطق الصحيح: حروف الهجاء، الحركات، التنوين، المدود، الشدة والسكون، مع شرح مرئي وتدريبات تفاعلية في 17 درساً.",
                body=body, alternates=alternates, wide=True,
                extra_head=f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')


def other_index(ctx, lang, alternates):
    st = ctx["strings"]
    brand = LANG_EXTRA[lang]["brand"]
    pre = "/" + prefix(lang)
    cards = "\n".join(
        f"""  <a href="{pre}lesson-{n}">
    <div class="num">{esc(st.lesson_label(lang, n))}</div>
    <h2>{rich(topic_of(ctx['explanations'][lang][str(n)]['title']))}</h2>
  </a>""" for n in range(1, 18))
    store = ctx["store"].get(lang, {})
    title = store.get("name") or brand
    intro = store.get("subtitle") or st.get("learn_lessons_title", lang)
    body = f"""<section class="hero">
  <h1>📖 {esc(title)}</h1>
  <p>{esc(intro)}</p>
</section>

<section class="lesson-grid" aria-label="{esc(st.get('learn_lessons_title', lang))}">
{cards}
</section>

{app_cta(ctx, lang, f"site_{lang}_home")}"""
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": brand,
          "url": url_for(prefix(lang)), "inLanguage": lang}
    desc = ctx["promo"].get(lang) or st.get("onboardingPracticeDesc", lang)
    return page(ctx, lang=lang, path=prefix(lang), title=f"{title} – {st.get('learn_lessons_title', lang)}",
                description=desc, body=body, alternates=alternates, wide=True,
                extra_head=f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')


def contact_page(ctx):
    body = f"""<section class="hero">
  <h1>اتصل بنا</h1>
  <p>لأي سؤال عن الدروس أو التطبيق، أو لاقتراح تحسين</p>
</section>
<section class="card">
  <h2>✉️ البريد الإلكتروني</h2>
  <p>راسلنا على <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>، وسنرد عليك في أقرب وقت بإذن الله.</p>
  <p>للدعم الفني للتطبيق: <a href="{SUPPORT_URL}">صفحة الدعم</a>.</p>
</section>
{app_cta(ctx, "ar", "site_contact")}"""
    return page(ctx, lang="ar", path=CONTACT_SLUG, title="اتصل بنا | القاعدة النورانية",
                description="تواصل معنا بخصوص دروس القاعدة النورانية أو تطبيق القاعدة النورانية.", body=body)


def redirect_page(target, title):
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


def not_found_page(ctx):
    body = """<section class="hero">
  <h1>الصفحة غير موجودة · Page not found</h1>
  <p>ربما تغيّر عنوان الصفحة. اختر الدرس من الفهرس.</p>
</section>
<p style="text-align:center"><a class="store-btn apple" href="/">🏠 الفهرس الرئيسي</a> <a class="store-btn play" href="/en/">All lessons</a></p>"""
    return page(ctx, lang="ar", path="404", title="الصفحة غير موجودة | Page not found",
                description="الصفحة غير موجودة.", body=body,
                extra_head='<meta name="robots" content="noindex">\n')


def smart_link_page(ctx):
    """noorania.org/app?src=NAME: one link for any phone.

    iPhone/iPad goes to the App Store with ct=NAME, Android to Google Play with
    utm_campaign=NAME, anything else sees both buttons carrying the same name.
    """
    apple = f"https://apps.apple.com/app/apple-store/id{APPLE_ID}?pt={APPLE_PT}&mt=8&ct="
    play = f"https://play.google.com/store/apps/details?id={PLAY_ID}&referrer="
    script = f"""<script>
(function () {{
  var raw = new URLSearchParams(location.search).get('src') || 'link';
  var src = raw.toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 40) || 'link';
  var medium = src.split('_')[0];
  var apple = '{apple}' + src;
  var play = '{play}' + encodeURIComponent('utm_source=' + medium + '&utm_medium=link&utm_campaign=' + src);
  document.getElementById('apple').href = apple;
  document.getElementById('play').href = play;
  var ua = navigator.userAgent;
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var android = /Android/.test(ua);
  if (window.gtag) gtag('event', 'app_link', {{ src: src, platform: ios ? 'ios' : android ? 'android' : 'other' }});
  if (ios) setTimeout(function () {{ location.replace(apple); }}, 150);
  else if (android) setTimeout(function () {{ location.replace(play); }}, 150);
}})();
</script>"""
    body = f"""<section class="hero">
  <h1>📱 تطبيق القاعدة النورانية</h1>
  <p>Noorani Qaida app · Android &amp; iPhone</p>
</section>
<section class="app-cta" id="app">
  <h2>حمّل التطبيق مجاناً</h2>
  <p>Free to download, in 15 languages.</p>
  <a class="store-btn play" id="play" href="{esc(play_link('link'))}">▶ Google Play</a>
  <a class="store-btn apple" id="apple" href="{esc(apple_link('link'))}"> App Store</a>
</section>
{script}"""
    return page(ctx, lang="ar", path="app", title="تحميل تطبيق القاعدة النورانية | Noorani Qaida app",
                description="حمّل تطبيق القاعدة النورانية للأندرويد والآيفون.", body=body,
                extra_head='<meta name="robots" content="noindex">\n')


def load_context():
    lessons = json.loads((ROOT / "data" / "lessons.json").read_text(encoding="utf-8"))
    lessons.sort(key=lambda x: x["n"])
    assert [x["n"] for x in lessons] == list(range(1, 18)), "expected lessons 1..17"
    explanations = {}
    for lang in LANG_ORDER:
        f = APP_CONTENT / f"lesson_explanations_{lang}.json"
        data = json.loads(f.read_text(encoding="utf-8"))
        assert sorted(int(k) for k in data) == list(range(1, 18)), f"{f.name}: expected lessons 1..17"
        explanations[lang] = data
    store_raw = json.loads(STORE_TEXTS.read_text(encoding="utf-8"))
    store = {k: v for k, v in store_raw.items() if isinstance(v, dict)}
    promo = {k: v.get("promotionalText") for k, v in store.items()}
    css = (ROOT / "assets" / "style.css").read_bytes()
    return {
        "lessons": lessons,
        "explanations": explanations,
        "strings": Strings(),
        "store": store,
        "promo": promo,
        "css_version": hashlib.sha1(css).hexdigest()[:8],
    }


def main():
    ctx = load_context()
    lessons = ctx["lessons"]

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (ROOT / "assets").iterdir():
        shutil.copy(f, OUT / "assets" / f.name)

    def write(name, text):
        target = OUT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    sitemap = []
    index_alts = {lang: prefix(lang) for lang in LANG_ORDER}
    write("index.html", arabic_index(ctx, lessons, index_alts))
    sitemap.append(("", index_alts))
    for lang in LANG_ORDER[1:]:
        write(f"{prefix(lang)}index.html", other_index(ctx, lang, index_alts))
        sitemap.append((prefix(lang), index_alts))

    for x in lessons:
        n = x["n"]
        alts = {lang: lesson_path(lang, n) for lang in LANG_ORDER}
        write(f"lesson-{n}.html", arabic_lesson(ctx, x, alts))
        for lang in LANG_ORDER[1:]:
            write(f"{lesson_path(lang, n)}.html", other_lesson(ctx, lang, n, x["video"], alts))
        for lang in LANG_ORDER:
            sitemap.append((lesson_path(lang, n), alts))

    write(f"{CONTACT_SLUG}.html", contact_page(ctx))
    sitemap.append((CONTACT_SLUG, None))
    write(f"{OLD_HOME_SLUG}.html", redirect_page(SITE + "/", "القاعدة النورانية"))
    write(f"{PRIVACY_SLUG}.html", redirect_page(PRIVACY_URL, "سياسة الخصوصية"))
    write(f"{TERMS_SLUG}.html", redirect_page(TERMS_URL, "شروط الاستخدام"))
    for slug, n in LEGACY_LESSON_SLUGS.items():
        write(f"{slug}.html", redirect_page(f"{SITE}/lesson-{n}", f"الدرس {AR_ORDINALS[n - 1]}"))
    write("404.html", not_found_page(ctx))
    write("app.html", smart_link_page(ctx))

    entries = []
    for path, alts in sitemap:
        links = ""
        if alts:
            links = "".join(
                f'\n    <xhtml:link rel="alternate" hreflang="{"zh-Hans" if c == "zh" else c}" href="{url_for(p)}"/>'
                for c, p in alts.items())
        entries.append(f"  <url>\n    <loc>{url_for(path)}</loc>{links}\n  </url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "\n".join(entries) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("CNAME", "www.noorania.org\n")
    write(".nojekyll", "")
    print(f"built {len(list(OUT.rglob('*.html')))} pages into {OUT}")


if __name__ == "__main__":
    main()
