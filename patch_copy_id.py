import re
import sys

"""
ProfileActivity.java ichiga "ID nusxalash" menyu bandini qo'shadi.

TAXMIN ASOSIDA: Telegram manbasida odatda `add_shortcut` degan mavjud
subitem konstantasi va uning yonida shunga o'xshash `otherItem.addSubItem(...)`
chaqiruvi bo'ladi. Agar bu aniq matn topilmasa, patch xavfsiz o'tkazib
yuboriladi va OGOHLANTIRISH chiqadi - shunda menga aniq faylning shu
qismini yuboring, men patchni to'g'irlab beraman.
"""

path = sys.argv[1]
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

changed = False

# 1) Yangi konstanta qo'shish (mavjud "add_shortcut" konstantasi yonida)
const_pattern = re.compile(r'(private\s+(?:final\s+)?static\s+(?:final\s+)?int\s+add_shortcut\s*=\s*\d+;)')
if const_pattern.search(content):
    content = const_pattern.sub(r'\1\n    private final static int copy_id = 90001;', content, count=1)
    changed = True
else:
    print("OGOHLANTIRISH: 'add_shortcut' konstantasi topilmadi - copy_id konstantasi qo'shilmadi.")

# 2) Menyu bandini qo'shish
menu_pattern = re.compile(
    r'(otherItem\.addSubItem\(add_shortcut,\s*R\.drawable\.[\w_]+,\s*[^)]*\)\s*;)'
)
if menu_pattern.search(content):
    content = menu_pattern.sub(
        r'\1\n            otherItem.addSubItem(copy_id, R.drawable.msg_copy, "ID nusxalash");',
        content, count=1
    )
    changed = True
else:
    print("OGOHLANTIRISH: 'otherItem.addSubItem(add_shortcut, ...)' bloki topilmadi - menyu bandi qo'shilmadi.")

# 3) Bosilganda ishlaydigan handler
click_pattern = re.compile(r'(if\s*\(\s*id\s*==\s*add_shortcut\s*\)\s*\{)')
if click_pattern.search(content):
    insertion = (
        r'\1\n'
        '            // placeholder - quyidagi else if blokini shu yerdan keyin qo\'shamiz\n'
    )
    # Avval add_shortcut blokini o'zgartirmasdan, shundan keyin kelgan yopilish qavsidan
    # so'ng yangi else-if qo'shamiz (oddiy yondashuv: butun if blokidan keyin joylashtirish
    # ancha ishonchli emas, shuning uchun shunchaki yangi mustaqil shart sifatida qo'shamiz)
    content = click_pattern.sub(
        r'if (id == copy_id) {\n'
        '            long idToCopy = userId != 0 ? userId : chatId;\n'
        '            AndroidUtilities.addToClipboard(String.valueOf(idToCopy));\n'
        '            if (ProfileActivity.this.getParentActivity() != null) {\n'
        '                BulletinFactory.of(ProfileActivity.this).createCopyBulletin("ID nusxalandi").show();\n'
        '            }\n'
        '        } else \\1',
        content, count=1
    )
    changed = True
else:
    print("OGOHLANTIRISH: 'if (id == add_shortcut)' handleri topilmadi - bosish logikasi qo'shilmadi.")

if changed:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("ProfileActivity.java - 'ID nusxalash' qo'shildi (kamida bitta qism muvaffaqiyatli)")
else:
    print("OGOHLANTIRISH: hech qanday o'zgarish qo'llanilmadi - fayl tuzilishi kutilganidan farq qiladi.")
