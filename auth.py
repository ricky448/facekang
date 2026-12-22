from flask import Blueprint, request, redirect, session
import os, smtplib, time, secrets, html
from email.message import EmailMessage
from werkzeug.security import generate_password_hash, check_password_hash
import data
from style import STYLE, cek_login

auth_bp = Blueprint('auth', __name__)

def kirim_otp_email(email_tujuan, kode):
    try:
        msg = EmailMessage()
        msg['Subject'] = 'Kode OTP FaceKang Kamu'
        msg['From'] = data.GMAIL_KAMU
        msg['To'] = email_tujuan
        msg.set_content(f"Halo Kang!\n\nKode OTP FaceKang kamu: {kode}\nBerlaku 5 menit.\n\n- Tim FaceKang")
        with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
            smtp.starttls()
            smtp.login(data.GMAIL_KAMU, data.GMAIL_APP_PASSWORD)
            smtp.send_message(msg)
        print(f"✅ OTP terkirim ke {email_tujuan}")
        return True
    except Exception as e:
        print("❌ Gagal kirim email:", e)
        print(f"🔑 MODE TES - OTP untuk {email_tujuan} adalah: {kode}")
        return False

def bungkus(judul, isi, sub=""):
    return STYLE + f'''
    <div style="min-height:100vh;display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;background:#fdf8f1;">
      <div style="width:100%;max-width:420px;background:#fff;border-radius:24px;padding:28px 22px;box-shadow:0 10px 30px rgba(0,0,0,0.08);box-sizing:border-box;text-align:center;">
        <div style="width:72px;height:72px;background:#E88A23;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:38px;margin:0 auto 12px;">🌾</div>
        <div style="font-weight:800;font-size:28px;color:#163a1e;line-height:1;">FaceKang</div>
        <div style="font-size:12px;color:#888;margin-bottom:6px;">Wadah Urang Lembur</div>
        <h2 style="font-size:20px;color:#163a1e;margin:14px 0 4px;">{judul}</h2>
        <p style="font-size:13px;color:#666;margin:0 0 16px;line-height:1.5;">{sub}</p>
        {isi}
      </div>
    </div>
    <style>
      input{{width:100%!important;box-sizing:border-box!important;padding:14px 14px!important;font-size:16px!important;border:1.5px solid #eee!important;border-radius:14px!important;outline:none;margin-bottom:12px!important;background:#fafafa;}}
      input:focus{{border-color:#E88A23!important;background:#fff;}}
      button{{width:100%!important;padding:14px!important;font-size:16px!important;font-weight:800!important;background:#E88A23!important;color:#fff!important;border:none!important;border-radius:14px!important;cursor:pointer;}}
      a{{color:#E88A23;text-decoration:none;font-weight:700;font-size:14px;}}
    </style>
    '''

def mata_script(id_input, id_mata):
    return f'''<script>document.getElementById("{id_mata}").onclick=function(){{let i=document.getElementById("{id_input}");let m=document.getElementById("{id_mata}");if(i.type==="password"){{i.type="text";m.innerText="🙈";}}else{{i.type="password";m.innerText="👁️";}}}};</script>'''

def cek_password_tersimpan(pw_input, data_tersimpan):
    # Format baru: (hash_werkzeug, email) -> len 2
    # Format lama: (garam, hash_sha256, email) -> len 3
    if len(data_tersimpan) == 2:
        return check_password_hash(data_tersimpan[0], pw_input)
    if len(data_tersimpan) >= 3:
        import hashlib
        garam, hash_lama = data_tersimpan[0], data_tersimpan[1]
        # Kalau hash lama masih SHA256 (64 karakter hex)
        if len(hash_lama) == 64:
            return hashlib.sha256((pw_input+garam).encode()).hexdigest() == hash_lama
        # Kalau udah format baru tapi ke-simpen 3 item
        return check_password_hash(hash_lama, pw_input)
    return False

@auth_bp.route('/')
def depan():
    if cek_login(): return redirect('/home')
    isi = '''
    <a href="/daftar"><button>DAFTAR DULU</button></a><br><br>
    <a href="/login"><button style="background:#163a1e!important;">LOGIN</button></a>
    <p style="font-size:12px;color:#999;margin-top:16px;">Facebook buatan Kang, buat warga Majalengka!</p>
    '''
    return bungkus("Selamat Datang!", isi, "Terhubung, berkolaborasi, & tumbuh bersama")

@auth_bp.route('/daftar', methods=['GET','POST'])
def daftar():
    if request.method == 'POST':
        user = request.form['user'].strip(); pw = request.form['pw']; email = request.form['email'].strip().lower()
        if not user or not pw or not email: return bungkus("Lengkapi Semua!", '<a href="/daftar">Balik</a>')
        if len(pw) < 6: return bungkus("Password Min 6 Karakter!", '<a href="/daftar">Balik</a>')
        if user in data.database: return bungkus("Username Udah Ada!", '<a href="/login">Login aja</a>')
        for u,d in data.database.items():
            if len(d)>=2 and d[-1]==email: return bungkus("Email Udah Dipake!", '<a href="/login">Login aja</a>')
        kode = f"{secrets.randbelow(900000)+100000:06d}"
        data.otp_simpan[email] = [kode, time.time()+300, user, pw]
        kirim_otp_email(email, kode)
        session['email_otp'] = email
        return redirect('/verifikasi')
    isi = '''<form method="POST"><input name="user" placeholder="Username baru" required><br><input name="email" type="email" placeholder="Email Gmail kamu" required><br>
    <div style="position:relative;"><input id="pw_daftar" name="pw" type="password" placeholder="Password (min 6 karakter)" required style="padding-right:44px!important;"><span id="mata_daftar" style="position:absolute;right:12px;top:14px;cursor:pointer;font-size:18px;">👁️</span></div>
    <button>DAFTAR & KIRIM OTP</button></form>''' + mata_script("pw_daftar","mata_daftar") + '''<br><a href="/">Balik</a>'''
    return bungkus("Daftar FaceKang", isi, "Daftar pake Email, nanti dikirim kode OTP")

@auth_bp.route('/verifikasi', methods=['GET','POST'])
def verifikasi():
    email = session.get('email_otp','')
    if not email or email not in data.otp_simpan: return redirect('/daftar')
    if request.method == 'POST':
        kode_input = request.form['kode'].strip()
        kode_benar, expired, user, pw = data.otp_simpan[email]
        if time.time() > expired:
            del data.otp_simpan[email]
            return bungkus("OTP Kedaluwarsa! ⏰", '<a href="/daftar">Daftar Ulang</a>')
        if kode_input == kode_benar:
            # --- AMAN: hash pake werkzeug scrypt ---
            hash_baru = generate_password_hash(pw)
            data.database[user] = (hash_baru, email)
            data.teman_saya[user] = []; data.bio_user[user] = "Halo, aku anak FaceKang! 😎"; data.foto_user[user] = "😎"
            del data.otp_simpan[email]; session.pop('email_otp', None); data.simpan()
            return bungkus("Berhasil! ✅", f'<p>Akun <b>{html.escape(user)}</b> udah terverifikasi!</p><a href="/login"><button>LOGIN SEKARANG</button></a>')
        else: return bungkus("Kode Salah! ❌", '<a href="/verifikasi">Coba Lagi</a>')
    isi = f'''<form method="POST"><input name="kode" placeholder="Masukkan 6 digit OTP" maxlength="6" inputmode="numeric" style="text-align:center;letter-spacing:8px;font-size:22px!important;font-weight:800;"><br><button>VERIFIKASI</button></form><br><a href="/lupa">Lupa Password?</a> | <a href="/daftar">Ganti Email</a>'''
    return bungkus("Cek Email Kamu 📩", isi, f"Kode OTP dikirim ke <b>{html.escape(email)}</b><br>Cek Spam / Promosi. Berlaku 5 menit.")

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = request.form['user'].strip(); pw = request.form['pw']
        # Kunci 3x salah = ke-kunci 15 menit
        kunci = data.gagal.get(user)
        if isinstance(kunci, dict) and kunci.get('jml',0) >= 3 and time.time() < kunci.get('sampai',0):
            sisa = int((kunci['sampai']-time.time())/60)+1
            return bungkus("DIKUNCI! 🔒", f'<p>Coba lagi {sisa} menit lagi Kang.</p><a href="/login">Balik</a>')
        if user not in data.database: return bungkus("User Nggak Ada!", '<a href="/daftar">Daftar dulu</a>')
        if cek_password_tersimpan(pw, data.database[user]):
            # Kalau masih hash lama, upgrade ke hash baru otomatis
            if len(data.database[user]) >= 3:
                email_lama = data.database[user][2]
                data.database[user] = (generate_password_hash(pw), email_lama)
                data.simpan()
            data.gagal[user] = {'jml':0, 'sampai':0}
            session['user']=user
            session.permanent = True
            return redirect('/home')
        else:
            lama = data.gagal.get(user, {'jml':0, 'sampai':0})
            jml = lama.get('jml',0)+1 if isinstance(lama, dict) else 1
            sampai = time.time()+900 if jml >= 3 else 0
            data.gagal[user] = {'jml': jml, 'sampai': sampai}
            if jml >= 3:
                return bungkus("Password Salah 3x! 🔒", '<p>Akun dikunci 15 menit.</p><a href="/lupa">Lupa Password?</a>')
            return bungkus("Password Salah! ❌", f'<p>Sisa: {3-jml}x</p><a href="/login">Coba Lagi</a>')
    isi = '''<form method="POST"><input name="user" placeholder="Username" required><br>
    <div style="position:relative;"><input id="pw_login" name="pw" type="password" placeholder="Password" required style="padding-right:44px!important;"><span id="mata_login" style="position:absolute;right:12px;top:14px;cursor:pointer;font-size:18px;">👁️</span></div>
    <button>LOGIN</button></form>''' + mata_script("pw_login","mata_login") + '''<br><a href="/lupa">Lupa Password?</a> | <a href="/daftar">Daftar + OTP</a><br><br><a href="/">Balik</a>'''
    return bungkus("Login FaceKang", isi, "Masuk lagi ke Wadah Urang Lembur")

@auth_bp.route('/logout', methods=['GET','POST'])
def logout():
    session.clear()
    return bungkus("Udah Logout!", '<a href="/login"><button>Login Lagi</button></a>')

# --- LUPA PASSWORD ---
reset_otp = {}
@auth_bp.route("/lupa", methods=["GET","POST"])
def lupa():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        user_cari = None
        for u,d in data.database.items():
            if len(d) >= 2 and d[-1] == email:
                user_cari = u
                break
        if not user_cari:
            return bungkus("Email Tidak Terdaftar!", "<a href='/lupa'>Coba Lagi</a>")
        kode = f"{secrets.randbelow(900000)+100000:06d}"
        reset_otp[email] = (kode, time.time()+300)
        kirim_otp_email(email, kode)
        return redirect(f"/reset?email={email}")
    isi = """<form method=POST><input name=email type=email placeholder="Gmail Kamu" required><button>Kirim Kode OTP</button></form><br><a href=/login>Balik ke Login</a>"""
    return bungkus("Lupa Password", isi, "Masukin Gmail kamu, nanti dikirim OTP")

@auth_bp.route("/reset", methods=["GET","POST"])
def reset():
    email = request.args.get("email") or request.form.get("email")
    if request.method == "POST":
        otp = request.form.get("otp","").strip()
        pw_baru = request.form.get("pw","")
        data_otp = reset_otp.get(email)
        if not data_otp or data_otp[0] != otp:
            return bungkus("OTP Salah!", "<a href='/lupa'>Coba Lagi</a>")
        if time.time() > data_otp[1]:
            reset_otp.pop(email, None)
            return bungkus("OTP Kedaluwarsa! ⏰", "<a href='/lupa'>Minta Lagi</a>")
        if len(pw_baru) < 6:
            return bungkus("Password Min 6 Karakter!", "<a href='/lupa'>Balik</a>")
        for u,d in list(data.database.items()):
            if len(d) >= 2 and d[-1] == email:
                data.database[u] = (generate_password_hash(pw_baru), email)
        data.simpan()
        reset_otp.pop(email, None)
        return bungkus("Password Berhasil Diganti!", "<a href='/login'><button>Login Sekarang</button></a>")
    isi = f"""<form method=POST><input type=hidden name=email value="{html.escape(str(email))}"><input name=otp placeholder="Kode OTP 6 Digit" required><div style="position:relative;"><input id="pw_reset" name="pw" type="password" placeholder="Password Baru (min 6)" required style="padding-right:44px!important;"><span id="mata_reset" style="position:absolute;right:12px;top:14px;cursor:pointer;">👁️</span></div><button>Ganti Password</button></form>""" + mata_script("pw_reset","mata_reset")
    return bungkus("Reset Password", isi, f"Kode OTP dikirim ke {html.escape(str(email))}")