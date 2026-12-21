import os
from flask import Flask, request, jsonify
from openai import OpenAI

app = Flask(__name__)
client = OpenAI(
   api_key=os.environ.get("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

HTML = """
<!doctype html>
<html lang="ar" dir="rtl">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Zo</title>
<style>
body{font-family:sans-serif;background:#111;color:#fff;margin:0;padding:16px}
#chat{height:75vh;overflow:auto}
.msg{padding:10px;margin:8px 0;border-radius:12px;white-space:pre-wrap}
.me{background:#2563eb}
.zo{background:#222}
input{width:75%;padding:12px;border-radius:10px;border:0}
button{padding:12px;border-radius:10px;border:0;background:#22c55e}
</style>
<h2>Zo 🤖</h2>
<div id="chat"></div>
<input id="t" placeholder="اكتب هنا...">
<button onclick="send()">ابعت</button>
<script>
let history=[];
async function send(){
  let t=document.getElementById('t');
  let text=t.value.trim(); if(!text)return;
  t.value='';
  chat.innerHTML+='<div class="msg me">'+text+'</div>';
  history.push({role:'user',content:text});
  let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({history})});
  let d=await r.json();
  let a=d.answer||d.error||'غلطة';
  history.push({role:'assistant',content:a});
  chat.innerHTML+='<div class="msg zo">'+a+'</div>';
  chat.scrollTop=chat.scrollHeight;
}
</script>
</html>
"""

@app.route("/")
def home():
    return HTML

@app.route("/chat", methods=["POST"])
def chat():
    try:
        messages = request.json.get("history", [])
        messages = [m for m in messages[-30:] if isinstance(m, dict) and m.get("role") in ("user", "assistant")]
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[{"role": "system", "content": "أنت Zo، مساعد ذكاء اصطناعي. تحدث بالدارجة الجزائرية عندما يتحدث المستخدم بها، وافهم العربية والفرنسية والإنجليزية. كن ذكيا ومحترما وواضحا، ساعد في الرياضيات والعلوم والترجمة والبرمجة والطبخ والكتابة. لا تخترع معلومات، وإذا لم تعرف قل ذلك بوضوح."}] + messages
        )
        return jsonify({"answer": response.choices[0].message.content})
    except Exception as e:
        return jsonify({"error": "حدث خطأ: " + str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
