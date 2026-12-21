import os, json, urllib.request
from authlib.integrations.flask_client import OAuth
from flask import Flask, request, jsonify, redirect, session, url_for
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
app.secret_key = os.environ["SECRET_KEY"]
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

oauth = OAuth(app)
google = oauth.register(
    name="google",
    client_id=os.environ["GOOGLE_CLIENT_ID"],
    client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)
limiter = Limiter(lambda: session.get("user") or get_remote_address(), app=app)

LOGIN_PAGE = """<!doctype html>
<html lang="ar" dir="rtl">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ADEM DK 👻</title>
<style>
body{font-family:sans-serif;background:#fff;color:#222;margin:0;min-height:100dvh;display:grid;place-content:center;text-align:center;padding:20px}
.ghost{font-size:72px}
a{display:inline-block;margin-top:18px;background:#7c6cff;color:#fff;text-decoration:none;padding:14px 26px;border-radius:28px;font-size:17px}
</style>
<div class="ghost">👻</div>
<h2>ADEM DK</h2>
<p>ادخل بحساب Google باش تهدر معايا</p>
<a href="/login">ادخل بـ Google</a>
</html>"""

HTML = """
<!doctype html>
<html lang="ar" dir="rtl">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ADEM DK 👻</title>
<style>
*{box-sizing:border-box}
body{font-family:sans-serif;background:#fff;color:#222;margin:0;height:100dvh;display:flex;flex-direction:column}
header{padding:12px 14px;display:flex;justify-content:space-between;align-items:center}
.icon{background:#f4f4f7;border:0;width:42px;height:42px;border-radius:50%;font-size:20px}
h2{margin:0;font-size:22px}
#side{position:fixed;top:0;bottom:0;left:0;width:82%;max-width:330px;background:#fff;z-index:5;transform:translateX(-105%);transition:.25s;padding:18px;box-shadow:4px 0 30px #0002;overflow:auto}
#side.open{transform:none}
#side button,#side a{display:block;width:100%;text-align:right;background:none;border:0;padding:14px 8px;font-size:17px;border-radius:14px;color:#222;text-decoration:none}
#side .active{background:#eef2ff}
#shade{position:fixed;inset:0;background:#0005;z-index:4;display:none}
#chat{flex:1;overflow:auto;padding:16px}
.ghost{font-size:58px;text-align:center;margin:24px 0 6px;animation:float 2.5s ease-in-out infinite}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
.sub{text-align:center;color:#888;margin-bottom:16px}
.msg{padding:12px 14px;margin:9px 0;border-radius:20px;white-space:pre-wrap;line-height:1.7;max-width:92%}
.me{background:#eef2ff;margin-right:auto}
.zo{background:#fff;margin-left:auto}
.msg img{max-width:100%;border-radius:14px}
.copy{background:none;border:0;color:#9ca3af;font-size:13px}
.chips{display:flex;gap:8px;padding:8px 14px;overflow:auto}
.chip{background:#fff;border:1px solid #e5e7eb;padding:9px 13px;border-radius:20px;white-space:nowrap}
footer{padding:10px 12px 14px}
#preview{display:none;padding:0 4px 8px}
#preview img{height:74px;border-radius:12px}
.bar{display:flex;gap:8px;align-items:center;background:#f4f4f7;border-radius:28px;padding:6px}
#t{flex:1;border:0;background:none;padding:11px;font-size:16px;outline:0;min-width:0}
#send{width:44px;height:44px;border-radius:50%;border:0;background:#7c6cff;color:#fff;font-size:20px}
.plus{width:42px;height:42px;border-radius:50%;background:#fff;font-size:24px;display:grid;place-items:center}
</style>
<div id="shade" onclick="closeSide()"></div>
<aside id="side">
<button onclick="newChat()"><b>✏️ Nouvelle discussion</b></button>
<h3 style="color:#888">Discussions</h3>
<div id="list"></div>
<a href="/logout">🚪 خروج</a>
</aside>
<header>
<button class="icon" onclick="openSide()">☰</button>
<h2>👻 ADEM DK</h2>
<button class="icon" onclick="newChat()">✏️</button>
</header>
<div id="chat"></div>
<div class="chips">
<button class="chip" onclick="ask(this.innerText)">احسبلي 47 × 89</button>
<button class="chip" onclick="ask(this.innerText)">اعطيني وصفة ساهلة</button>
<button class="chip" onclick="ask(this.innerText)">اشرحلي الذكاء الاصطناعي</button>
</div>
<footer>
<div id="preview"><img id="pimg"> <button onclick="clearImg()">✖ نحيها</button></div>
<div class="bar">
<label class="plus">+
<input id="file" type="file" accept="image/*" hidden onchange="pick(this)">
</label>
<input id="t" type="text" placeholder="اسأل ADEM DK..." onkeydown="if(event.key=='Enter')send()">
<button id="send" onclick="send()">↑</button>
</div>
</footer>
<script>
var chats=[];
try{chats=JSON.parse(localStorage.getItem('ademChats')||'[]')}catch(e){chats=[]}
var cur=null, imgMime=null, imgData=null;
function el(id){return document.getElementById(id)}
function save(){try{localStorage.setItem('ademChats',JSON.stringify(chats))}catch(e){}}
function openSide(){el('side').classList.add('open');el('shade').style.display='block';renderList()}
function closeSide(){el('side').classList.remove('open');el('shade').style.display='none'}
function renderList(){
  var box=el('list');box.innerHTML='';
  chats.forEach(function(c){
    var b=document.createElement('button');
    b.innerText=c.title||'محادثة';
    if(cur&&c.id==cur.id)b.className='active';
    b.onclick=function(){cur=c;closeSide();render()};
    box.appendChild(b);
  });
}
function newChat(){
  cur={id:Date.now(),title:'محادثة جديدة',msgs:[]};
  chats.unshift(cur);save();closeSide();render();
}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function fmt(s){return esc(s).replace(/\\*\\*(.+?)\\*\\*/g,'<b>$1</b>')}
function render(){
  var box=el('chat');box.innerHTML='';
  if(!cur||!cur.msgs.length){
    box.innerHTML='<div class="ghost">👻</div><div class="sub">سلام! أنا ADEM DK، واش نقدر نعاونك اليوم؟</div>';
    return;
  }
  cur.msgs.forEach(function(m){add(m.content,m.role=='user'?'me':'zo')});
}
function add(text,cls){
  var d=document.createElement('div');
  d.className='msg '+cls;
  d.innerHTML=fmt(text);
  if(cls=='zo'){
    var b=document.createElement('button');
    b.className='copy';b.innerText='📋 انسخ';
    b.onclick=function(){navigator.clipboard.writeText(text);b.innerText='✅ تنسخ'};
    d.appendChild(document.createElement('br'));d.appendChild(b);
  }
  el('chat').appendChild(d);
  el('chat').scrollTop=el('chat').scrollHeight;
  return d;
}
function pick(input){
  var f=input.files[0];if(!f)return;
  var r=new FileReader();
  r.onload=function(){
    imgMime=f.type;
    imgData=r.result;
    el('pimg').src=r.result;
    el('preview').style.display='block';
  };
  r.readAsDataURL(f);
}
function clearImg(){imgMime=null;imgData=null;el('preview').style.display='none';el('file').value=''}
function ask(text){el('t').value=text;send()}
async function send(){
  var text=el('t').value.trim();
  if(!text&&!imgData)return;
  if(!text)text='واش كاين في هاد التصويرة؟ اشرحلي';
  if(!cur)newChat();
  var chat=cur;
  el('t').value='';
  var sentMime=imgMime;
  var sentData=imgData;
  clearImg();
  if(chat.msgs.length==0){chat.title=text.slice(0,32);el('chat').innerHTML=''}
  chat.msgs.push({role:'user',content:text});save();
  var d=add(text,'me');
  if(sentData){
    var im=document.createElement('img');
    im.src=sentData;
    d.prepend(im);
  }
  var wait=add('👻 ADEM DK راهو يكتب...','zo');
  try{
    var payload={history:chat.msgs,mime:sentMime,picture:sentData};
    var r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    var data=await r.json();
    var a=data.answer||data.error||'غلطة';
    wait.remove();
    if(cur===chat)add(a,'zo');
    if(data.answer){chat.msgs.push({role:'assistant',content:a});save();}
  }catch(e){
    wait.remove();
    if(cur===chat)add('ما قدرتش نوصل للسيرفر، عاود جرب','zo');
  }
}
if(chats.length){cur=chats[0]}else{cur={id:Date.now(),title:'محادثة جديدة',msgs:[]};chats=[cur];save()}
render();
</script>
</html>
"""

SYSTEM = "أنت ADEM DK، مساعد ذكاء اصطناعي على شكل شبح لطيف، صنعك Adem. تحدث بالدارجة الجزائرية عندما يتحدث المستخدم بها، وافهم العربية والفرنسية والإنجليزية. كن ذكيا ومحترما وواضحا، ساعد في الرياضيات والعلوم والترجمة والبرمجة والطبخ والكتابة، واشرح الصور التي يرسلها المستخدم. لا تخترع معلومات، وإذا لم تعرف قل ذلك بوضوح."


@app.route("/")
def home():
    return HTML if "user" in session else LOGIN_PAGE


@app.route("/login")
def login():
    return google.authorize_redirect(url_for("auth", _external=True))


@app.route("/auth")
def auth():
    try:
        token = google.authorize_access_token()
        session["user"] = token["userinfo"]["sub"]
    except Exception as e:
        app.logger.warning("Login failed: %s", e)
    return redirect("/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.errorhandler(429)
def too_many(e):
    return jsonify({"error": "بعثت بزاف رسائل، استنى شوية وعاود."}), 429


@app.errorhandler(413)
def too_big(e):
    return jsonify({"error": "التصويرة كبيرة بزاف، جرب وحدة أصغر."}), 413


@app.route("/chat", methods=["POST"])
@limiter.limit("10 per minute;100 per day")
def chat():
    if "user" not in session:
        return jsonify({"error": "لازم تدخل بحساب Google. عاود حمّل الصفحة."}), 401
    body = request.get_json(silent=True) or {}
    try:
        history = body.get("history", [])
        mime = body.get("mime")
        picture = body.get("picture")
        contents = []
        for m in history[-30:]:
            if isinstance(m, dict) and m.get("content"):
                role = "model" if m.get("role") == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})
        if picture and contents:
            raw = picture.split(",", 1)[-1]
            contents[-1]["parts"].append({"inline_data": {"mime_type": mime, "data": raw}})
        data = json.dumps({
            "systemInstruction": {"parts": [{"text": SYSTEM}]},
            "contents": contents
        }).encode()
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
            data=data,
            headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "")}
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            result = json.loads(r.read())
        cands = result.get("candidates") or [{}]
        parts = cands[0].get("content", {}).get("parts", [])
        answer = "".join(p.get("text", "") for p in parts) or "ما قدرتش نجاوب، عاود صيغ السؤال."
        return jsonify({"answer": answer})
    except Exception as e:
        app.logger.error("Chat failed: %s", e)
        return jsonify({"error": "حدث خطأ، عاود جرب."}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
# --- معلومات Zo وآدم ---
def creator_reply(text):
    text = text.lower().strip()

    # شكون صنعك
    if any(q in text for q in ["شكون صنعك", "من صنعك", "شكون دارك", "شكون خدمك", "شكون برمجك", "من برمجك", "who made you", "who created you", "شكون مولاك"]):
        return "صنعني آدم محمد عدوكة 😎 عمرو 14 سنة، هو اللي برمجني وحطني في الانترنت، وأنا Zo المساعد تاعو."

    # شحال عمر اللي صنعك
    if any(q in text for q in ["شحال عمر اللي صنعك", "شحال عمر آدم", "شحال عمر ادم", "عمر اللي صنعك", "عمر صانعك"]):
        return "اللي صنعني هو آدم محمد عدوكة، وعمرو 14 سنة."

    # واش اسمك
    if any(q in text for q in ["واش اسمك", "وش اسمك", "ما اسمك", "شكون نتا", "شكون انت", "who are you"]):
        return "أنا Zo 🤖 مساعد ذكي صنعني آدم محمد عدوكة. نقدر نعاونك في الحساب، الطبخ، البرمجة، الترجمة، ونشرحلك التصاور ثاني."

    # وين يسكن آدم / منين آدم - بدل الجواب إذا حبيت
    if any(q in text for q in ["منين آدم", "منين ادم", "وين يسكن آدم", "وين يسكن ادم"]):
        return "آدم محمد عدوكة من الجزائر 🇩🇿"

    return None
    
