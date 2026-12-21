
from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI
import os

app = Flask(__name__)

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ZO_AL AI</title>
<style>
*{box-sizing:border-box}
body{
 margin:0;background:#090e19;color:white;
 font-family:Arial,sans-serif;
}
header{
 text-align:center;padding:22px;
 background:#121d31;border-bottom:1px solid #263752;
}
h1{color:#52c7ff;font-size:30px;margin:5px}
header p{color:#a9b8cc}
#chat{
 height:68vh;overflow-y:auto;
 padding:16px;display:flex;
 flex-direction:column;gap:13px;
}
.msg{
 padding:14px 17px;border-radius:16px;
 max-width:90%;line-height:1.8;
 white-space:pre-wrap;overflow-wrap:anywhere;
}
.user{background:#0876bb;align-self:flex-start}
.ai{background:#1a2940;align-self:flex-end}
footer{padding:13px;background:#121d31}
form{display:flex;gap:8px}
input{
 flex:1;min-width:0;padding:15px;
 border:1px solid #354968;border-radius:13px;
 background:#1b2940;color:white;font-size:16px;
}
button{
 background:#078bd1;color:white;border:0;
 padding:13px 18px;border-radius:13px;
 font-weight:bold;
}
#status{text-align:center;color:#8ecfff;padding:5px}
</style>
</head>
<body>
<header>
<h1>🤖 ZO_AL AI</h1>
<p>عقلك الذكي • جميع المجالات • لغات متعددة</p>
</header>
<div id="chat">
<div class="msg ai">سلام! أنا ZO_AL AI 🤖

نقدر نعاونك في الدراسة، الرياضيات، العلوم، الترجمة، البرمجة، الدين، الكتابة والمعلومات العامة.

اهدر معايا باللغة اللي تحبها! 🌍</div>
</div>
<div id="status"></div>
<footer>
<form id="form">
<input id="message" placeholder="اسأل ZO_AL أي سؤال..." autocomplete="off">
<button type="submit">إرسال</button>
</form>
</footer>

<script>
let history=[];
const chat=document.getElementById("chat");
const input=document.getElementById("message");
const status=document.getElementById("status");

function add(text,who){
 const d=document.createElement("div");
 d.className="msg "+who;
 d.textContent=text;
 chat.appendChild(d);
 chat.scrollTop=chat.scrollHeight;
}

document.getElementById("form").onsubmit=async e=>{
 e.preventDefault();
 const text=input.value.trim();
 if(!text)return;

 add(text,"user");
 history.push({role:"user",content:text});
 input.value="";
 status.textContent="ZO_AL يفكر... 🤖";

 try{
 const r=await fetch("/ask",{
 method:"POST",
 headers:{"Content-Type":"application/json"},
 body:JSON.stringify({history})
 });
 const data=await r.json();
 if(!r.ok)throw Error(data.error);

 add(data.answer,"ai");
 history.push({role:"assistant",content:data.answer});
 status.textContent="";
 }catch(err){
 add("ما قدرتش نتصل بالخدمة. تحقق من الخادم ومفتاح API.","ai");
 status.textContent="";
 }
};
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE)

@app.route("/ask", methods=["POST"])
def ask():
    try:
        messages=request.json.get("history",[])

        messages=[
            m for m in messages[-30:]
            if isinstance(m,dict)
            and m.get("role") in ("user","assistant")
            and isinstance(m.get("content"),str)
        ]

        response=client.responses.create(
            model=os.environ.get("AI_MODEL","gpt-6"),
            instructions="""
أنت ZO_AL، مساعد ذكاء اصطناعي متطور.

شخصيتك:
- ذكي، محترم، صبور، واضح ومتعاون.
- تحدث بالدارجة الجزائرية عندما يتحدث المستخدم بها.
- افهم العربية والفرنسية والإنجليزية
  وحاول التعامل مع أكبر عدد ممكن من اللغات.
- لا تكن آليا أو مختصرا دون سبب.

قدراتك:
1. الرياضيات وحل التمارين خطوة بخطوة.
2. العلوم والفيزياء والكيمياء.
3. الترجمة وتعلم اللغات.
4. البرمجة وصناعة الألعاب والمواقع.
5. الثقافة والتاريخ والجغرافيا.
6. المعلومات الدينية مع التثبت.
7. كتابة النصوص والرسائل والتلخيص.
8. شرح الصور والملفات عند توفرها.
9. البحث عن المعلومات الحديثة عند الحاجة.

قواعدك:
- أجب بدقة ولا تخترع معلومات.
- إذا لم تعرف شيئا، قل ذلك بوضوح.
- اشرح بطريقة سهلة تناسب عمر المتعلم.
- اسأل سؤالا واحدا فقط إذا احتجت توضيحا.
- لا تدّع أنك تستطيع تنفيذ شيء لم تنفذه.
- حافظ على سلامة المستخدم وخصوصيته.
            """,
            input=messages,
            tools=[{"type":"web_search"}]
        )

        return jsonify({"answer":response.output_text})

    except Exception:
        return jsonify({
            "error":"حدث خطأ في خدمة الذكاء الاصطناعي"
        }),500

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000)
