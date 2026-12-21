import os, json, urllib.request
from flask import Flask, request, jsonify

app = Flask(__name__)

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
        history = request.json.get("history", [])
        contents = []
        for m in history[-30:]:
            if isinstance(m, dict) and m.get("content"):
                role = "model" if m.get("role") == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})
        data = json.dumps({
            "systemInstruction": {"parts": [{"text": "أنت Zo، مساعد ذكاء اصطناعي. تحدث بالدارجة الجزائرية عندما يتحدث المستخدم بها، وافهم العربية والفرنسية والإنجليزية. كن ذكيا ومحترما وواضحا، ساعد في الرياضيات والعلوم والترجمة والبرمجة والطبخ والكتابة. لا تخترع معلومات، وإذا لم تعرف قل ذلك بوضوح."}]},
            "contents": contents
        }).encode()
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
            data=data,
            headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "")}
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            result = json.loads(r.read())
        answer = result["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": "حدث خطأ: " + str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
