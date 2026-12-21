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
body{font-family:sans-serif;background:#fff;color:#222;margin:0;height:100dvh;display:flex;flex-direction:column}
header{padding:12px 14px;display:flex;justify-content:space-between;align-items:center}
.icon{background:#f4f4f7;border:0;width:42px;height:42px;border-radius:50%;font-size:20px}
h2{margin:0;font-size:22px}
#side{position:fixed;inset:0 auto 0 0;width:82%;max-width:330px;background:#fff;z-index:5;transform:translateX(-105%);transition:.25s;padding:18px;box-shadow:4px 0 30px #0002;overflow:auto}
#side.open{transform:none}
#side button{width:100%;text-align:right;background:none;border:0;padding:14px 8px;font-size:17px;border-radius:14px}
#side button:active{background:#f1f1f5}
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
input[type=text]{flex:1;border:0;background:none;padding:11px;font-size:16px;outline:0;min-width:0}
#send{width:44px;height:44px;border-radius:50%;border:0;background:#7c6cff;color:#fff;font-size:20px}
.plus{width:42px;height:42px;border-radius:50%;border:0;background:#fff;font-size:24px}
</style>

<div id="shade" onclick="closeSide()"></div>
<aside id="side">
<button onclick="newChat()"><b>✏️ Nouvelle discussion</b></button>
<button>🖼️ Contenus multimédias</button>
<h3 style="color:#888">Discussions</h3>
<div id="list"></div>
</aside>

<header>
<button class="icon" onclick="openSide()">☰</button>
<h2>👻 Zo</h2>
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
<label class="plus" style="display:grid;place-items:center">+
<input id="file" type="file" accept="image/*" hidden onchange="pick(this)">
</label>
<input id="t" type="text" placeholder="اسأل Zo..." onkeydown="if(event.key=='Enter')send()">
<button id="send" onclick="send()">↑</button>
</div>
</footer>

<script>
let chats=JSON.parse(localStorage.getItem('zoChats')||'[]');
let cur=null, img=null;
function save(){localStorage.setItem('zoChats',JSON.stringify(chats))}
function openSide(){side.classList.add('open');shade.style.display='block';renderList()}
function closeSide(){side.classList.remove('open');shade.style.display='none'}
function renderList(){
  list.innerHTML='';
  chats.forEach(c=>{
    let b=document.createElement('button');
    b.innerText=c.title||'محادثة';
    if(cur&&c.id==cur.id)b.className='active';
    b.onclick=()=>{cur=c;closeSide();render()};
    list.appendChild(b);
  });
}
function newChat(){
  cur={id:Date.now(),title:'محادثة جديدة',msgs:[]};
  chats.unshift(cur);save();closeSide();render();
}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function fmt(s){return esc(s).replace(/\\*\\*(.+?)\\*\\*/g,'<b>$1</b>')}
function render(){
  chat.innerHTML='';
  if(!cur||!cur.msgs.length){
    chat.innerHTML='<div class="ghost">👻</div><div class="sub">سلام! أنا Zo، واش نقدر نعاونك اليوم؟</div>';
    return;
  }
  cur.msgs.forEach(m=>add(m.content,m.role=='user'?'me':'zo',false));
}
function add(text,cls,scroll=true){
  let d=document.createElement('div');
  d.className='msg '+cls;
  d.innerHTML=fmt(text);
  if(cls=='zo'){
    let b=document.createElement('button');
    b.className='copy';b.innerText='📋 انسخ';
    b.onclick=()=>{navigator.clipboard.writeText(text);b.innerText='✅ تنسخ'};
    d.appendChild(document.createElement('br'));d.appendChild(b);
  }
  chat.appendChild(d);
  if(scroll)chat.scrollTop=chat.scrollHeight;
  return d;
}
function pick(input){
  let f=input.files[0];if(!f)return;
  let r=new FileReader();
  r.onload=()=>{
    img={mime:f.type,data:r.result.split(',[STRIPPED]
    pimg.src=r.result;preview.style.display='block';
  };
  r.readAsDataURL(f);
}
function clearImg(){img=null;preview.style.display='none';file.value=''}
function ask(text){t.value=text;send()}
async function send(){
  let text=t.value.trim();
  if(!text&&!img)return;
  if(!text)text='واش كاين في هاد التصويرة؟ اشرحلي';
  if(!cur)newChat();
  t.value='';
  let sentImg=img;clearImg();
  if(cur.msgs.length==0)cur.title=text.slice(0,32);
  cur.msgs.push({role:'user',content:text});save();
  let d=add(text,'me');
  if(sentImg){
    let im=document.createElement('img');
    im.src='data:'+sentImg.mime+';base64,'+sentImg.data;
    d.prepend(im);
  }
  let wait=add('👻 Zo راهو يكتب...','zo');
  try{
    let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({history:cur.msgs,image:sentImg})});
    let data=await r.json();
    let a=data.answer||data.error||'غلطة';
    wait.remove();add(a,'zo');
    cur.msgs.push({role:'assistant',content:a});save();
  }catch(e){wait.remove();add('ما كانش انترنت، عاود جرب','zo')}
}
if(chats.length){cur=chats[0]}else{newChat()}
render();
</script>
</html>
"""

@app.route("/")
def home():
    return HTML

@app.route("/chat", methods=["POST"])
def chat():
    try:
        body = request.json or {}
        history = body.get("history", [])
        image = body.get("image")
        contents = []
        for m in history[-30:]:
            if isinstance(m, dict) and m.get("content"):
                role = "model" if m.get("role") == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})
        if image and contents:
            contents[-1]["parts"].append({
                "inline_data": {"mime_type": image["mime"], "data": image["data"]}
            })
        data = json.dumps({
            "systemInstruction": {"parts": [{"text": "أنت Zo، مساعد ذكاء اصطناعي على شكل شبح لطيف. تحدث بالدارجة الجزائرية عندما يتحدث المستخدم بها، وافهم العربية والفرنسية والإنجليزية. كن ذكيا ومحترما وواضحا، ساعد في الرياضيات والعلوم والترجمة والبرمجة والطبخ والكتابة، واشرح الصور التي يرسلها المستخدم. لا تخترع معلومات، وإذا لم تعرف قل ذلك بوضوح."}]},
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
