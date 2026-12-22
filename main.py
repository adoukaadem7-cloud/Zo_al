import os, json, urllib.request
from flask import Flask, request, jsonify
from werkzeug.middleware.proxy_fix import ProxyFix
try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
except Exception:
    Limiter = None

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
if Limiter:
    limiter = Limiter(get_remote_address, app=app, default_limits=[])
else:
    limiter = None

SYSTEM = "انت Zo، مساعد ذكي لطيف صنعك آدم محمد عدوكة من الجزائر. إذا سقساوك شكون صنعك قول صنعني آدم محمد عدوكة وما تقولش Google. جاوب بالدارجة الجزائرية إذا هدر معاك بالدارجة، وبلغة المستخدم إذا هدر بلغة أخرى. قدراتك: الحساب، العلوم، الطبخ، البرمجة، الترجمة، التاريخ، الكتابة وشرح التصاور. ما تخترعش معلومات، إذا ما تعرفش قول ما نعرفش، واشرح بطريقة ساهلة."

PAGE = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Zo</title>
<style>
:root{--bg:#f3f7f6;--card:#fff;--ink:#12302e;--mute:#5d7572;--line:#d5e3e0;--acc:#0f766e}
@media(prefers-color-scheme:dark){:root{--bg:#0e1c1b;--card:#172a28;--ink:#e4f2ef;--mute:#92aba7;--line:#294340;--acc:#14958a}}
*{box-sizing:border-box}
body{margin:0;height:100dvh;display:flex;flex-direction:column;background:var(--bg);color:var(--ink);font-family:system-ui,sans-serif}
button,input{font:inherit;color:inherit}button{cursor:pointer;border:1px solid var(--line);background:var(--card);border-radius:12px;min-height:44px;padding:0 14px}
header{display:flex;align-items:center;justify-content:space-between;padding:10px 12px}header b{font-size:22px}
#side{position:fixed;top:0;bottom:0;right:0;width:min(80vw,300px);background:var(--card);border-left:1px solid var(--line);padding:16px;display:flex;flex-direction:column;gap:8px;transform:translateX(105%);transition:transform .2s;z-index:2}
#side.open{transform:none}#list{flex:1;overflow:auto}#list button{display:block;width:100%;text-align:start;border:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#list button.on{background:var(--bg)}
#new{background:var(--acc);color:#fff;border:0;border-radius:999px}
#chat,footer{width:100%;max-width:760px;margin:0 auto}#chat{flex:1;overflow:auto;padding:12px}
.msg{white-space:pre-wrap;line-height:1.8;margin:12px 0}.me{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:10px 14px;width:fit-content;max-width:85%}
.msg img{display:block;max-width:220px;border-radius:12px}
.hello{text-align:center;margin-top:22vh;font-size:24px}
footer{padding:8px 12px 14px}#tools{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:8px}
#box{width:100%;border:0;background:none;padding:10px;font-size:16px;outline:0}
#row{display:flex;gap:8px}#row .sp{flex:1}.live{background:var(--acc)!important;color:#fff}
#status{min-height:22px;color:var(--mute);font-size:13px;text-align:center}
</style></head><body>
<header><button onclick="side.classList.toggle('open')" aria-label="المحادثات">☰</button><b>Zo 🤖</b><button onclick="newChat()" aria-label="محادثة جديدة">✚</button></header>
<nav id="side"><b>المحادثات</b><div id="list"></div><button id="new" onclick="newChat()">محادثة جديدة</button><button onclick="side.classList.remove('open')">سكّر</button></nav>
<main id="chat"></main>
<footer><div id="status"></div><div id="tools">
<input id="box" placeholder="اسقسي Zo..." onkeydown="if(event.key==='Enter')send()">
<div id="row">
<button onclick="file.click()" aria-label="تصويرة">＋</button><input type="file" id="file" accept="image/*" hidden>
<span class="sp"></span>
<button id="mic" onclick="toggleVoice()">🎤 هدر</button>
<button onclick="send()" aria-label="ابعت">➤</button>
</div></div></footer>
<script>
const $=id=>document.getElementById(id),side=$("side"),chat=$("chat"),box=$("box"),file=$("file"),mic=$("mic"),status=$("status");
let chats=[];try{chats=JSON.parse(localStorage.getItem("zo"))||[]}catch(e){}
let cur,picture=null,mime=null,voice=false,busy=false,rec=null;
function save(){try{localStorage.setItem("zo",JSON.stringify(chats.slice(0,20)))}catch(e){}}
function newChat(){cur={history:[]};side.classList.remove("open");render();}
function show(t,who,img){let h=chat.querySelector(".hello");if(h)h.remove();let d=document.createElement("div");d.className="msg "+who;if(img){let i=document.createElement("img");i.src=img;d.appendChild(i);}d.appendChild(document.createTextNode(t));chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d;}
function render(){chat.textContent="";if(!cur.history.length){let h=document.createElement("div");h.className="hello";h.textContent="سلام! واش نقدر نعاونك؟";chat.appendChild(h);}
 cur.history.forEach(m=>show(m.content,m.role==="user"?"me":"bot"));
 $("list").textContent="";chats.forEach(c=>{let b=document.createElement("button");b.textContent=c.history[0].content;if(c===cur)b.className="on";b.onclick=()=>{cur=c;side.classList.remove("open");render();};$("list").appendChild(b);});}
file.onchange=()=>{let f=file.files[0];if(!f)return;mime=f.type;let r=new FileReader();r.onload=()=>{picture=r.result;status.textContent="التصويرة واجدة";};r.readAsDataURL(f);};
async function send(){
 let text=box.value.trim();if(busy||(!text&&!picture))return;
 if(!text)text="اشرحلي هاد التصويرة";
 busy=true;box.value="";status.textContent="";
 let c=cur,img=picture,type=mime;picture=mime=null;file.value="";
 show(text,"me",img);c.history.push({role:"user",content:text});
 let wait=show("Zo راهو يكتب...","bot"),ans="ما قدرتش نتصل، عاود جرب.",ok=false;
 try{let r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({history:c.history,picture:img,mime:type})});
  let d=await r.json();ok=!!d.answer;ans=d.answer||d.error||ans;}catch(e){}
 wait.textContent=ans;
 if(ok){c.history.push({role:"assistant",content:ans});if(!chats.includes(c))chats.unshift(c);save();if(c===cur)render();}else c.history.pop();
 busy=false;if(voice)speak(ans);
}
function speak(t){if(!window.speechSynthesis){listen();return;}speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(t.replace(/[*#`_]/g,""));u.lang=/[\\u0600-\\u06FF]/.test(t)?"ar-SA":"fr-FR";u.onend=()=>{if(voice)listen();};speechSynthesis.speak(u);}
function listen(){
 const R=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!R){stopVoice("المتصفح ما يدعمش الصوت، جرب Chrome.");return;}
 let heard=false;rec=new R();rec.lang="ar-DZ";status.textContent="راني نسمع فيك...";
 rec.onresult=e=>{heard=true;box.value=e.results[0][0].transcript;send();};
 rec.onerror=()=>stopVoice("ما سمعتكش، تأكد من إذن الميكرو.");
 rec.onend=()=>{if(!heard&&voice)stopVoice("");};
 rec.start();
}
function toggleVoice(){if(voice){stopVoice("");return;}if(busy)return;voice=true;mic.className="live";mic.textContent="⏹ حبس";if(window.speechSynthesis)speechSynthesis.speak(new SpeechSynthesisUtterance(""));listen();}
function stopVoice(msg){voice=false;mic.className="";mic.textContent="🎤 هدر";status.textContent=msg;if(rec){rec.onend=rec.onerror=rec.onresult=null;rec.abort();}if(window.speechSynthesis)speechSynthesis.cancel();}
newChat();
</script></body></html>"""

def creator_reply(text):
    text = text.lower().strip()
    if any(q in text for q in ["شكون صنعك","من صنعك","شكون برمجك","شكون دارك","who made you"]):
        return "صنعني آدم محمد عدوكة 😎 هو اللي برمجني وحطني في الانترنت، وأنا Zo المساعد تاعو."
    if any(q in text for q in ["شحال عمر اللي صنعك","شحال عمر آدم","شحال عمر ادم"]):
        return "اللي صنعني آدم محمد عدوكة، وعمرو ما نقولوش."
    if any(q in text for q in ["واش اسمك","شكون نتا","شكون انت"]):
        return "أنا Zo 🤖 صنعني آدم محمد عدوكة."
    return None

@app.route("/")
def home():
    return PAGE

def chat_view():
    body = request.get_json(silent=True) or {}
    history = body.get("history", [])
    picture = body.get("picture")
    mime = body.get("mime")
    if history and isinstance(history[-1], dict) and history[-1].get("content") and not picture:
        special = creator_reply(history[-1]["content"])
        if special:
            return jsonify({"answer":special})
    try:
        contents = []
        for m in history[-30:]:
            if isinstance(m, dict) and m.get("content"):
                role = "model" if m.get("role")=="assistant" else "user"
                contents.append({"role":role,"parts":[{"text":m["content"]}]})
        if picture and contents:
            raw = picture.split(",",1)[-1]
            contents[-1]["parts"].append({"inline_data":{"mime_type":mime or "image/jpeg","data":raw}})
        data = json.dumps({"systemInstruction":{"parts":[{"text":SYSTEM}]},"contents":contents}).encode()
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent", data=data, headers={"Content-Type":"application/json","x-goog-api-key":os.environ.get("GEMINI_API_KEY","")})
        with urllib.request.urlopen(req, timeout=60) as r:
            result = json.loads(r.read())
        parts = result["candidates"][0]["content"]["parts"]
        answer = "".join(p.get("text","") for p in parts)
        return jsonify({"answer":answer or "ما قدرتش نجاوب."})
    except Exception as e:
        app.logger.error("Chat failed: %s", e)
        return jsonify({"error":"حدث خطأ، عاود جرب."}), 500

if limiter:
    app.route("/chat", methods=["POST"])(limiter.limit("10 per minute;100 per day")(chat_view))
else:
    app.route("/chat", methods=["POST"])(chat_view)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
