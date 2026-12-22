import html
from flask import Blueprint, request, redirect
import os
from werkzeug.utils import secure_filename
import data
from style import STYLE, navbar, cek_login

beranda_bp = Blueprint('beranda', __name__)

def avatar_html(foto, size=40):
    # Kalau foto-nya file upload, tampilin <img>. Kalau masih emoji, tampilin emoji.
    if foto and (str(foto).lower().endswith(('.jpg','.jpeg','.png','.webp')) or str(foto).startswith('profil_')):
        return f'<img src="/static/uploads/{html.escape(str(foto))}" style="width:{size}px;height:{size}px;border-radius:50%;object-fit:cover;flex-shrink:0;">'
    return f'<div style="width:{size}px;height:{size}px;background:#fff3e0;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:22px;flex-shrink:0;">{html.escape(str(foto or "👤"))}</div>'

def get_likers(post):
    if len(post) < 6:
        post.append([])
    return post[5]

@beranda_bp.route('/home', methods=['GET','POST'])
def home():
    user = cek_login()
    if not user: return redirect('/login')
    if request.method == 'POST':
        isi = request.form.get('isi','')
        nama_foto = ""
        if 'foto' in request.files:
            file = request.files['foto']
            if file and file.filename != "" and data.boleh(file.filename):
                aman = secure_filename(file.filename)
                nama_foto = f"{user}_{os.urandom(4).hex()}_{aman}"
                file.save(os.path.join(data.UPLOAD_FOLDER, nama_foto))
        if isi.strip() != "" or nama_foto != "":
            data.pesan.append([f"{isi}", 0, user, [], nama_foto, []])
            data.simpan()
        return redirect('/home')

    list_pesan = ""
    for i in range(len(data.pesan)-1, -1, -1):
        post = data.pesan[i]
        teks, like, pemilik, komens, nama_foto = post[0], post[1], post[2], post[3], post[4]
        likers = get_likers(post)
        udah_like = user in likers
        foto_profil = data.foto_user.get(pemilik, "😎")

        hapus_btn = f'<form method="POST" action="/hapus/{i}" style="display:inline;"><button style="background:none;border:none;color:#999;font-size:12px;cursor:pointer;">🗑️ Hapus</button></form>' if pemilik == user else ""
        # --- AMAN: semua komen di-escape, tag <b> lama dihapus biar ngga bisa nyusup ---
        komen_html = ""
        for k in komens:
            k_bersih = k.replace("<b>", "").replace("</b>", "")
            komen_html += f'<div style="background:#f0f2f5;padding:8px 12px;border-radius:14px;margin-top:6px;font-size:14px;text-align:left;">{html.escape(k_bersih)}</div>'
        foto_html = f'<img src="/static/uploads/{html.escape(nama_foto)}" style="width:100%;border-radius:14px;margin-top:10px;display:block;">' if nama_foto else ""
        like_style = "background:#ffeef2;color:#e91e63;" if udah_like else "background:#f0f2f5;color:#333;"

        list_pesan += f'''
        <div style="background:#fff;border-radius:18px;padding:14px;margin-bottom:14px;box-shadow:0 2px 10px rgba(0,0,0,0.05);text-align:left;">
          <div style="display:flex;align-items:center;gap:10px;min-width:0;">
            {avatar_html(foto_profil, 40)}
            <div style="flex:1;min-width:0;"><b style="font-size:15px;">{html.escape(pemilik)}</b><div style="font-size:11px;color:#999;">Warga FaceKang • Baru saja</div></div>
            {hapus_btn}
          </div>
          <p style="font-size:15px;line-height:1.5;margin:12px 0 0;white-space:pre-wrap;word-break:break-word;">{html.escape(teks)}</p>
          {foto_html}
          <div style="font-size:13px;color:#666;margin-top:10px;border-bottom:1px solid #eee;padding-bottom:8px;">❤️ {like} suka • 💬 {len(komens)} komentar</div>
          <div style="display:flex;gap:8px;margin-top:10px;">
            <form method="POST" action="/like/{i}" style="flex:1;margin:0;"><button style="width:100%;padding:10px;border:none;border-radius:12px;font-weight:700;cursor:pointer;{like_style}">{'❤️ Udah Like' if udah_like else '🤍 Like'}</button></form>
          </div>
          {komen_html}
          <form method="POST" action="/komen/{i}" style="display:flex;margin-top:10px;gap:0;"><input name="komen" placeholder="Tulis komentar..." required style="flex:1;min-width:0;margin:0;border-radius:14px 0 0 14px;border:1.5px solid #eee;padding:10px;"><button style="width:auto;padding:10px 14px;border-radius:0 14px 14px 0;background:#E88A23;color:#fff;border:none;font-weight:700;">Kirim</button></form>
        </div>'''

    if not list_pesan: list_pesan = "<div style='background:#fff;padding:20px;border-radius:18px;text-align:center;color:#999;'>Belum ada postingan!<br>Jadi yang pertama posting Kang! 🌾</div>"

    return STYLE + navbar() + f'''
    <div style="max-width:480px;margin:0 auto;padding:14px;">
      <div style="background:#fff;border-radius:18px;padding:14px;box-shadow:0 2px 10px rgba(0,0,0,0.05);">
        <div style="display:flex;gap:10px;align-items:center;min-width:0;">{avatar_html(data.foto_user.get(user,"😎"), 40)}<b style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">Apa yang Kang pikirkan, {html.escape(user)}?</b></div>
        <form method="POST" enctype="multipart/form-data" style="margin-top:12px;">
          <textarea name="isi" placeholder="Tulis status Kang..." style="width:100%;min-height:70px;border:1.5px solid #eee;border-radius:14px;padding:12px;font-size:15px;box-sizing:border-box;outline:none;resize:none;"></textarea>
          <input type="file" name="foto" accept="image/*" style="margin:10px 0;font-size:13px;">
          <button style="width:100%;padding:13px;background:#E88A23;color:#fff;border:none;border-radius:14px;font-weight:800;font-size:15px;">POSTING 📸</button>
        </form>
      </div>
      <h3 style="font-size:16px;margin:18px 4px 10px;">Beranda:</h3>
      {list_pesan}
      <div style="height:80px;"></div>
    </div></body></html>
    '''

@beranda_bp.route('/like/<int:id>', methods=['POST'])
def like(id):
    user = cek_login()
    if not user: return redirect('/login')
    if 0 <= id < len(data.pesan):
        likers = get_likers(data.pesan[id])
        if user in likers:
            likers.remove(user)
            data.pesan[id][1] = max(0, data.pesan[id][1]-1)
        else:
            likers.append(user)
            data.pesan[id][1] += 1
        data.simpan()
    return redirect('/home')

@beranda_bp.route('/komen/<int:id>', methods=['POST'])
def komen(id):
    user = cek_login()
    if not user: return redirect('/login')
    isi = request.form.get('komen','').strip()
    if 0 <= id < len(data.pesan) and isi:
        # Simpan polos aja, nanti di-escape pas ditampilin
        data.pesan[id][3].append(f"{user}: {isi}")
        data.simpan()
    return redirect('/home')

@beranda_bp.route('/hapus/<int:id>', methods=['POST'])
def hapus(id):
    user = cek_login()
    if not user: return redirect('/login')
    if 0 <= id < len(data.pesan) and data.pesan[id][2] == user:
        if data.pesan[id][4]:
            try: os.remove(os.path.join(data.UPLOAD_FOLDER, data.pesan[id][4]))
            except: pass
        data.pesan.pop(id); data.simpan()
    return redirect('/home')