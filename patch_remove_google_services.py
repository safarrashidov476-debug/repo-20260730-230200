import re
import sys
import os

"""
Foydalanish: python3 patch_remove_google_services.py <telegram-src papkasi>

Push xabarnomalar (Firebase/Google Services) kerak bo'lmagani uchun, bu
skript TMessagesProj_App va TMessagesProj modullaridagi build.gradle
fayllaridan Google Services PLAGININING QO'LLANILISHINI (apply) butunlay
o'chirib tashlaydi:

  apply plugin: 'com.google.gms.google-services'
  id 'com.google.gms.google-services'
  id("com.google.gms.google-services")

Natijada gradle build paytida google-services.json faylini umuman
so'ramaydi va "No matching client found for package name ..." kabi
xatolar butunlay yo'qoladi - chunki bu tekshiruvni bajaradigan plagin
endi ishga tushmaydi.

DIQQAT: bu faqat MODUL darajasidagi "apply" qatorini o'chiradi. Root
build.gradle'dagi "id ... version ... apply false" qatoriga tegilmaydi -
u zararsiz, chunki "apply false" hech qayerda avtomatik ishlamaydi.
"""

src_root = sys.argv[1]

module_dirs = [
    os.path.join(src_root, "TMessagesProj_App"),
    os.path.join(src_root, "TMessagesProj"),
]

candidates = []
for d in module_dirs:
    candidates.append(os.path.join(d, "build.gradle"))
    candidates.append(os.path.join(d, "build.gradle.kts"))

patterns = [
    # apply plugin: 'com.google.gms.google-services'
    re.compile(r'^([ \t]*)apply\s+plugin:\s*([\'"])com\.google\.gms\.google-services\2\s*$', re.MULTILINE),
    # id 'com.google.gms.google-services'   (apply false bo'lmagan holatlar)
    re.compile(r'^([ \t]*)id\s*\(?\s*([\'"])com\.google\.gms\.google-services\2\s*\)?\s*$', re.MULTILINE),
]

changed = False
for path in candidates:
    if not os.path.isfile(path):
        continue
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    new_content = content
    for pat in patterns:
        def _comment_out(m):
            indent = m.group(1)
            return f"{indent}// O'CHIRILDI (push xabarnomalar kerak emas): {m.group(0).strip()}"
        new_content = pat.sub(_comment_out, new_content)

    if new_content != content:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        changed = True
        print(f"{path} - Google Services plagini qo'llanilishi o'chirildi")

if not changed:
    print("OGOHLANTIRISH: hech qanday build.gradle faylida Google Services plagini "
          "qo'llanilishi (apply) topilmadi - balki allaqachon yo'q edi, bu holatda "
          "hech narsa qilish shart emas.")
else:
    print("Google Services plagini o'chirildi - endi build google-services.json'ni umuman so'ramaydi.")
