import re
import sys

"""
Avvalgi patch_progress.py qo'shgan "100 foiz yuklab olindi" e'lonini,
foydalanuvchi o'zi yubormagan (ya'ni faqat qabul qilingan) fayllar bilan
cheklaydi - blindGram'dagi "disable saying Downloaded for my message"
funksiyasiga mos ravishda, lekin teskarisi: bu yerda "o'z xabaringiz
uchun yuklab olindi" e'lon qilinmaydi, chunki foydalanuvchi buni allaqachon
yubormish bo'ladi.

Bu patch patch_progress.py DAN KEYIN ishlashi kerak (workflow tartibida).
"""

path = sys.argv[1]
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old_line = (
    'if (accPercentDown - lastAnnouncedProgressPercent >= 10 || accPercentDown == 100) {\n'
    '            lastAnnouncedProgressPercent = accPercentDown;\n'
    '            sendAccessibilityEventForVirtualView(MessageAccessibilityNodeProvider.HOST_VIEW_ID, AccessibilityEvent.TYPE_ANNOUNCEMENT, accPercentDown + " foiz yuklab olindi");'
)

new_line = (
    'boolean accIsOwnMessage = currentMessageObject != null && currentMessageObject.isOutOwner();\n'
    '        if (!accIsOwnMessage && (accPercentDown - lastAnnouncedProgressPercent >= 10 || accPercentDown == 100)) {\n'
    '            lastAnnouncedProgressPercent = accPercentDown;\n'
    '            sendAccessibilityEventForVirtualView(MessageAccessibilityNodeProvider.HOST_VIEW_ID, AccessibilityEvent.TYPE_ANNOUNCEMENT, accPercentDown + " foiz yuklab olindi");'
)

if old_line in content:
    content = content.replace(old_line, new_line, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("ChatMessageCell.java - o'z xabari uchun 'yuklab olindi' e'loni o'chirildi")
else:
    print("OGOHLANTIRISH: patch_progress.py qo'shgan blok topilmadi (avval patch_progress.py "
          "ishlagan bo'lishi kerak) - bu patch o'tkazib yuborildi.")
