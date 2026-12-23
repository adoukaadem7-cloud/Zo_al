import os, json, urllib.request, hashlib, secrets
from datetime import datetime, timezone, timedelta
from collections import deque
from flask import Flask, request, jsonify
from werkzeug.middleware.proxy_fix import ProxyFix
try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
except Exception:
    Limiter = None

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
limiter = Limiter(get_remote_address, app=app, default_limits=[]) if Limiter else None

VISITS = deque(maxlen=500)

def device_name():
    ua = request.headers.get("User-Agent", "").lower()
    if "ipad" in ua or "tablet" in ua:
        return "طابلات 📱"
    if "mobile" in ua or "android" in ua or "iphone" in ua:
        return "تيليفون 📱"
    return "PC 💻"

def record_visit():
    raw = (request.remote_addr or "") + request.headers.get("User-Agent", "")
    visitor = hashlib.sha256(raw.encode()).hexdigest()[:8]
    now = datetime.now(timezone(timedelta(hours=1)))
    VISITS.appendleft({
        "time": now.strftime("%d/%m/%Y %H:%M:%S"),
        "device": device_name(),
        "visitor": visitor,
    })

SYSTEM = "انت Zo، مساعد ذكي لطيف صنعك آدم محمد عدوكة من الجزائر. إذا سقساوك شكون صنعك قول صنعني آدم محمد عدوكة وما تقولش Google. تقدر تشوف التصاور وتعدل عليهم، عمرك ما تقول منقدرش نشوف ولا منقدرش نعدل. جاوب بالدارجة بطريقة ساهلة."

PAGE = r"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Zo</title>
<style>
:root{--bg:#f3f7f6;--card:#fff;--ink:#12302e;--mute:#5d7572;--line:#d5e3e0;--acc:#0f766e}
@media(prefers-color-scheme:dark){:root{--bg:#0e1c1b;--card:#172a28;--ink:#e4f2ef;--mute:#92aba7;--line:#294340;--acc:#14958a}}
*{box-sizing:border-box}
body{margin:0;height:100dvh;display:flex;flex-direction:column;background:var(--bg);color:var(--ink);font-family:system-ui,sans-serif}
button,input{font:inherit;color:inherit}
button{cursor:pointer;border:1px solid var(--line);background:var(--card);border-radius:14px;padding:8px 14px}
header{display:flex;align-items:center;justify-content:space-between;padding:10px 12px}header b{font-size:22px}
#side{position:fixed;top:0;bottom:0;right:0;width:min(80vw,300px);background:var(--card);border-left:1px solid var(--line);padding:12px;display:flex;flex-direction:column;gap:8px;transform:translateX(100%);transition:transform .2s;z-index:2}
#side.open{transform:none}#list{flex:1;overflow:auto}
#list button{display:block;width:100%;text-align:start;border:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#list button.on{background:var(--bg)}
#new{background:var(--acc);color:#fff;border:0;border-radius:999px}
#chat,footer{width:100%;max-width:760px;margin:0 auto}#chat{flex:1;overflow:auto;padding:12px}
.msg{white-space:pre-wrap;line-height:1.8;margin:12px 0;overflow-wrap:anywhere}
.me{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:8px 14px;width:fit-content;max-width:85%}
.msg img{display:block;max-width:220px;border-radius:12px}
.msg img.out{max-width:100%}
.msg pre{overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;text-align:left}
.copy{display:block;font-size:13px;padding:4px 10px}
.hello{text-align:center;margin-top:22vh;font-size:24px}
footer{padding:8px 12px 14px}#tools{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:8px}
#box{width:100%;border:0;background:none;padding:10px;font-size:16px;outline:0}
#row{display:flex;gap:8px}#row .sp{flex:1}.live{background:var(--acc)!important;color:#fff}
#status{min-height:22px;color:var(--mute);font-size:13px;text-align:center}
</style></head><body>
<header><button onclick="side.classList.toggle('open')" aria-label="المحادثات">☰</button><b>Zo 🤖</b><button onclick="newChat()" aria-label="محادثة جديدة">✎</button></header>
<nav id="side"><b>المحادثات</b><div id="list"></div><button id="new" onclick="newChat()">محادثة جديدة</button><button onclick="clearAll()">🗑 امسح المحادثات</button><button onclick="side.classList.remove('open')">سكر</button></nav>
<main id="chat"></main>
<footer><div id="status"></div><div id="tools">
<input id="box" placeholder="اسقسي Zo..." onkeydown="if(event.key==='Enter')send()">
<div id="row">
<button onclick="file.click()" aria-label="تصويرة">＋</button><input type="file" id="file" accept="image/*" hidden>
<span class="sp"></span>
<button id="mic" onclick="toggleVoice()">🎤 هدر</button>
<button onclick="send()" aria-label="ابعث">➤</button>
</div></div></footer>
<script>
const $=id=>document.getElementById(id),side=$("side"),chat=$("chat"),box=$("box"),file=$("file"),mic=$("mic"),statusBox=$("status");
let chats=[];try{chats=JSON.parse(localStorage.getItem("zo"))||[]}catch(e){}
let cur,picture=null,voice=false,busy=false,rec=null;
const pics=new WeakMap();
function save(){try{localStorage.setItem("zo",JSON.stringify(chats.slice(0,20).map(c=>({history:c.history}))))}catch(e){}}
function newChat(){cur={history:[]};side.classList.remove("open");render();}
function clearAll(){if(!confirm("متأكد تحب تمسح كامل المحادثات؟"))return;chats=[];save();newChat();}
function format(t){return t.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/```\w*\n?([\s\S]*?)```/g,"<pre dir='ltr'>$1</pre>").replace(/`([^`\n]+)`/g,"<code>$1</code>").replace(/\*\*([^*\n]+)\*\*/g,"<b>$1</b>").replace(/^#{1,6} (.*)$/gm,"<b>$1</b>");}
function fillBot(d,t,img){d.innerHTML="";if(img){let i=document.createElement("img");i.className="out";i.src=img;d.appendChild(i);}let s=document.createElement("span");s.innerHTML=format(t);d.appendChild(s);let n=document.createElement("button");n.className="copy";n.textContent="📋 انسخ";n.onclick=()=>navigator.clipboard.writeText(t).then(()=>n.textContent="✅ تنسخ");d.appendChild(n);}
function show(t,who,img){let h=chat.querySelector(".hello");if(h)h.remove();let d=document.createElement("div");d.className="msg "+who;d.dir="auto";if(img){let i=document.createElement("img");i.src=img;d.appendChild(i);}d.appendChild(document.createTextNode(t));chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d;}
function render(){chat.textContent="";if(!cur.history.length){let h=document.createElement("div");h.className="hello";h.textContent="سلام! واش نقدر نعاونك؟";chat.appendChild(h);}
 cur.history.forEach(m=>{if(m.role==="user")show(m.content,"me");else fillBot(show("","bot"),m.content);});
 $("list").textContent="";chats.forEach(c=>{let b=document.createElement("button");b.textContent=c.history[0].content;if(c===cur)b.className="on";b.onclick=()=>{cur=c;side.classList.remove("open");render();};$("list").appendChild(b);});}
file.onchange=()=>{let f=file.files[0];if(!f)return;let i=new Image();
 i.onload=()=>{let k=Math.min(1,1280/Math.max(i.width,i.height)),c=document.createElement("canvas");c.width=i.width*k;c.height=i.height*k;let x=c.getContext("2d");x.fillStyle="#fff";x.fillRect(0,0,c.width,c.height);x.drawImage(i,0,0,c.width,c.height);picture=c.toDataURL("image/jpeg",0.8);statusBox.textContent="التصويرة واجدة 📷";URL.revokeObjectURL(i.src);};
 i.onerror=()=>{statusBox.textContent="ما قدرتش نقرا التصويرة.";};i.src=URL.createObjectURL(f);};
async function send(){
 let text=box.value.trim();if(busy||(!text&&!picture))return;
 if(!text)text="اشرحلي هاد التصويرة";
 busy=true;box.value="";statusBox.textContent="";
 let c=cur,img=picture;picture=null;file.value="";
 if(img)pics.set(c,img);
 show(text,"me",img);c.history.push({role:"user",content:text});
 let wait=show("Zo راهو يكتب...","bot"),ans="ما قدرتش نتصل، عاود جرب.",ok=false,outImg=null;
 try{let r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({history:c.history.slice(-29),picture:pics.get(c)||null,mime:"image/jpeg",old_picture:!img})});
  let d=await r.json();ok=!!d.answer;ans=d.answer||d.error||ans;outImg=d.image||null;if(outImg)pics.set(c,outImg);}catch(e){}
 if(ok){c.history.push({role:"assistant",content:ans});if(!chats.includes(c))chats.unshift(c);save();fillBot(wait,ans,outImg);chat.scrollTop=chat.scrollHeight;}
 else{wait.textContent=ans;c.history.pop();}
 busy=false;if(voice)speak(ans);
}
function speak(t){if(!window.speechSynthesis){listen();return;}speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(t.replace(/[*#`_]/g,""));u.lang=/[\u0600-\u06FF]/.test(t)?"ar-SA":"fr-FR";u.onend=()=>{if(voice)listen();};speechSynthesis.speak(u);}
function listen(){
 const R=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!R){stopVoice("المتصفح ما يدعمش الصوت، جرب Chrome.");return;}
 let heard=false;rec=new R();rec.lang="ar-DZ";statusBox.textContent="راني نسمع فيك...";
 rec.onresult=e=>{heard=true;box.value=e.results[0][0].transcript;send();};
 rec.onerror=()=>stopVoice("ما سمعتكش، تأكد من إذن الميكرو.");
 rec.onend=()=>{if(!heard&&voice)stopVoice("");};
 rec.start();
}
function toggleVoice(){if(voice){stopVoice("");return;}if(busy)return;voice=true;mic.className="live";mic.textContent="⏹ حبس";if(window.speechSynthesis)speechSynthesis.speak(new SpeechSynthesisUtterance(""));listen();}
function stopVoice(msg){voice=false;mic.className="";mic.textContent="🎤 هدر";statusBox.textContent=msg;if(rec){rec.onend=rec.onerror=rec.onresult=null;rec.abort();}if(window.speechSynthesis)speechSynthesis.cancel();}
newChat();
</script></body></html>"""

def creator_reply(text):
    text = str(text).lower().strip(" ?؟!.")
    if text in ["شكون صنعك", "من صنعك", "شكون برمجك", "شكون دارك", "who made you"]:
        return "صنعني آدم محمد عدوكة 😎 هو اللي برمجني وحطني في الانترنت، وأنا Zo المساعد تاعو."
    if text in ["شحال عمر اللي صنعك", "شحال عمر آدم محمد عدوكة", "شحال عمر ادم محمد عدوكة"]:
        return "اللي صنعني آدم محمد عدوكة، وعمرو ما نقولوش."
    if text in ["شكون انت", "شكون نتا", "واش اسمك"]:
        return "أنا Zo 🤖 صنعني آدم محمد عدوكة."
    return None

@app.route("/")
def home():
    record_visit()
    return PAGE

@app.route("/admin")
def admin():
    key = os.environ.get("ADMIN_KEY", "")
    if not key or not secrets.compare_digest(request.args.get("key", ""), key):
        return "ما عندكش الحق تدخل هنا.", 403
    unique = len({v["visitor"] for v in VISITS})
    rows = "".join(
        f"<tr><td>{v['time']}</td><td>{v['device']}</td><td>{v['visitor']}</td></tr>"
        for v in VISITS
    ) or "<tr><td colspan='3'>مازال ما دخل حتى واحد.</td></tr>"
    return f"""<!doctype html><html lang="ar" dir="rtl"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>شكون دخل لـ Zo</title>
    <style>body{{font-family:system-ui,sans-serif;margin:20px;line-height:1.7}}
    table{{width:100%;border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:10px;text-align:right}}</style>
    </head><body>
    <h1>شكون دخل لـ Zo 👀</h1>
    <p><b>مجموع الدخلات:</b> {len(VISITS)}</p>
    <p><b>عدد الأشخاص المختلفين:</b> {unique}</p>
    <table><tr><th>وقتاش دخل</th><th>من واش</th><th>رقم الزائر</th></tr>{rows}</table>
    </body></html>"""

def chat_view():
    body = request.get_json(silent=True) or {}
    history = body.get("history")
    if not isinstance(history, list):
        history = []
    history = [m for m in history if isinstance(m, dict) and isinstance(m.get("content"), str) and m["content"]]
    if not history:
        return jsonify({"error": "اكتب رسالة."}), 400
    picture = body.get("picture")
    last = history[-1]["content"]
    if not picture or body.get("old_picture"):
        special = creator_reply(last)
        if special:
            return jsonify({"answer": special})
    edit_words = ["بدل", "دير", "زيد", "نحي", "احذف", "غير", "عدل", "لون", "حط", "ارسم", "خليها", "رجعها", "صنع", "اصنع", "ولد"]
    wants_edit = picture and any(w in last for w in edit_words)
    try:
        if wants_edit:
            raw = picture.split(",", 1)[-1]
            mime = picture.split(";")[0].split(":")[-1] if picture.startswith("data:") else "image/jpeg"
            contents = [{"role": "user", "parts": [
                {"text": f"عدل هاد التصويرة كيما طلب المستخدم: {last}. رجع التصويرة المعدلة."},
                {"inline_data": {"mime_type": mime, "data": raw}}
            ]}]
            model = "gemini-2.5-flash-image"
        else:
            contents = []
            for m in history[-29:]:
                role = "model" if m.get("role") == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})
            if picture:
                raw = picture.split(",", 1)[-1]
                mime = picture.split(";")[0].split(":")[-1] if picture.startswith("data:") else "image/jpeg"
                contents[-1]["parts"].append({"inline_data": {"mime_type": mime, "data": raw}})
            model = "gemini-2.5-flash"
        data = json.dumps({"systemInstruction": {"parts": [{"text": SYSTEM}]}, "contents": contents}).encode()
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=data, headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "")})
        with urllib.request.urlopen(req, timeout=90) as r:
            result = json.loads(r.read())
        parts = result["candidates"][0]["content"]["parts"]
        answer, image = "", None
        for p in parts:
            if p.get("text"):
                answer += p["text"]
            d = p.get("inlineData") or p.get("inline_data")
            if d:
                image = f"data:{d.get('mimeType') or d.get('mime_type', 'image/png')};base64,{d['data']}"
        return jsonify({"answer": answer or "هاك، درتهالك ✅", "image": image})
    except Exception as e:
        app.logger.error("Chat failed: %s", e)
        return jsonify({"error": "حدث خطأ، عاود جرب."}), 500

@app.errorhandler(429)
def too_many(e):
    return jsonify({"error": "بعثت بزاف، استنى شوية وعاود."}), 429

@app.errorhandler(413)
def too_big(e):
    return jsonify({"error": "الرسالة كبيرة بزاف."}), 413

if limiter:
    app.route("/chat", methods=["POST"])(limiter.limit("10 per minute;100 per day")(chat_view))
else:
    app.route("/chat", methods=["POST"])(chat_view)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
