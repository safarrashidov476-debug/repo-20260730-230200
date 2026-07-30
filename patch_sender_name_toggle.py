import re
import sys
import os

"""
1) ChatActivity.java ichidagi xabar-amallar menyusiga (patch_viewdiscussion.py
   qo'shgan "Muhokamani ko'rish" bandi bilan bir xil real, tasdiqlangan
   anchor - options.add(OPTION_VIEW_REPLIES_OR_THREAD) - dan foydalanib)
   "Yuboruvchi ismini o'chirish/yoqish" bandini qo'shadi.
2) ChatMessageCell.java ichida sender-name accessibility qatorini shu
   sozlama bilan shartlaydi.
3) Kichik yordamchi klass (AccessibilityPrefs.java) yaratadi - sozlamani
   SharedPreferences orqali saqlaydi.

Bu patch ikkita fayl ustida ishlaydi, shuning uchun ikkita argument oladi:
   python3 patch_sender_name_toggle.py <ChatActivity.java yo'li> <ChatMessageCell.java yo'li> <src ildizi>
"""

chat_activity_path = sys.argv[1]
chat_message_cell_path = sys.argv[2]
src_root = sys.argv[3]

# ------------------------------------------------------------------
# 0) Yordamchi klass yaratish
# ------------------------------------------------------------------
prefs_class_dir = os.path.join(src_root, "TMessagesProj", "src", "main", "java", "org", "telegram", "messenger")
prefs_class_path = os.path.join(prefs_class_dir, "AccessibilityPrefs.java")
if os.path.isdir(prefs_class_dir):
    prefs_code = '''package org.telegram.messenger;

import android.content.Context;
import android.content.SharedPreferences;

public class AccessibilityPrefs {
    public static boolean isHideSenderNameEnabled(Context context) {
        SharedPreferences prefs = context.getSharedPreferences("accessibility_prefs", Context.MODE_PRIVATE);
        return prefs.getBoolean("hide_sender_name", false);
    }

    public static void setHideSenderNameEnabled(Context context, boolean value) {
        SharedPreferences prefs = context.getSharedPreferences("accessibility_prefs", Context.MODE_PRIVATE);
        prefs.edit().putBoolean("hide_sender_name", value).apply();
    }
}
'''
    with open(prefs_class_path, "w", encoding="utf-8") as f:
        f.write(prefs_code)
    print("AccessibilityPrefs.java yaratildi")
else:
    print(f"OGOHLANTIRISH: {prefs_class_dir} topilmadi - AccessibilityPrefs.java yaratilmadi.")

# ------------------------------------------------------------------
# 1) ChatActivity.java - menyu bandi qo'shish (patch_viewdiscussion.py
#    bilan bir xil, TASDIQLANGAN real anchor)
# ------------------------------------------------------------------
with open(chat_activity_path, "r", encoding="utf-8") as f:
    chat_content = f.read()

anchor = "options.add(OPTION_VIEW_REPLIES_OR_THREAD);"
if anchor in chat_content:
    toggle_block = '''
                {
                    boolean hideSenderNameNow = org.telegram.messenger.AccessibilityPrefs.isHideSenderNameEnabled(getParentActivity());
                    items.add(hideSenderNameNow ? "Yuboruvchi ismini yoqish" : "Yuboruvchi ismini o'chirish");
                    options.add(90101);
                    icons.add(R.drawable.msg_delete);
                }'''
        # ushbu qavs ichidagi kod faqat bitta marta qo'shiladi (birinchi uchragan joydan keyin)
    chat_content = chat_content.replace(anchor, anchor + toggle_block, 1)

    # Bosilganda ishlaydigan handler - "options.get(i) == OPTION_VIEW_REPLIES_OR_THREAD"
    # yoki shunga o'xshash switch/if bor joyni qidiramiz
    handler_anchor_pattern = re.compile(r'(if\s*\(\s*option\s*==\s*OPTION_VIEW_REPLIES_OR_THREAD\s*\)\s*\{)')
    if handler_anchor_pattern.search(chat_content):
        chat_content = handler_anchor_pattern.sub(
            r'if (option == 90101) {\n'
            '            boolean cur = org.telegram.messenger.AccessibilityPrefs.isHideSenderNameEnabled(getParentActivity());\n'
            '            org.telegram.messenger.AccessibilityPrefs.setHideSenderNameEnabled(getParentActivity(), !cur);\n'
            '        } else \\1',
            chat_content, count=1
        )
        print("ChatActivity.java - sozlama tugmasi VA bosish handleri qo'shildi")
    else:
        print("ChatActivity.java - sozlama tugmasi qo'shildi, LEKIN bosish handleri "
              "topilmadigan anchor tufayli qo'shilmadi ('if (option == OPTION_VIEW_REPLIES_OR_THREAD)' "
              "shaklidagi kod topilmadi - fayl tuzilishi boshqacha bo'lishi mumkin).")

    with open(chat_activity_path, "w", encoding="utf-8") as f:
        f.write(chat_content)
else:
    print("OGOHLANTIRISH: ChatActivity.java'da kutilgan anchor topilmadi - sender-name toggle qo'shilmadi.")

# ------------------------------------------------------------------
# 2) ChatMessageCell.java - sender-name accessibility qatorini shartlash
# ------------------------------------------------------------------
with open(chat_message_cell_path, "r", encoding="utf-8") as f:
    cell_content = f.read()

name_line_pattern = re.compile(
    r'(sb\.append\(ContactsController\.formatName\([^)]*\)\);)'
)
matches = list(name_line_pattern.finditer(cell_content))
if matches:
    # Faqat birinchi uchragan joyni shartlaymiz (odatda sender name shu yerda)
    m = matches[0]
    original = m.group(1)
    replacement = (
        f'if (!org.telegram.messenger.AccessibilityPrefs.isHideSenderNameEnabled(getContext())) {{ {original} }}'
    )
    cell_content = cell_content[:m.start()] + replacement + cell_content[m.end():]
    with open(chat_message_cell_path, "w", encoding="utf-8") as f:
        f.write(cell_content)
    print("ChatMessageCell.java - yuboruvchi ismi accessibility qatori sozlama bilan shartlandi")
else:
    print("OGOHLANTIRISH: ChatMessageCell.java'da 'sb.append(ContactsController.formatName(...))' "
          "topilmadi - yuboruvchi ismi hali ham har doim o'qiladi.")
