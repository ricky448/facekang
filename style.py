from flask import session
import data

def cek_login():
    # Balikin nama user kalau udah login, kalau belum balikin None
    # Di auth.py, `if cek_login():` tetep jalan karena nama user itu True
    if 'user' not in session: return None
    u = session['user']
    if u not in data.database:
        session.pop('user', None)
        return None
    return u

def navbar():
    user = session.get('user','')
    foto = data.foto_user.get(user, "")
    if foto and (foto.endswith(('.jpg','.jpeg','.png','.webp')) or foto.startswith('profil_')):
        avatar = f'<img src="/static/uploads/{foto}" style="width:32px;height:32px;border-radius:50%;object-fit:cover;border:2px solid white;">'
    elif foto:
        avatar = f'<span style="font-size:22px;line-height:1;">{foto}</span>'
    else:
        avatar = '👤'

    return f"""
    <div style="background:#1877F2; color:white; position:sticky; top:0; z-index:99; padding:10px 16px 12px 16px;">
      <div style="display:flex; justify-content:space-between; align-items:center; max-width:480px; margin:0 auto;">
        <div style="color:white; font-weight:800; font-size:18px; white-space:nowrap; display:flex; align-items:center; gap:4px; padding-left:2px; cursor:default; user-select:none; pointer-events:none;"><span>📘</span><span>FaceKang</span></div>
        <div style="display:flex; align-items:center; gap:12px; font-size:19px;">
            <a href="/home" style="color:white; text-decoration:none;">🏠</a>
            <a href="/teman" style="color:white; text-decoration:none;">👥</a>
            <a href="/chat" style="color:white; text-decoration:none;">💬</a>
            <a href="/notif" style="color:white; text-decoration:none;">🔔</a>
            <a href="/profil" style="display:flex; align-items:center; color:white; text-decoration:none;">{avatar}</a>
        </div>
      </div>
      <form action="/teman" method="GET" style="margin:10px 0 0; display:flex; max-width:480px; margin-left:auto; margin-right:auto;">
          <input name="cari" placeholder="🔍 Cari Teman..." style="flex:1; min-width:0; padding:9px 12px; margin:0; border-radius:20px 0 0 20px; border:none; outline:none; font-size:14px;">
          <button style="width:auto; flex-shrink:0; padding:9px 16px; border-radius:0 20px 20px 0; background:white; color:#1877F2; margin:0; border:none; font-weight:800; font-size:14px;">CARI</button>
      </form>
    </div>
    """

STYLE = '''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  *{box-sizing:border-box;}
  html,body{margin:0;padding:0;width:100%;background:#fdf8f1;font-family:sans-serif;}
  .kotak{width:100%;max-width:420px;margin:0 auto;}
</style></head><body>
'''