# لينكات التحميل المتتبَّعة

لينكات المتجر الأصلية (apps.apple.com و play.google.com) مع اسم المصدر، للاستخدام في أي مكان **جديد** من غير تغيير الفيديوهات القديمة.

- غيّر آخر كلمة بس: في أبل اللي بعد `ct=`، وفي بلاي اللي بعد `utm_campaign%3D` (حروف إنجليزي صغيرة وأرقام و`_`، أقل من 40 حرف). متلمسش `%3D` و`%26`.
- أبل: App Store Connect ← Analytics ← Acquisition ← **Campaigns** (الاسم يظهر بعد 5 تحميلات أو أكتر).
- بلاي: Play Console ← تقارير الاكتساب، وGoogle Analytics ← Traffic acquisition.

## وصف فيديو يوتيوب (`yt_desc`) — مستخدم فعلاً

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=yt_desc&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dyoutube%26utm_campaign%3Dyt_desc`

## وصف فيديو جديد (غيّر الرقم) (`yt_new1`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=yt_new1&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dyoutube%26utm_campaign%3Dyt_new1`

## التعليق المثبت في فيديو جديد (`yt_pin`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=yt_pin&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dyoutube%26utm_campaign%3Dyt_pin`

## رسايل واتساب (`wa_share`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=wa_share&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dwhatsapp%26utm_campaign%3Dwa_share`

## جروب واتساب معيّن (`wa_tahfeez_riyadh`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=wa_tahfeez_riyadh&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dwhatsapp%26utm_campaign%3Dwa_tahfeez_riyadh`

## تليجرام (`tg_share`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=tg_share&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dtelegram%26utm_campaign%3Dtg_share`

## فيسبوك (`fb_share`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=fb_share&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dfacebook%26utm_campaign%3Dfb_share`

## بايو تيك توك (`tt_bio`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=tt_bio&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dtiktok%26utm_campaign%3Dtt_bio`

## بايو إنستجرام (`ig_bio`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=ig_bio&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dinstagram%26utm_campaign%3Dig_bio`

## معلم أو أكاديمية (`t_ahmed`)

- آيفون: `https://apps.apple.com/app/apple-store/id6804581435?pt=129351695&ct=t_ahmed&mt=8`
- أندرويد: `https://play.google.com/store/apps/details?id=com.flycats.noorania_app&referrer=utm_source%3Dteacher%26utm_campaign%3Dt_ahmed`

صفحات الموقع بتستخدم `site_l1` … `site_l17` (العربي) و`site_en_l1` … (باقي اللغات) لوحدها.

## بطاقات المشاركة من التطبيق (`share_card`)

- البطاقة والـ QR عليهم `https://www.noorania.org/?s=card`. اللي يفتحها يلاقي زر التحميل أول الصفحة، ولينكات المتجر باسم `share_card` (الكود في `assets/card.js`).
- **كام مشاركة:** Firebase ← Events ← `card_shared`، وفيه `action`: ‏`share` فتح نافذة المشاركة، `sent` اختار تطبيق وبعت، `save` حفظ الصورة.
- **كام واحد فتح اللينك:** Google Analytics الموقع ← Events ← `card_visit`، و`card_store_click` لضغطات زر المتجر.
- **كام تحميل:** بلاي: Play Console ← تقارير الاكتساب ← الحملة `share_card`. أبل: App Store Connect ← Analytics ← Campaigns ← `share_card`.
- متغيّرش اللينك: مطبوع جوه الـ QR في صور الناس نشرتها خلاص.
