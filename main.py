import os, json, urllib.request
from flask import Flask, request, jsonify

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="ar" dir="rtl">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Zo 👻</title>
<style>
*{box-sizing:border-box}
body{font-family:sans-serif;background:#f7f7fa;color:#222;margin:0;height:100dvh;display:flex;flex-direction:column}
header{padding:14px 16px;display:flex;justify-content:space-between;align-items:center;background:#fff;border-bottom:1px solid #e5e7eb}
h2{margin:0;font-size:24px}
#new{background:#f1f1f5;color:#222;border:0;padding:9px 13px;border-radius:20px}
#chat{flex:1;overflow:auto;padding:16px;background:radial-gradient(circle at top,#ffffff,#eef0ff)}
.msg{padding:12px 14px;margin:9px 0;border-radius:20px;white-space:pre-wrap;line-height:1.7;max-width:92%;box-shadow:0 2px 10px #0001}
.me{background:#7c6cff;color:#fff;margin-right:auto;border-bottom-left-radius:5px}
.zo{background:#fff;margin-left:auto;border-bottom-right-radius:5px}
.copy{background:none;border:0;color:#9ca3af;font-size:13px;padding:4px 0 0}
footer{display:flex;gap:8px;padding:12px;background:#fff;border-top:1px solid #e5e7eb}
input{flex:1;padding:14px;border-radius:24px;border:1px solid #ddd;background:#f7f7fa;color:#222;font-size:16px}
button#send{padding:0 20px;border-radius:24px;border:0;background:#7c6cff;color:#fff;font-weight:bold}
.chips{display:flex;gap:8px;padding:10px 16px;overflow:auto;background:#f7f7fa}
.chip{background:#fff;color:#444;border:1px solid #e5e7eb;padding:8px 12px;border-radius:20px;white-space:nowrap}
.ghost{font-size:54px;text-align:center;margin:18px 0 4px;animation:float 2.5s ease-in-out infinite}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
.sub{text-align:center;color:#888;margin-bottom:14px}
</style>
<header><h2>👻 Zo</h2><button id="new" onclick="location.reload()">محادثة جديدة</button></header>
<div id="chat">
<div class="ghost">👻</div>
<div class="sub">سلام! أنا Zo، واش نقدر نعاونك اليوم؟</div>
</div>
<div class="chips">
<button class="chip" onclick="ask(this.innerText)">احسبلي 47 × 89</button>
<button class="chip" onclick="ask(this.innerText)">اعطيني وصفة ساهلة</button>
<button class="chip" onclick="ask(this.innerText)">اشرحلي الذكاء الاصطناعي</button>
</div>
<footer>
<input id="t" placeholder="اكتب هنا..." onkeydown="if(event.key=='Enter')send()">
<button id="send" onclick="send()">ابعت</button>
</footer>
<script>
let history=[];
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function fmt(s){return esc(s).replace(/\\*\\*(.+?)\\*\\*/g,'<b>$1</b>')}
function add(text,cls){
  let d=document.createElement('div');
  d.className='msg '+cls;
  d.innerHTML=fmt(text);
  if(cls=='zo'){
    let b=document.createElement('button');
    b.className='copy';b.innerText='📋 انسخ';
    b.onclick=()=>{navigator.clipboard.writeText(text);b.innerText='✅ تنسخ'};
    d.appendChild(document.createElement('br'));d.appendChild(b);
  }
  chat.appendChild(d);chat.scrollTop=chat.scrollHeight;
  return d;
}
function ask(text){document.getElementById('t').value=text;send()}
async function send(){
  let t=document.getElementById('t');
  let text=t.value.trim();if(!text)return;
  t.value='';add(text,'me');
  history.push({role:'user',content:text});
  let wait=add('👻 Zo راهو يكتب...','zo');
  try{
    let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({history})});
    let d=await r.json();
    let a=d.answer||d.error||'غلطة';
    wait.remove();add(a,'zo');
    history.push({role:'assistant',content:a});
  }catch(e){wait.remove();add('ما كانش انترنت، عاود جرب','zo')}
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
            "systemInstruction": {"parts": [{"text": "أنت Zo، مساعد ذكاء اصطناعي على شكل شبح لطيف. تحدث بالدارجة الجزائرية عندما يتحدث المستخدم بها، وافهم العربية والفرنسية والإنجليزية. كن ذكيا ومحترما وواضحا، ساعد في الرياضيات والعلوم والترجمة والبرمجة والطبخ والكتابة. لا تخترع معلومات، وإذا لم تعرف قل ذلك بوضوح."}]},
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
