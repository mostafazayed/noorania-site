# noorania.org

موقع دروس القاعدة النورانية، بديل Google Sites. صفحات ثابتة تتولد من ملف بيانات واحد.

## الملفات

| الملف | ماذا فيه |
|---|---|
| `data/lessons.json` | بيانات الدروس الـ 17: العنوان، الوصف، «ماذا نتعلم»، الملاحظة، فيديو يوتيوب |
| `assets/` | التصميم (`style.css`) والأيقونات |
| `build.py` | يولّد الموقع في `docs/` |
| `serve.py` | معاينة محلية على http://localhost:8791 |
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
4. في GoDaddy ← DNS للدومين noorania.org:
   - احذف سجلات Google Sites الحالية (CNAME لـ `www` يشير إلى `ghs.googlehosted.com`، وأي A records للدومين الأساسي).
   - أضف A records للدومين الأساسي `@`: `185.199.108.153` و `185.199.109.153` و `185.199.110.153` و `185.199.111.153`.
   - أضف CNAME: `www` ← `mostafazayed.github.io`.
5. ارجع لإعدادات Pages وفعّل Enforce HTTPS بعد ظهور الشهادة.
6. في Google Search Console وBing Webmaster Tools أرسل `https://www.noorania.org/sitemap.xml`.
