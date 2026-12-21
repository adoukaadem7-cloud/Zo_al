import os, json, urllib.request
from flask import Flask, request, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "zo-secret")

SYSTEM = "انت Zo. اللي صنعك هو آدم محمد عدوكة، عمرو 14 سنة، من الجزائر. إذا قالولك شكون صنعك، قول صنعني آدم محمد عدوكة عمرو 14 سنة. ما تقولش Google. جاوب بالدارجة وعاون في الحساب والطبخ والبرمجة."

PAGE = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Zo</title>
<style>body{font-family:sans-serif;background:#111;color:#fff;margin:0;padding:15px}#chat{height:75vh;overflow:auto}.msg{background:#222;padding:10px;margin:8px 0;border-radius:12px;white-space:pre-wrap}input{width:75%;padding:12px;border-radius:10px;border:0}button{padding:12px;border-radius:10px;border:0;background:#00c853;color:#fff}</style>
</head><body>
<h2>Zo 🤖</h2>
<div id="chat"></div>
<input id="box" placeholder="اكتب هنا...">
<button onclick="send()">ابعت</button>
<script>
let history=[];
async function send(){
 let box=document.getElementById("box");
 let text=box.value.trim(); if(!text)return;
 box.value="";
 history.push({role:"user",content:text});
 show("انت: "+text);
 let r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({history:history})});
 let d=await r.json();
 let ans=d.answer||d.error||"صرا خطأ";
 history.push({role:"assistant",content:ans});
 show("Zo: "+ans);
}
function show(t){let c=document.getElementById("chat");let d=document.createElement("div");d.className="msg";d.textContent=t;c.appendChild(d);c.scrollTop=c.scrollHeight;}
</script></body></html>"""

def creator_reply(text):
    text = text.lower().strip()
    if any(q in text for q in ["شكون صنعك","من صنعك","شكون برمجك","شكون دارك","who made you"]):
        return "صنعني آدم محمد عدوكة 😎 عمرو 14 سنة، هو اللي برمجني."
    if any(q in text for q in ["شحال عمر اللي صنعك","شحال عمر آدم","شحال عمر ادم"]):
        return "اللي صنعني آدم محمد عدوكة، عمرو 14 سنة."
    if any(q in text for q in ["واش اسمك","شكون نتا","شكون انت"]):
        return "أنا Zo 🤖 صنعني آدم محمد عدوكة."
    return None

@app.route("/")
def home():
    return PAGE

@app.route("/chat", methods=["POST"])
def chat():
    body = request.get_json(silent=True) or {}
    history = body.get("history", [])
    if history and isinstance(history[-1], dict) and history[-1].get("content"):
        special = creator_reply(history[-1]["content"])
        if special:
            return jsonify({"answer": special})
    try:
        contents = []
        for m in history[-30:]:
            if isinstance(m, dict) and m.get("content"):
                role = "model" if m.get("role") == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})
        data = json.dumps({"systemInstruction": {"parts": [{"text": SYSTEM}]}, "contents": contents}).encode()
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent",
            data=data,
            headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "")}
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            result = json.loads(r.read())
        parts = result["candidates"][0]["content"]["parts"]
        answer = "".join(p.get("text", "") for p in parts)
        return jsonify({"answer": answer or "ما قدرتش نجاوب."})
    except Exception as e:
        app.logger.error("Chat failed: %s", e)
        return jsonify({"error": "حدث خطأ، عاود جرب."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

