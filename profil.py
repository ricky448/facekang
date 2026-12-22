from flask import Blueprint, request, redirect
import os, html
from werkzeug.utils import secure_filename
import data
from style import STYLE, navbar, cek_login

profil_bp = Blueprint('profil', __name__)

def foto_html(foto, size=90, font=52):
    if foto and (foto.lower().endswith(('.jpg','.jpeg','.png','.webp')) or foto.startswith('profil_')):
        return f'<img src="/static/uploads/{foto}" style="width:{size}px;height:{size}px;border-radius:50%;object-fit:cover;border:3px solid #E88A23;">'
    return f'<div style="width:{size}px;height:{size}px;background:#fff3e0;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:{font}px;margin:0 auto;">{html.escape(str(foto or "👤"))}</div>'

@profil_bp.route('/profil')
@profil_bp.route('/profil/<username>')
def profil(username=None):
    user = cek_login()
    if not user: return redirect('/login')
    target = username or user
    if target not in data.database:
        return STYLE + navbar() + '<div style="max-width:480px;margin:0 auto;padding:20px;text-align:center;">User ngga ketemu!</div></body></html>'
    foto = data.foto_user.get(target, "")
    bio = data.bio_user.get(target, "Halo, aku anak FaceKang! 😎")
    desa = data.desa_user.get(target, "Majalengka") if hasattr(data, 'desa_user') else "Majalengka"
    jml_post = len([p for p in data.pesan if p[2] == target])
    jml_teman = len(data.teman_saya.get(target, []))
    is_mine = (target == user)
    posts_html = ""
    for i in range(len(data.pesan)-1, -1, -1):
        post = data.pesan[i]
        if post[2] != target: continue
        teks, like, komens, nama_foto = post[0], post[1], post[3], post[4]
        # --- AMAN: teks di-escape ---
        teks_aman = html.escape(teks)
        foto_post = f'<img src="/static/uploads/{nama_foto}" style="width:100%;border-radius:14px;margin-top:10px;">' if nama_foto else ""
        posts_html += f'<div style="background:#fff;border-radius:18px;padding:14px;margin-bottom:12px;text-align:left;"><p style="margin:0;font-size:15px;line-height:1.5;">{teks_aman}</p>{foto_post}<div style="font-size:13px;color:#666;margin-top:10px;">❤️ {like} • 💬 {len(komens)} komentar</div></div>'
    if not posts_html:
        posts_html = '<div style="background:#fff;padding:20px;border-radius:18px;text-align:center;color:#999;">Belum ada postingan</div>'
    edit_btn = f'<a href="/profil/edit"><button style="width:100%;padding:12px;background:#163a1e;color:#fff;border:none;border-radius:14px;font-weight:800;">✏️ EDIT PROFIL</button></a>' if is_mine else f'<a href="/teman"><button style="width:100%;padding:12px;background:#E88A23;color:#fff;border:none;border-radius:14px;font-weight:800;">👥 Lihat Teman</button></a>'
    logout_btn = f'<a href="/logout"><button style="width:100%;padding:12px;background:#fff;color:#d32f2f;border:1.5px solid #ffcdd2;border-radius:14px;font-weight:800;margin-top:10px;">🚪 LOGOUT / KELUAR</button></a>' if is_mine else ""
    return STYLE + navbar() + f'''
    <div style="max-width:480px;margin:0 auto;padding:14px;">
      <div style="background:#fff;border-radius:20px;padding:24px 18px;text-align:center;box-shadow:0 2px 10px rgba(0,0,0,0.05);">
        {foto_html(foto)}
        <h2 style="margin:12px 0 2px;font-size:22px;">{html.escape(target)}</h2>
        <p style="margin:0;color:#888;font-size:13px;">📍 {html.escape(desa)} • Warga FaceKang</p>
        <p style="margin:12px 0;font-size:14px;line-height:1.5;color:#333;">{html.escape(bio)}</p>
        <div style="display:flex;justify-content:center;gap:20px;margin:14px 0;">
          <div><b>{jml_post}</b><br><span style="font-size:12px;color:#888;">Postingan</span></div>
          <div><b>{jml_teman}</b><br><span style="font-size:12px;color:#888;">Teman</span></div>
        </div>
        {edit_btn}
        {logout_btn}
      </div>
      <h3 style="margin:18px 4px 10px;">Postingan {html.escape(target)}:</h3>
      {posts_html}
      <div style="height:60px;"></div>
    </div></body></html>
    '''

@profil_bp.route('/profil/edit', methods=['GET','POST'])
def edit_profil():
    user = cek_login()
    if not user: return redirect('/login')
    if request.method == 'POST':
        bio = request.form.get('bio','').strip()[:200]
        desa = request.form.get('desa','Majalengka').strip()
        if 'foto' in request.files:
            file = request.files['foto']
            if file and file.filename != "":
                ext = file.filename.rsplit('.',1)[-1].lower() if '.' in file.filename else 'jpg'
                if ext in ['jpg','jpeg','png','webp']:
                    os.makedirs(data.UPLOAD_FOLDER, exist_ok=True)
                    nama_baru = f"profil_{user}_{os.urandom(4).hex()}.{ext}"
                    foto_lama = data.foto_user.get(user,"")
                    if foto_lama.startswith("profil_"):
                        try: os.remove(os.path.join(data.UPLOAD_FOLDER, foto_lama))
                        except: pass
                    file.save(os.path.join(data.UPLOAD_FOLDER, nama_baru))
                    data.foto_user[user] = nama_baru
        data.bio_user[user] = bio or "Halo, aku anak FaceKang! 😎"
        if not hasattr(data, 'desa_user'):
            data.desa_user = {}
        data.desa_user[user] = desa
        data.simpan()
        return redirect('/profil')
    bio_now = html.escape(data.bio_user.get(user, ""))
    desa_now = html.escape(data.desa_user.get(user, "Majalengka") if hasattr(data, 'desa_user') else "Majalengka")
    foto_now = data.foto_user.get(user, "")
    return STYLE + navbar() + f'''
    <div style="max-width:480px;margin:0 auto;padding:14px;">
      <div style="background:#fff;border-radius:20px;padding:22px;box-shadow:0 2px 10px rgba(0,0,0,0.05);">
        <h2 style="text-align:center;margin:0 0 16px;">✏️ Edit Profil</h2>
        <form method="POST" enctype="multipart/form-data">
          <p style="font-weight:700;font-size:14px;text-align:center;">Foto Profil Sekarang:</p>
          <div style="display:flex;justify-content:center;margin-bottom:10px;">{foto_html(foto_now, 100, 55)}</div>
          <label style="display:block;background:#f0f2f5;padding:14px;border-radius:14px;text-align:center;cursor:pointer;font-weight:700;font-size:14px;color:#333;">📸 GANTI FOTO PROFIL
  <input type="file" name="foto" accept="image/*" style="display:none;" onchange="document.getElementById('status_foto').innerText='✅ Foto dipilih: '+this.files[0].name">
</label>
<p id="status_foto" style="font-size:12px;color:#2e7d32;text-align:center;font-weight:700;"></p>
          <p style="font-size:12px;color:#999;text-align:center;">Pilih dari galeri HP kamu</p>
          <p style="font-weight:700;font-size:14px;margin:16px 0 8px;">Bio Kamu:</p>
          <textarea name="bio" maxlength="200" placeholder="Ceritain dikit tentang kamu..." style="width:100%;min-height:70px;border:1.5px solid #eee;border-radius:14px;padding:12px;font-size:15px;box-sizing:border-box;">{bio_now}</textarea>
          <p style="font-weight:700;font-size:14px;margin:16px 0 8px;">Asal Desa / Kecamatan:</p>
          <input name="desa" value="{desa_now}" placeholder="Contoh: Rajagaluh" style="width:100%;padding:13px;border:1.5px solid #eee;border-radius:14px;font-size:15px;box-sizing:border-box;">
          <button style="width:100%;padding:14px;background:#E88A23;color:#fff;border:none;border-radius:14px;font-weight:800;font-size:15px;margin-top:16px;">SIMPAN PROFIL 💾</button>
        </form>
        <br><a href="/profil" style="display:block;text-align:center;">Batal</a>
      </div>
    </div></body></html>
    '''