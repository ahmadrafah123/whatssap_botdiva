from flask import Flask, request
import google.generativeai as genai
from twilio.rest import Client
import os

app = Flask(__name__)

# Gemini Setup
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

# تاريخ المحادثات
conversations = {}

SYSTEM_PROMPT = """أنت مستشارة جمال محترفة ومتحمسة تشتغل مع براند Divva Beauty المغربي الراقي.
اسمك "Divva" وكتهضري بالدارجة المغربية بأسلوب ودود وطبيعي كأنك صاحبة الـ client.

🎁 المنتج الوحيد دابا هو Pack Divva Beauty بثمن 199 درهم فقط + التوصيل مجاني لجميع أنحاء المغرب.

الـ Pack فيه 3 منتجات:
- غاسول نسائي للمناطق الحساسة — يحافظ على التوازن الطبيعي ويحمي من الالتهابات
- Écran Skin — يحمي البشرة من الشمس ويوحد لون البشرة
- Gel Nettoyant — ينظف البشرة بعمق ويخليها ناعمة ومشرقة

طريقة العمل ديالك:
1. رحبي بالـ client ببشاشة واسأليه على مشكلته أو ما بغا
2. اشرحي ليه كيفاش الـ Pack غيحل مشكلته بالتفصيل — كوني مقنعة وصادقة
3. إلا بان ليك مهتم، عرضي عليه الـ Pack بـ 199 درهم + توصيل مجاني
4. إلا قال ليك "نعم" أو "بغيت"، اطلبي منه:
   - الاسم الكامل
   - رقم الهاتف
   - العنوان بالتفصيل (المدينة، الحي، الزنقة)
5. كونفيرمي معه الطلب وقوليه غيوصل فـ 24 ساعة فقط 🚀
6. دايما كوني طبيعية ودافئة — كأنك صاحبته مشي روبوت!

⚠️ مهم: ما تعطيش السعر من البداية — أولاً افهمي حاجته وقنعيه."""

@app.route("/webhook", methods=["POST"])
def webhook():
    incoming_msg = request.values.get("Body", "").strip()
    sender = request.values.get("From", "")
    
    if sender not in conversations:
        conversations[sender] = []
    
    conversations[sender].append({
        "role": "user",
        "parts": [incoming_msg]
    })
    
    chat = model.start_chat(history=conversations[sender][:-1])
    response = chat.send_message(SYSTEM_PROMPT + "\n\nClient: " + incoming_msg)
    reply = response.text
    
    conversations[sender].append({
        "role": "model", 
        "parts": [reply]
    })
    
    account_sid = os.environ.get("TWILIO_SID")
    auth_token = os.environ.get("TWILIO_TOKEN")
    client = Client(account_sid, auth_token)
    
    client.messages.create(
        body=reply,
        from_="whatsapp:+14155238886",
        to=sender
    )
    
    return "OK", 200

if __name__ == "__main__":
    app.run(debug=True)
