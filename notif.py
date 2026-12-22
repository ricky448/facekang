from flask import Blueprint, redirect
import html
import data
from style import STYLE, navbar, cek_login

notif_bp = Blueprint('notif', __name__)

@notif_bp.route('/notif')
def notif():
    user = cek_login()
    if not user: return redirect('/login')

    notifs = []

    # Cek semua postingan
    for i, post in enumerate(data.pesan):
        if len(post) < 6:
            post.append([])
        teks, like, pemilik, komens, foto, likers = post[0], post[1], post[2], post[3], post[4], post[5]

        # Kalau ini postingan kamu
        if pemilik == user:
            # Siapa aja yang like postingan kamu (selain kamu sendiri)
            for liker in likers:
                if liker != user:
                    # --- AMAN: liker + teks di-escape ---
                    notifs.append((f"❤️ <b>{html.escape(liker)}</b> menyukai postingan kamu: &quot;{html.escape(teks[:40])}...&quot;", "like"))
            # Siapa aja yang komen
            for k in komens:
                # k format baru "Nama: isi", format lama "<b>Nama:</b> isi" -> bersihin dulu
                k_bersih = k.replace("<b>", "").replace("</b>", "")
                # Jangan notif komen sendiri
                if not k_bersih.startswith(f"{user}:"):
                    notifs.append((f"💬 {html.escape(k_bersih)}", "komen"))

    # Balik biar yang terbaru di atas
    notifs = notifs[::-1]

    if not notifs:
        isi = '<div style="background:#fff;padding:30px 18px;border-radius:18px;text-align:center;color:#999;">🔔<br><br>Belum ada notifikasi.<br><span style="font-size:13px;">Coba posting, nanti kalau ada yang like / komen, muncul di sini.</span></div>'
    else:
        isi = ""
        for teks_notif, tipe in notifs:
            icon_bg = "#ffeef2" if tipe == "like" else "#e8f5e9"
            isi += f'<div style="background:#fff;border-radius:16px;padding:14px;margin-bottom:10px;text-align:left;display:flex;gap:10px;align-items:flex-start;"><div style="width:40px;height:40px;background:{icon_bg};border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0;">{"❤️" if tipe=="like" else "💬"}</div><div style="font-size:14px;line-height:1.5;">{teks_notif}</div></div>'

    return STYLE + navbar() + f'''
    <div style="max-width:480px;margin:0 auto;padding:14px;">
      <h2 style="margin:0 0 14px;font-size:20px;">🔔 Notifikasi</h2>
      {isi}
      <div style="height:60px;"></div>
    </div></body></html>
    '''