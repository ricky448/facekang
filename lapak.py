from flask import Blueprint, request, redirect
import os, html
from urllib.parse import quote
from werkzeug.utils import secure_filename
import data
from style import STYLE, navbar, cek_login

lapak_bp = Blueprint('lapak', __name__)

def get_lapak():
    if not hasattr(data, 'lapak'):
        data.lapak = []
    return data.lapak

def foto_penjual_html(foto, size=32):
    if foto and (str(foto).lower().endswith(('.jpg','.jpeg','.png','.webp')) or str(foto).startswith('profil_')):
        return f'<img src="/static/uploads/{html.escape(str(foto))}" style="width:{size}px;height:{size}px;border-radius:50%;object-fit:cover;">'
    return f'<div style="width:{size}px;height:{size}px;background:#fff3e0;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:16px;">{html.escape(str(foto or "👤"))}</div>'

@lapak_bp.route('/lapak')
def lapak():
    user = cek_login()
    if not user: return redirect('/login')
    items = get_lapak()

    cards = ""
    for i in range(len(items)-1, -1, -1):
        p = items[i]
        if isinstance(p, dict):
            nama = p.get('nama',''); harga = p.get('harga',''); desk = p.get('desk',''); foto = p.get('foto',''); penjual = p.get('penjual',''); wa = p.get('wa',''); desa = p.get('desa','Majalengka')
        else:
            nama, harga, desk, foto, penjual, wa = p[0], p[1], p[2], p[3], p[4], p[5] if len(p)>5 else ""
            desa = "Majalengka"
        foto_produk = f'<img src="/static/uploads/{html.escape(str(foto))}" style="width:100%;height:150px;object-fit:cover;border-radius:14px 14px 0 0;">' if foto else '<div style="width:100%;height:150px;background:#fff3e0;display:flex;align-items:center;justify-content:center;font-size:50px;border-radius:14px 14px 0 0;">🛒</div>'
        foto_penjual = data.foto_user.get(penjual, "")
        hapus_btn = f'<form method="POST" action="/lapak/hapus/{i}" style="margin:8px 0 0;"><button style="width:100%;padding:8px;background:#ffebee;color:#d32f2f;border:none;border-radius:10px;font-size:12px;">🗑️ Hapus Lapak Saya</button></form>' if penjual == user else ""
        # --- AMAN: wa cuma angka, nama di-quote ---
        wa_aman = ''.join(c for c in str(wa) if c.isdigit())
        wa_link = f"https://wa.me/{wa_aman}?text={quote(f'Halo Kang, mau pesan {nama} di FaceKang')}" if wa_aman else "#"
        wa_btn = f'<a href="{wa_link}" target="_blank"><button style="width:100%;padding:11px;background:#25D366;color:#fff;border:none;border-radius:12px;font-weight:800;font-size:14px;">💬 Pesan via WA</button></a>' if wa_aman else ""

        cards += f'''
        <div style="background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,0.06);">
          {foto_produk}
          <div style="padding:12px;">
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">{foto_penjual_html(foto_penjual, 28)}<span style="font-size:13px;font-weight:700;">{html.escape(str(penjual))}</span><span style="font-size:11px;color:#999;">• 📍 {html.escape(str(desa))}</span></div>
            <b style="font-size:15px;line-height:1.3;display:block;">{html.escape(str(nama))}</b>
            <p style="font-size:13px;color:#666;margin:6px 0;line-height:1.4;">{html.escape(str(desk))}</p>
            <div style="font-size:17px;font-weight:800;color:#E88A23;margin:6px 0;">Rp {html.escape(str(harga))}</div>
            {wa_btn}
            {hapus_btn}
          </div>
        </div>'''
    if not cards:
        cards = '<div style="background:#fff;padding:24px;border-radius:18px;text-align:center;color:#999;grid-column:1/-1;">Belum ada yang jualan!<br>Jadi penjual pertama di Majalengka! 🌾</div>'

    return STYLE + navbar() + f'''
    <div style="max-width:480px;margin:0 auto;padding:14px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <h2 style="margin:0;font-size:20px;">🏪 Lapak UMKM</h2>
        <a href="/lapak/tambah"><button style="width:auto;padding:10px 16px;background:#E88A23;color:#fff;border:none;border-radius:20px;font-weight:800;font-size:13px;">+ JUALAN</button></a>
      </div>
      <p style="font-size:13px;color:#666;margin:0 0 14px;">Jualan khusus warga Majalengka. Langsung chat penjual via WA.</p>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">{cards}</div>
      <div style="height:60px;"></div>
    </div></body></html>
    '''

@lapak_bp.route('/lapak/tambah', methods=['GET','POST'])
def tambah():
    user = cek_login()
    if not user: return redirect('/login')
    if request.method == 'POST':
        nama = request.form.get('nama','').strip()
        harga = request.form.get('harga','').strip()
        desk = request.form.get('desk','').strip()
        wa = request.form.get('wa','').strip().replace('+','').replace(' ','').replace('-','')
        if wa.startswith('08'):
            wa = '62' + wa[1:]
        # WA cuma boleh angka
        wa = ''.join(c for c in wa if c.isdigit())
        desa = request.form.get('desa','Majalengka').strip() or "Majalengka"
        nama_foto = ""
        if 'foto' in request.files:
            file = request.files['foto']
            if file and file.filename != "":
                ext = file.filename.rsplit('.',1)[-1].lower() if '.' in file.filename else 'jpg'
                if ext in ['jpg','jpeg','png','webp']:
                    os.makedirs(data.UPLOAD_FOLDER, exist_ok=True)
                    nama_foto = f"lapak_{user}_{os.urandom(4).hex()}.{ext}"
                    file.save(os.path.join(data.UPLOAD_FOLDER, nama_foto))
        if nama and harga:
            get_lapak().append({'nama':nama,'harga':harga,'desk':desk,'foto':nama_foto,'penjual':user,'wa':wa,'desa':desa})
            data.simpan()
            return redirect('/lapak')
    desa_now = html.escape(data.desa_user.get(user, "Majalengka") if hasattr(data, 'desa_user') else "Majalengka")
    return STYLE + navbar() + f'''
    <div style="max-width:480px;margin:0 auto;padding:14px;">
      <div style="background:#fff;border-radius:20px;padding:22px;box-shadow:0 2px 10px rgba(0,0,0,0.05);">
        <h2 style="text-align:center;margin:0 0 16px;">🏪 Jualan di Lapak</h2>
        <form method="POST" enctype="multipart/form-data">
          <p style="font-weight:700;font-size:14px;">Foto Produk:</p>
          <label style="display:block;background:#f0f2f5;padding:14px;border-radius:14px;text-align:center;cursor:pointer;font-weight:700;font-size:14px;">📸 PILIH FOTO PRODUK
            <input type="file" name="foto" accept="image/*" style="display:none;" onchange="document.getElementById('status_lapak').innerText='✅ Foto dipilih: '+this.files[0].name">
          </label>
          <p id="status_lapak" style="font-size:12px;color:#2e7d32;text-align:center;font-weight:700;"></p>
          <p style="font-weight:700;font-size:14px;">Nama Produk:</p>
          <input name="nama" placeholder="Contoh: Keripik Singkong" required style="width:100%;padding:13px;border:1.5px solid #eee;border-radius:14px;font-size:15px;box-sizing:border-box;">
          <p style="font-weight:700;font-size:14px;">Harga (angka aja):</p>
          <input name="harga" placeholder="15000" inputmode="numeric" required style="width:100%;padding:13px;border:1.5px solid #eee;border-radius:14px;font-size:15px;box-sizing:border-box;">
          <p style="font-weight:700;font-size:14px;">Deskripsi:</p>
          <textarea name="desk" placeholder="Rasa apa aja, ukuran, dll..." style="width:100%;min-height:70px;border:1.5px solid #eee;border-radius:14px;padding:12px;font-size:15px;box-sizing:border-box;"></textarea>
          <p style="font-weight:700;font-size:14px;">No WA (yang bisa dihubungi pembeli):</p>
          <input name="wa" placeholder="0812xxxxxx" required style="width:100%;padding:13px;border:1.5px solid #eee;border-radius:14px;font-size:15px;box-sizing:border-box;">
          <p style="font-weight:700;font-size:14px;">Desa / Kecamatan:</p>
          <input name="desa" value="{desa_now}" style="width:100%;padding:13px;border:1.5px solid #eee;border-radius:14px;font-size:15px;box-sizing:border-box;">
          <button style="width:100%;padding:14px;background:#E88A23;color:#fff;border:none;border-radius:14px;font-weight:800;font-size:15px;margin-top:16px;">PASANG JUALAN 🚀</button>
        </form>
        <br><a href="/lapak" style="display:block;text-align:center;">Batal</a>
      </div>
    </div></body></html>
    '''

@lapak_bp.route('/lapak/hapus/<int:id>', methods=['POST'])
def hapus_lapak(id):
    user = cek_login()
    if not user: return redirect('/login')
    items = get_lapak()
    if 0 <= id < len(items):
        p = items[id]
        penjual = p.get('penjual') if isinstance(p, dict) else p[4]
        foto = p.get('foto') if isinstance(p, dict) else p[3]
        if penjual == user:
            if foto:
                try: os.remove(os.path.join(data.UPLOAD_FOLDER, foto))
                except: pass
            items.pop(id)
            data.simpan()
    return redirect('/lapak')