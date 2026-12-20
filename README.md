# noorania.org

موقع دروس القاعدة النورانية، بديل Google Sites. صفحات ثابتة تتولد من ملف بيانات واحد.

## الملفات

| الملف | ماذا فيه |
|---|---|
| `data/lessons.json` | بيانات الدروس الـ 17: العنوان، الوصف، «ماذا نتعلم»، الملاحظة، فيديو يوتيوب |
| `data/guides.json` | صفحات الأسئلة (`/guide/...`) بالـ 15 لغة، مكتوبة يدويًا (العربي والإنجليزي إلزاميين). `[[5]]` يصير رابطًا للدرس 5. حملة كل صفحة `site_q1` للعربي و`site_<lang>_q1` لغيره |
| `assets/` | التصميم (`style.css`) والأيقونات |
| `build.py` | يولّد الموقع في `docs/` |
| `serve.py` | معاينة محلية على http://localhost:8791 |
| `indexnow.py` | بعد كل نشر: يبلّغ Bing بالصفحات الجديدة (`python3 indexnow.py` لكل الصفحات، أو أعطه لينكات بعينها) |
| `docs/` | الموقع الجاهز الذي ينشره GitHub Pages (لا تعدّل فيه يدويًا) |

## تعديل درس

1. عدّل النص في `data/lessons.json`.
2. `python3 build.py`
3. `python3 serve.py` وافتح http://localhost:8791/lesson-1 للمراجعة.
4. commit و push.

## العناوين

- الدروس على `/lesson-1` حتى `/lesson-17`، نفس عناوين Google Sites.
- العنوان العربي الطويل للصفحة الرئيسية القديمة يحوّل إلى `/`.
- `/الدرس-الخامس` (عنوان قديم ما زال في جوجل) يحوّل إلى `/lesson-5`.
- صفحتا الخصوصية والشروط القديمتان تحوّلان إلى صفحات `mostafazayed.github.io/noorania`.

## تتبّع التحميلات

- لينك أبل: `ct=site_l1` … `site_l17`، و`site_home` في الفهرس. لن تُحسب في App Store Connect إلا بعد وضع `APPLE_PT` في `build.py` (من App Store Connect ← Analytics ← Campaigns ← Generate Campaign Link).
- لينك بلاي: `utm_source=noorania_site&utm_campaign=site_lN` داخل `referrer`.

## النشر لأول مرة

1. على GitHub أنشئ repo عامًا باسم `noorania-site` وارفع هذا المجلد.
2. Settings ← Pages: المصدر `main` والمجلد `/docs`. ملف `docs/CNAME` فيه `www.noorania.org`.
3. المراجعة تكون محليًا (`serve.py`) قبل الرفع: بسبب ملف `CNAME` يحوّل GitHub عنوان `mostafazayed.github.io/noorania-site` إلى `www.noorania.org`، فلا يظهر الموقع الجديد على الإنترنت إلا بعد تغيير DNS. لذلك نفّذ الخطوة 4 في نفس يوم الرفع.
4. الدومين مسجّل في GoDaddy لكن الـ DNS يُدار من **Cloudflare** (nameservers: `cash` و`daisy.ns.cloudflare.com`). التعديل في Cloudflare ← noorania.org ← DNS:
   - **لا تلمس** سجلات البريد: MX (`mx.zoho.com`…) وTXT (`v=spf1 include:zohomail.com`، `zoho-verification`، `google-site-verification`).
   - عدّل سجل `www` ليصبح CNAME ← `mostafazayed.github.io`، والسحابة **رمادية (DNS only)**.
   - للدومين الأساسي `@`: احذف سجلات Google Sites وأضف 4 سجلات A: `185.199.108.153` و `185.199.109.153` و `185.199.110.153` و `185.199.111.153`، والسحابة **رمادية**.
   - السحابة الرمادية ضرورية حتى يصدر GitHub شهادة HTTPS. بعد ظهور الشهادة يمكن تشغيل البرتقالية مع SSL mode = Full.
5. ارجع لإعدادات Pages (Settings ← Pages) وفعّل Enforce HTTPS بعد ظهور الشهادة (قد تأخذ حتى ساعة).
6. في Google Search Console وBing Webmaster Tools أرسل `https://www.noorania.org/sitemap.xml`.
