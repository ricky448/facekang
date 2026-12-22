from flask import Blueprint, request, redirect
import html
import data
from style import STYLE, navbar, cek_login

teman_bp = Blueprint('teman', __name__)

@teman_bp.route('/teman')
def teman():
    saya = cek_login()
    if not saya: return redirect('/login')
    cari = request.args.get('cari','').lower()
    daftar = list(data.database.keys())
    if cari: daftar = [u for u in data.database.keys() if cari in u.lower()]
    hasil = ""
    for u in daftar:
        if u == saya: continue
        u_aman = html.escape(u)
        if u in data.teman_saya.get(saya, []):
            tombol = f'<button class="abu">✅ Sudah Berteman</button> <a href="/chat/{u_aman}"><button class="hijau" style="background:#16a34a;">💬 Chat</button></a>'
        else:
            tombol = f'<form action="/tambah_teman/{u_aman}" method="POST" style="display:inline;"><button class="biru-kecil">+ Tambah Teman</button></form>'
        hasil += f'<div class="pesan-box">👤 {u_aman} <br>{tombol} <a href="/profil_teman/{u_aman}"><button class="biru-kecil" style="background:#64748b;">Lihat Profil</button></a></div>'
    if not hasil: hasil = f"<p>Teman '{html.escape(cari)}' nggak ketemu Kang!</p>" if cari else "<p>Belum ada teman lain</p>"
    teman_list = "".join([f'<div class="pesan-box">✅ {html.escape(t)} <a href="/chat/{html.escape(t)}"><button class="hijau" style="width:auto; padding:5px 10px; font-size:11px;">💬 Chat</button></a></div>' for t in data.teman_saya.get(saya,[])])
    if not teman_list: teman_list = "<p>Kang belum punya teman</p>"
    return STYLE + navbar() + f'<div class="kotak"><h2>👥 Cari Teman</h2><form method="GET"><input name="cari" placeholder="Ketik nama teman Kang..." value="{html.escape(cari)}"><br><button>CARI TEMAN</button></form><br><h3>Semua Orang:</h3>{hasil}<h3>Teman Kang:</h3>{teman_list}</div>'

@teman_bp.route('/tambah_teman/<nama>', methods=['POST'])
def tambah_teman(nama):
    saya = cek_login()
    if not saya: return redirect('/login')
    if saya not in data.teman_saya: data.teman_saya[saya] = []
    if nama not in data.teman_saya: data.teman_saya[nama] = []
    if nama in data.database and nama != saya and nama not in data.teman_saya[saya]:
        data.teman_saya[saya].append(nama); data.teman_saya[nama].append(saya); data.simpan()
    return redirect('/teman')

@teman_bp.route('/profil_teman/<nama>')
def profil_teman(nama):
    saya = cek_login()
    if not saya: return redirect('/login')
    if nama not in data.database: return STYLE + navbar() + '<div class="kotak"><h2>Teman nggak ada!</h2><a href="/teman">Balik</a></div>'
    sudah = nama in data.teman_saya.get(saya, [])
    nama_aman = html.escape(nama)
    tombol = f'<button class="abu">✅ Sudah Berteman</button><br><br><a href="/chat/{nama_aman}"><button class="hijau">💬 CHAT {nama_aman}</button></a>' if sudah else f'<form action="/tambah_teman/{nama_aman}" method="POST"><button>+ Tambah Teman</button></form>'
    # AMAN: Email TIDAK ditampilin, cuma Desa + Bio
    bio_aman = html.escape(data.bio_user.get(nama,""))
    desa_aman = html.escape(data.desa_user.get(nama,"Majalengka") if hasattr(data, 'desa_user') else "Majalengka")
    foto_aman = html.escape(str(data.foto_user.get(nama,"😎")))
    return STYLE + navbar() + f'<div class="kotak"><h2>👤 Profil {nama_aman}</h2><p style="font-size:50px;">{foto_aman}</p><p>Nama: {nama_aman}</p><p>📍 Desa: {desa_aman}</p><p>Bio: {bio_aman}</p><p>Status: Member FaceKang ✅</p>{tombol}<br><br><a href="/teman">Balik</a></div>'