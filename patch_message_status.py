import re
import sys

"""
ChatMessageCell.java - xabar holati (yuborilmoqda / yuborildi / o'qildi)
o'zgarganda TalkBack orqali e'lon qilish.

TAXMIN ASOSIDA: MessageObject klassida odatda isSending(), isSendError(),
isUnread() kabi metodlar mavjud. Bu patch shu metodlarga tayanadi.
Agar ChatMessageCell.java'da drawCheck1/drawCheck2 holatini yangilaydigan
"checkForMedia" yoki shunga o'xshash metod bo'lsa, shu yerga qo'shish
kerak bo'lishi mumkin - agar quyidagi anchor topilmasa, menga
ChatMessageCell.java'dagi "isSent" so'zi atrofidagi kodni yuboring.
"""

path = sys.argv[1]
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

changed = False

# setMessageObject metodi ichiga, statusni tekshirib e'lon qiluvchi
# yordamchi metod qo'shamiz va uni chaqiramiz.
anchor_pattern = re.compile(r'(public void setMessageObject\([^\)]*\)\s*\{)')

helper_and_call = (
    r'\1\n'
    '        announceMessageStatusForAccessibility();\n'
)

if anchor_pattern.search(content):
    content = anchor_pattern.sub(helper_and_call, content, count=1)
    changed = True

    # Yordamchi metodni klass oxiriga yaqin joyga (oxirgi } dan oldin) qo'shamiz
    helper_method = '''
    private int lastAnnouncedStatus = -1;

    private void announceMessageStatusForAccessibility() {
        if (currentMessageObject == null || !currentMessageObject.isOutOwner()) {
            return;
        }
        int status;
        if (currentMessageObject.isSendError()) {
            status = 3;
        } else if (currentMessageObject.isSending()) {
            status = 0;
        } else if (currentMessageObject.isUnread()) {
            status = 1;
        } else {
            status = 2;
        }
        if (status == lastAnnouncedStatus) {
            return;
        }
        lastAnnouncedStatus = status;
        String text;
        switch (status) {
            case 0:
                text = "Yuborilmoqda";
                break;
            case 1:
                text = "Yuborildi";
                break;
            case 2:
                text = "O'qildi";
                break;
            default:
                text = "Yuborishda xato";
                break;
        }
        sendAccessibilityEventForVirtualView(MessageAccessibilityNodeProvider.HOST_VIEW_ID, AccessibilityEvent.TYPE_ANNOUNCEMENT, text);
    }
'''
    # Faylning oxirgi yopilish qavsidan oldin joylashtiramiz (klassni yopuvchi "}")
    stripped = content.rstrip()
    if stripped.endswith("}"):
        last_brace_index = len(stripped.rstrip("}\n \t")) 
        # oxirgi "}" belgisining asl content ichidagi joyini topamiz
        last_brace_index = content.rfind("}")
        content = content[:last_brace_index] + helper_method + "\n}" + content[last_brace_index + 1:]
    else:
        print("OGOHLANTIRISH: fayl kutilganidek '}' bilan tugamayapti - yordamchi metod qo'shilmadi, xavfsizlik uchun o'tkazib yuborildi.")
        changed = False
else:
    print("OGOHLANTIRISH: 'public void setMessageObject(...)' metodi topilmadi - xabar holati e'loni qo'shilmadi.")

if changed:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("ChatMessageCell.java - xabar holati (yuborildi/o'qildi) e'lon qilish qo'shildi")
