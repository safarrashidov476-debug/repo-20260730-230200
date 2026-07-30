import re
import sys
import os

"""
Foydalanish: python3 patch_rebrand.py <telegram-src papkasi> <yangi_app_id> <yangi_ilova_nomi>

Bu skript ilovani rasmiy Telegram'dan ANIQ ajratish uchun:
1. applicationId'ni almashtiradi (masalan org.telegram.messenger -> uz.a11ygram.messenger)
2. Ilova nomini (strings.xml ichidagi AppName) almashtiradi

Telegram'ning ochiq kod litsenziyasi shartlaridan biri shu: rasmiy nom/paket
identifikatorini forklarda ishlatmaslik kerak. Shuning uchun bu qadam
IXTIYORIY emas - build shu skriptsiz davom etmaydi.

MUHIM: applicationId almashtirilishi ILOVA NOMI almashtirilishidan MUSTAQIL
ravishda MAJBURIY hisoblanadi. Aks holda ilova tashqi ko'rinishda (nom/ikonka)
boshqacha, lekin package identifikatori rasmiy Telegram bilan bir xil chiqib
qolishi mumkin - bu esa rasmiy Telegram bilan to'qnashuvga olib keladi.

QO'LLAB-QUVVATLANADIGAN USLUBLAR:
  applicationId "org.telegram.messenger"
  applicationId 'org.telegram.messenger'
  applicationId = "org.telegram.messenger"
  applicationId("org.telegram.messenger")
  applicationId = APP_PACKAGE            <- O'ZGARUVCHI orqali (masalan
  defaultConfig.applicationId = APP_PACKAGE   shu loyihada shunday ekan)
    Bu holatda skript butun loyiha bo'ylab "APP_PACKAGE" o'zgaruvchisi
    qayerda "org.telegram.messenger"ga TENGLASHTIRILGANINI qidiradi
    (masalan gradle.properties, root build.gradle'dagi ext{} bloki va h.k.)
    va O'SHA YERNI tuzatadi.
"""

src_root = sys.argv[1]
new_app_id = sys.argv[2].strip()
new_app_name = sys.argv[3].strip()

changed_any = False

module_dirs = [
    os.path.join(src_root, "TMessagesProj_App"),
    os.path.join(src_root, "TMessagesProj"),
]

gradle_candidates = []
for module_dir in module_dirs:
    gradle_candidates.append(os.path.join(module_dir, "build.gradle"))
    gradle_candidates.append(os.path.join(module_dir, "build.gradle.kts"))

files_checked = [p for p in gradle_candidates if os.path.isfile(p)]

# ------------------------------------------------------------------
# BOSQICH A: applicationId to'g'ridan-to'g'ri literal matn sifatida
# yozilgan holatlarni qidiramiz.
# ------------------------------------------------------------------
literal_patterns = [
    re.compile(r'applicationId\s*\(\s*(["\'])org\.telegram\.messenger\1\s*\)'),
    re.compile(r'applicationId\s*=\s*(["\'])org\.telegram\.messenger\1'),
    re.compile(r'applicationId\s+(["\'])org\.telegram\.messenger\1'),
]

def replace_literal_application_id(content: str, new_id: str):
    for pat in literal_patterns:
        if pat.search(content):
            def _sub(m, new_id=new_id):
                full = m.group(0)
                quote = m.group(1)
                return full.replace(f'{quote}org.telegram.messenger{quote}', f'{quote}{new_id}{quote}')
            return pat.sub(_sub, content), True
    return content, False

gradle_changed = False
for gradle_path in files_checked:
    with open(gradle_path, "r", encoding="utf-8", errors="ignore") as f:
        gradle_content = f.read()
    new_content, did_change = replace_literal_application_id(gradle_content, new_app_id)
    if did_change:
        with open(gradle_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        changed_any = True
        gradle_changed = True
        print(f"{gradle_path} - applicationId '{new_app_id}' ga (literal) almashtirildi")

# ------------------------------------------------------------------
# BOSQICH B: applicationId biror O'ZGARUVCHI orqali berilgan bo'lsa
# (masalan "applicationId = APP_PACKAGE" yoki
# "defaultConfig.applicationId = APP_PACKAGE"), avval o'sha o'zgaruvchi
# nomini topamiz, keyin butun loyiha bo'ylab shu o'zgaruvchining
# "org.telegram.messenger"ga TENGLASHTIRILGAN joyini qidirib, tuzatamiz.
# ------------------------------------------------------------------
if not gradle_changed:
    var_ref_pattern = re.compile(
        r'(?:defaultConfig\.)?applicationId\s*[= ]\s*([A-Za-z_][A-Za-z0-9_]*)\b'
    )
    var_names = set()
    for gradle_path in files_checked:
        with open(gradle_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        for m in var_ref_pattern.finditer(content):
            var_names.add(m.group(1))

    if var_names:
        print(f"applicationId o'zgaruvchi orqali berilgan ekan, topilgan nom(lar): {', '.join(sorted(var_names))}")

    for var_name in var_names:
        # gradle/kts uslubi:  VAR_NAME = "org.telegram.messenger"  yoki 'org...'
        var_def_pattern_quoted = re.compile(
            rf'({re.escape(var_name)}\s*=\s*)(["\'])org\.telegram\.messenger\2'
        )
        # .properties uslubi (tirnoqsiz):  VAR_NAME=org.telegram.messenger
        var_def_pattern_props = re.compile(
            rf'^({re.escape(var_name)}\s*=\s*)org\.telegram\.messenger\s*$', re.MULTILINE
        )

        for dirpath, dirnames, filenames in os.walk(src_root):
            dirnames[:] = [d for d in dirnames if d not in (".git", "build", ".gradle")]
            for filename in filenames:
                if not (filename.endswith(".gradle") or filename.endswith(".gradle.kts")
                        or filename.endswith(".properties")):
                    continue
                full_path = os.path.join(dirpath, filename)
                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                except OSError:
                    continue

                new_content = content
                did_change = False

                if var_def_pattern_quoted.search(new_content):
                    def _sub_q(m, new_id=new_app_id):
                        return f'{m.group(1)}{m.group(2)}{new_id}{m.group(2)}'
                    new_content = var_def_pattern_quoted.sub(_sub_q, new_content)
                    did_change = True

                if var_def_pattern_props.search(new_content):
                    def _sub_p(m, new_id=new_app_id):
                        return f'{m.group(1)}{new_id}'
                    new_content = var_def_pattern_props.sub(_sub_p, new_content)
                    did_change = True

                if did_change:
                    with open(full_path, "w", encoding="utf-8") as f:
                        f.write(new_content)
                    changed_any = True
                    gradle_changed = True
                    print(f"{full_path} - '{var_name}' o'zgaruvchisi '{new_app_id}' ga almashtirildi")

    if var_names and not gradle_changed:
        print(f"OGOHLANTIRISH: {', '.join(sorted(var_names))} o'zgaruvchisi(lari) qayerda "
              f"'org.telegram.messenger'ga tenglashtirilgani topilmadi.")

# ------------------------------------------------------------------
# Diagnostika - agar hech narsa topilmasa, log'da haqiqiy qatorlarni
# ko'rsatamiz, shunda keyingi safar aniq tuzatish mumkin bo'ladi.
# ------------------------------------------------------------------
if not gradle_changed:
    print("XATO: applicationId hech qanday tanish uslubda topilmadi/almashtirilmadi.")
    print("--- Diagnostika: 'applicationId' so'zi uchraydigan qatorlar ---")
    for gradle_path in files_checked:
        with open(gradle_path, "r", encoding="utf-8", errors="ignore") as f:
            for line_num, line in enumerate(f, start=1):
                if "applicationId" in line:
                    print(f"{gradle_path}:{line_num}: {line.rstrip()}")
    print("--- Diagnostika tugadi ---")

# ------------------------------------------------------------------
# 2) Ilova nomi - strings.xml ichidagi AppName (yoki app_name)
# ------------------------------------------------------------------
strings_path = os.path.join(src_root, "TMessagesProj", "src", "main", "res", "values", "strings.xml")
if os.path.isfile(strings_path):
    with open(strings_path, "r", encoding="utf-8") as f:
        strings_content = f.read()

    name_pattern = re.compile(r'(<string name="AppName">)([^<]*)(</string>)')
    if name_pattern.search(strings_content):
        strings_content = name_pattern.sub(rf'\g<1>{new_app_name}\g<3>', strings_content)
        with open(strings_path, "w", encoding="utf-8") as f:
            f.write(strings_content)
        changed_any = True
        print(f"strings.xml - ilova nomi '{new_app_name}' ga almashtirildi")
    else:
        print("OGOHLANTIRISH: strings.xml ichida 'AppName' resursi topilmadi. Ilova nomini qo'lda "
              "tekshiring (res/values/strings.xml) - aks holda ilova 'Telegram' nomi bilan chiqadi.")
else:
    print(f"OGOHLANTIRISH: {strings_path} topilmadi - ilova nomi o'zgartirilmadi.")

# ------------------------------------------------------------------
# 3) YAKUNIY TEKSHIRUV - applicationId MAJBURIY, nom o'zgarishi buni
#    qoplay olmaydi.
# ------------------------------------------------------------------
if not gradle_changed:
    print("XATO: applicationId almashtirilmadi (nom o'zgargan bo'lsa ham). "
          "Bu MAJBURIY qadam - build to'xtatilyapti. Yuqoridagi diagnostika "
          "qatorlariga qarab, build.gradle ichidagi haqiqiy applicationId "
          "yozilish uslubini shu skriptga qo'shish kerak.")
    sys.exit(1)

if not changed_any:
    print("XATO: Hech qanday rebrend o'zgarishi qo'llanilmadi.")
    sys.exit(1)
