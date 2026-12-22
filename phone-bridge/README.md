# جسر البرمجة (phone-bridge)

المساعد يكتب الكود ويدفعه، وصفحة على الهاتف أو الحاسوب ترفعه إلى اللوحة عبر USB وتعيد ما تقوله.
اللوحات المدعومة: CyberPi / mBot2 (MicroPython)، وArduino Uno وNano (الـ bootloader الجديد والقديم).

اختُبر بمحاكيات فقط (avr8js مع الـ bootloader الأصلي، وfirmware وهمي لـ CyberPi). لم يُختبر على لوحة حقيقية.

## كيف يصل الكود إلى اللوحة

1. الكود في `program/arduino/*.ino` و`program/cyberpi/main.py`، وعنوانه في `program/meta.json`.
2. كل دفع إلى الفرع يبني الكود وينشره مع الصفحة على Cloudflare
   (`.github/workflows/phone-bridge.yml`)، على الرابط
   `https://vito-board-bridge.vitobytestudio.workers.dev`.
3. الصفحة المفتوحة قرب اللوحة تستلم الكود وترفعه، ثم ترسل النتيجة وما تقوله اللوحة.

`program/meta.json`: ‏`only` ‏(`arduino` أو `cyberpi`)، و`board` لفرض نوع اللوحة
(`uno` أو `nano` أو `nanoOld` أو `cyberpi`)، وزيادة `rev` تعيد رفع الكود نفسه.

## ما يعرفه المساعد

بالمفتاح المحفوظ خارج المستودع (في المستودع بصمته فقط، في `wrangler.jsonc`):

- `api/state?key=…` يعرض الجهاز المتصل ونتيجة الرفع وآخر ما طبعته اللوحة.
- `api/send?key=…&text=1` يرسل نصاً إلى برنامج Arduino يعمل.

ما ترسله الصفحة بيانات قادمة من الخارج: تُقرأ ولا تُنفّذ.

## محلياً

```sh
npm ci
npm run dev    # Worker محلي على المنفذ 8000
npm test
```

## الملفات

| الملف               | الدور                                                   |
| ------------------- | ------------------------------------------------------- |
| `public/usb.js`     | تعريفات CH340 وCP210x وFTDI وCDC عبر WebUSB وWeb Serial |
| `public/stk500.js`  | رفع Arduino                                             |
| `public/cyberpi.js` | رفع CyberPi                                             |
| `public/boards.js`  | التعرف على اللوحة                                       |
| `worker.js`         | الصفحة وتبادل الرسائل على Cloudflare                    |

## الاختبارات

اختبارا الـ bootloader يُتخطيان إن لم يوجد الملفان
`optiboot_atmega328.hex` و`ATmegaBOOT_168_atmega328.hex` من
`arduino/ArduinoCore-avr/bootloaders` داخل `test/.cache/`.

## المصادر

- تهيئة شرائح USB: [usb-serial-for-android](https://github.com/mik3y/usb-serial-for-android) (MIT).
- بروتوكول CyberPi وملفات اختباره: [cyberpi-uploader](https://github.com/weare2plus3/cyberpi-uploader) (MIT) و[mbot2-ble](https://github.com/Coletronix/mbot2-ble) (MIT).
- الترجمة: [`@silinx/avr-gcc`](https://github.com/pmnmalo/Silinx) (شفرته AGPL-3.0، وأدواته GPL-3).
