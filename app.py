import os
import asyncio
from flask import Flask, request, render_template_string, session
from splusthon import SoroushClient
from splusthon.sessions import StringSession

app = Flask(__name__)
app.secret_key = "soroush_session_secret_6767"

# --- قالب اصلی (Layout) ---
HTML_LAYOUT = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Soroush Session | ساخت سشن</title>
    <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700&display=swap" rel="stylesheet">
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Vazirmatn', Tahoma, sans-serif;
        }

        body {
            background: linear-gradient(-45deg, #0f172a, #1e1b4b, #172554, #020617);
            background-size: 400% 400%;
            animation: gradientBG 15s ease infinite;
            color: #f8fafc;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
            overflow: hidden;
            position: relative;
        }

        @keyframes gradientBG {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        /* افکت نورهای شناور در پس‌زمینه */
        .orb {
            position: absolute;
            border-radius: 50%;
            filter: blur(80px);
            z-index: 0;
            animation: float 10s infinite ease-in-out alternate;
        }
        .orb-1 { width: 300px; height: 300px; background: rgba(56, 189, 248, 0.4); top: -10%; left: -10%; }
        .orb-2 { width: 400px; height: 400px; background: rgba(168, 85, 247, 0.3); bottom: -20%; right: -10%; animation-delay: -5s; }
        .orb-3 { width: 200px; height: 200px; background: rgba(34, 197, 94, 0.2); top: 40%; left: 40%; animation-delay: -2s; }

        @keyframes float {
            0% { transform: translate(0, 0) scale(1); }
            100% { transform: translate(30px, 50px) scale(1.1); }
        }

        /* باکس شیشه‌ای */
        .glass-box {
            background: rgba(30, 41, 59, 0.4);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 24px;
            padding: 40px 30px;
            width: 100%;
            max-width: 420px;
            text-align: center;
            box-shadow: 0 30px 60px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255,255,255,0.2);
            z-index: 1;
            position: relative;
        }

        h2 {
            color: #fff;
            margin-bottom: 25px;
            font-size: 24px;
            font-weight: 700;
            letter-spacing: 1px;
            text-shadow: 0 2px 10px rgba(56, 189, 248, 0.5);
        }

        .input-group { margin-bottom: 20px; text-align: right; }
        
        input {
            width: 100%;
            padding: 16px;
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            color: #38bdf8;
            font-size: 16px;
            font-weight: bold;
            outline: none;
            transition: all 0.3s ease;
            direction: ltr;
            text-align: center;
            letter-spacing: 2px;
        }
        
        input::placeholder { color: #64748b; letter-spacing: normal; font-weight: normal;}
        
        input:focus {
            border-color: #38bdf8;
            box-shadow: 0 0 15px rgba(56, 189, 248, 0.3);
            background: rgba(15, 23, 42, 0.9);
        }

        button {
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, #38bdf8, #3b82f6);
            color: #fff;
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-top: 10px;
            box-shadow: 0 10px 20px -10px rgba(56, 189, 248, 0.8);
            position: relative;
            overflow: hidden;
        }

        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 15px 25px -10px rgba(56, 189, 248, 1);
        }

        button:active { transform: translateY(1px); }

        textarea {
            width: 100%;
            height: 120px;
            margin-top: 15px;
            padding: 15px;
            background: rgba(15, 23, 42, 0.8);
            border: 1px solid #334155;
            border-radius: 12px;
            color: #4ade80;
            font-family: monospace;
            font-size: 13px;
            direction: ltr;
            resize: none;
            outline: none;
            text-align: left;
        }

        .error {
            background: rgba(244, 63, 94, 0.1);
            color: #f43f5e;
            border: 1px solid rgba(244, 63, 94, 0.3);
            padding: 12px;
            border-radius: 10px;
            margin-top: 20px;
            font-size: 14px;
            font-weight: bold;
            animation: shake 0.5s ease;
        }

        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-5px); }
            75% { transform: translateX(5px); }
        }

        .icon {
            font-size: 50px;
            margin-bottom: 15px;
            display: inline-block;
            animation: bounce 2s infinite;
        }

        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }

        .subtitle { color: #94a3b8; font-size: 14px; margin-bottom: 15px; }
    </style>
</head>
<body>
    <div class="orb orb-1"></div>
    <div class="orb orb-2"></div>
    <div class="orb orb-3"></div>

    <div class="glass-box">
        {{ content|safe }}
    </div>
</body>
</html>
"""

# --- محتوای صفحات ---
FORM_PHONE = """
<div class="icon">📱</div>
<h2>ورود به سروش پلاس</h2>
<p class="subtitle">شماره خود را وارد کنید</p>
<form method="POST" action="/send_code">
    <div class="input-group">
        <input type="text" name="phone" placeholder="+989123456789" required>
    </div>
    <button type="submit">ارسال کد تایید</button>
</form>
{% if error %}<div class="error">{{ error }}</div>{% endif %}
"""

FORM_CODE = """
<div class="icon">🔐</div>
<h2>کد تایید</h2>
<p class="subtitle">کد پیامک شده را وارد کنید</p>
<form method="POST" action="/verify">
    <div class="input-group">
        <input type="text" name="code" placeholder="12345" required>
    </div>
    <button type="submit">تایید و ساخت سشن</button>
</form>
{% if error %}<div class="error">{{ error }}</div>{% endif %}
"""

FORM_SUCCESS = """
<div class="icon">✅</div>
<h2>سشن شما آماده است</h2>
<p class="subtitle" style="color: #4ade80;">با موفقیت لاگین شدید</p>
<p style="font-size: 13px; color: #94a3b8; margin-bottom: 10px;">این رشته را کپی و در جای امن ذخیره کنید:</p>
<textarea readonly>{{ session_string }}</textarea>
"""

# --- روت‌ها ---
@app.route("/")
def index():
    return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_PHONE))

@app.route("/send_code", methods=["POST"])
def send_code():
    phone = request.form.get("phone", "").strip()
    if not phone:
        return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_PHONE, error="شماره را وارد کنید"))

    async def do_send():
        client = SoroushClient(StringSession())
        await client.connect()
        sent = await client.send_code_request(phone)
        await client.disconnect()
        return sent.phone_code_hash

    try:
        phone_code_hash = asyncio.run(do_send())
        session['phone'] = phone
        session['hash'] = phone_code_hash
        
        return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_CODE))
    except Exception as e:
        return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_PHONE, error=f"خطا: {e}"))

@app.route("/verify", methods=["POST"])
def verify():
    code = request.form.get("code", "").strip()
    phone = session.get('phone')
    phone_code_hash = session.get('hash')

    if not code or not phone or not phone_code_hash:
        return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_PHONE, error="جلسه منقضی شده. دوباره تلاش کنید."))

    async def do_verify():
        client = SoroushClient(StringSession())
        await client.connect()
        try:
            await client.sign_in(phone=phone, code=code, phone_code_hash=phone_code_hash)
        except Exception as e:
            if "password" in str(e).lower() or "2fa" in str(e).lower():
                return "2FA_NEEDED"
            raise e
        
        sess_str = client.session.save()
        await client.disconnect()
        return sess_str

    try:
        result = asyncio.run(do_verify())
        if result == "2FA_NEEDED":
            return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_CODE, error="اکانت شما رمز دو مرحله‌ای دارد. این وب‌پنل از 2FA پشتیبانی نمی‌کند."))
        
        return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_SUCCESS, session_string=result))
    except Exception as e:
        return render_template_string(HTML_LAYOUT, content=render_template_string(FORM_CODE, error=f"کد اشتباه یا خطا: {e}"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
