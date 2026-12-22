from flask import Flask
import os
from dotenv import load_dotenv
load_dotenv()
import data
from auth import auth_bp
from beranda import beranda_bp
from teman import teman_bp
from chat import chat_bp
from profil import profil_bp
from lapak import lapak_bp
from notif import notif_bp

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "fallback-jangan-dipake-produksi")
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
# Biar cookie session cuma bisa lewat HTTPS di server baru
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

app.register_blueprint(auth_bp)
app.register_blueprint(beranda_bp)
app.register_blueprint(teman_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(profil_bp)
app.register_blueprint(lapak_bp)
app.register_blueprint(notif_bp)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv("PORT", 5000)))