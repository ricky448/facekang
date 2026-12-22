from flask import Blueprint, request, redirect
import html
import data
from style import STYLE, navbar, cek_login

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/chat')
def daftar_chat():
    saya = cek_login()
    if not saya: return redirect('/login')
    hasil = ""
    for t in data.teman_saya.get(saya, []):
        k = data.kunci_chat(saya, t); jml = len(data.chats.get(k, []))
        terakhir = data.chats.get(k, [])[-1][1] if jml > 0 else "Belum ada chat!"
        if len(terakhir) > 35: terakhir = terakhir[:35] + "..."
        hasil += f'<a href="/chat/{html.escape(t)}" style="text-decoration:none; color:black;"><div class="pesan-box">👤 <b>{html.escape(t)}</b> <span style="float:right; background:#1877F2; color:white; padding:2px 8px; border-radius:10px; font-size:11px;">{jml}</span><br><small style="color:#666;">{html.escape(terakhir)}</small></div></a>'
    if not hasil: hasil = "<p>Belum punya teman!</p><a href='/teman'><button>CARI TEMAN</button></a>"
    return STYLE + navbar() + f'<div class="kotak"><h2>💬 Chat Kang</h2>{hasil}</div>'

@chat_bp.route('/chat/<nama>', methods=['GET','POST'])
def chat(nama):
    saya = cek_login()
    if not saya: return redirect('/login')
    if nama not in data.database: return redirect('/chat')
    if nama not in data.teman_saya.get(saya, []):
        return STYLE + navbar() + f'<div class="kotak"><h2>Belum Berteman!</h2><form action="/tambah_teman/{html.escape(nama)}" method="POST"><button>+ Tambah Teman</button></form><br><a href="/chat">Balik</a></div>'
    k = data.kunci_chat(saya, nama)
    if k not in data.chats: data.chats[k] = []
    if request.method == 'POST':
        isi = request.form.get('isi','').strip()
        if isi: data.chats[k].append([saya, isi]); data.simpan()
        return redirect(f'/chat/{nama}')
    isi_chat = ""
    for pengirim, teks in data.chats[k]:
        # --- AMAN: teks chat di-escape ---
        teks_aman = html.escape(teks)
        pengirim_aman = html.escape(pengirim)
        isi_chat += f'<div class="chat-saya"><b>Kamu:</b><br>{teks_aman}</div>' if pengirim == saya else f'<div class="chat-dia"><b>{pengirim_aman}:</b><br>{teks_aman}</div>'
    if not isi_chat: isi_chat = "<p>Belum ada pesan.</p>"
    return STYLE + navbar() + f'''<div class="kotak"><h2>💬 Chat sama {html.escape(str(data.foto_user.get(nama,"😎")))} {html.escape(nama)}</h2><div style="max-height:300px; overflow-y:auto;">{isi_chat}</div><form method="POST" style="display:flex; margin-top:10px;"><input name="isi" placeholder="Ketik pesan..." style="margin:0; border-radius:15px 0 0 15px;"><button style="width:auto; padding:10px 15px; border-radius:0 15px 15px 0; margin:0;">➤</button></form><br><a href="/chat">← Semua Chat</a></div>'''