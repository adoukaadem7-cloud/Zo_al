import os, json, secrets, hashlib, urllib.request, urllib.parse
from flask import Flask, request, jsonify, session, redirect
from werkzeug.middleware.proxy_fix import ProxyFix
try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
except Exception:
    Limiter = None

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
_seed = os.environ.get("GOOGLE_CLIENT_SECRET")
app.secret_key = os.environ.get("SECRET_KEY") or (hashlib.sha256(("zo-session:" + _seed).encode()).hexdigest() if _seed else secrets.token_hex(32))
if Limiter:
    limiter = Limiter(get_remote_address, app=app, default_limits=[])
else:
    limiter = None

SYSTEM = "انت Zo، مساعد ذكي لطيف صنعك آدم محمد عدوكة من الجزائر. إذا سقساوك شكون صنعك قول صنعني آدم محمد عدوكة وما تقولش Google. جاوب بالدارجة الجزائرية إذا هدر معاك بالدارجة، وبلغة المستخدم إذا هدر بلغة أخرى. قدراتك: الحساب، العلوم، الطبخ، البرمجة، الترجمة، التاريخ، الكتابة وشرح التصاور. ما تخترعش معلومات، إذا ما تعرفش قول ما نعرفش، واشرح بطريقة ساهلة."

PAGE = """<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Zo</title>
<style>
*{box-sizing:border-box}body{font-family:sans-serif;background:#fff;color:#111;margin:0;height:100dvh;display:flex;flex-direction:column}
header{padding:14px;text-align:center;border-bottom:1px solid #e5e7eb}header h1{margin:0}header p{margin:4px 0;color:#6b7280;font-size:13px}header a{color:#2563eb;text-decoration:none;margin:0 6px}
#chat{flex:1;overflow:auto;padding:15px;max-width:800px;width:100%;margin:auto}
.msg{padding:12px 14px;margin:10px 0;border-radius:16px;white-space:pre-wrap;line-height:1.7;max-width:88%}
.me{background:#2563eb;color:#fff;margin-right:auto}.bot{background:#f1f5f9;margin-left:auto}
.msg img{max-width:220px;border-radius:12px;display:block;margin-bottom:8px}
#chips{display:flex;gap:8px;overflow:auto;padding:8px 12px;max-width:800px;width:100%;margin:auto}
.chip{background:#fff;border:1px solid #d1d5db;padding:9px 13px;border-radius:999px;white-space:nowrap}
#bar{display:flex;gap:8px;padding:12px;max-width:800px;width:100%;margin:auto;align-items:center}
#box{flex:1;padding:14px;border-radius:999px;border:1px solid #d1d5db;background:#f9fafb;font-size:16px}
.round{width:48px;height:48px;border-radius:50%;border:0;background:#e5e7eb;font-size:24px;flex:none}
#send{background:#00c853;color:#fff;font-size:20px}
#preview{display:none;padding:8px 15px;max-width:800px;width:100%;margin:auto}#preview img{height:70px;border-radius:12px}
</style></head><body>
<header><h1>Zo 🤖</h1><p>صنعو آدم محمد عدوكة</p><a href="/login">دخول بـ Google</a><a href="/logout">خروج</a></header>
<div id="chat"></div>
<div id="chips">
<button class="chip" onclick="quick(this)">احسبلي 47 × 89</button>
<button class="chip" onclick="quick(this)">اعطيني وصفة ساهلة</button>
<button class="chip" onclick="quick(this)">شكون صنعك؟</button>
<button class="chip" onclick="quick(this)">علمني البرمجة</button>
</div>
<div id="preview"><img id="prevImg"></div>
<div id="bar">
<button class="round" onclick="document.getElementById('file').click()">+</button>
<input type="file" id="file" accept="image/*" hidden>
<input id="box" placeholder="اسقسي Zo..." onkeydown="if(event.key==='Enter')send()">
<button class="round" id="send" onclick="send()">➤</button>
</div>
<script>
let history=[],picture=null,mime=null;
show("سلام! أنا Zo 🤖 ادخل بـ Google من الفوق، ومن بعد اسقسيني ولا اضغط + وابعت تصويرة.","bot");
function show(t,who,img){let c=document.getElementById("chat"),d=document.createElement("div");d.className="msg "+who;if(img){let i=document.createElement("img");i.src=img;d.appendChild(i);}d.appendChild(document.createTextNode(t));c.appendChild(d);c.scrollTop=c.scrollHeight;return d;}
function quick(b){document.getElementById("box").value=b.textContent;send();}
document.getElementById("file").onchange=function(e){let f=e.target.files[0];if(!f)return;mime=f.type;let r=new FileReader();r.onload=function(){picture=r.result;document.getElementById("prevImg").src=picture;document.getElementById("preview").style.display="block";};r.readAsDataURL(f);};
async function send(){
 let box=document.getElementById("box"),text=box.value.trim();
 if(!text&&!picture)return;if(!text)text="اشرحلي هاد التصويرة";box.value="";
 show(text,"me",picture);history.push({role:"user",content:text});
 let wait=show("Zo راهو يكتب...","bot");
 try{
  let r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({history:history,picture:picture,mime:mime})});
  let d=await r.json(),ans=d.answer||d.error||"صرا خطأ";wait.textContent=ans;if(d.answer)history.push({role:"assistant",content:ans});else history.pop();
 }catch(e){wait.textContent="ما قدرتش نتصل، عاود جرب.";history.pop();}
 picture=null;mime=null;document.getElementById("preview").style.display="none";document.getElementById("file").value="";
}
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

@app.route("/login")
def login():
    params = {"client_id": os.environ.get("GOOGLE_CLIENT_ID",""), "redirect_uri": request.url_root.rstrip("/")+"/auth/callback", "response_type":"code", "scope":"openid email profile", "prompt":"select_account"}
    session["state"] = params["state"] = secrets.token_urlsafe(16)
    return redirect("https://accounts.google.com/o/oauth2/v2/auth?"+urllib.parse.urlencode(params))

@app.route("/auth/callback")
def auth_callback():
    code = request.args.get("code")
    if not code or request.args.get("state") != session.pop("state", None):
        return redirect("/")
    try:
        data = urllib.parse.urlencode({"code":code,"client_id":os.environ.get("GOOGLE_CLIENT_ID",""),"client_secret":os.environ.get("GOOGLE_CLIENT_SECRET",""),"redirect_uri":request.url_root.rstrip("/")+"/auth/callback","grant_type":"authorization_code"}).encode()
        req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data)
        with urllib.request.urlopen(req, timeout=30) as r:
            token = json.loads(r.read())["access_token"]
        req = urllib.request.Request("https://openidconnect.googleapis.com/v1/userinfo", headers={"Authorization":"Bearer "+token})
        with urllib.request.urlopen(req, timeout=30) as r:
            user = json.loads(r.read())
        session["user"] = {"name":user.get("name"),"email":user.get("email"),"picture":user.get("picture")}
    except Exception as e:
        app.logger.error("Google login failed: %s", e)
    return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

def chat_view():
    if "user" not in session:
        return jsonify({"error":"لازم تدخل بـ Google من الفوق قبل ما تهدر مع Zo."}), 401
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
