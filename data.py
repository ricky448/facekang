import json, os
from dotenv import load_dotenv
load_dotenv()

UPLOAD_FOLDER = 'static/uploads'
DATA_FILE = os.path.join('instance', 'data.json')
os.makedirs('instance', exist_ok=True)
ALLOWED = {'png','jpg','jpeg','gif','webp'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

database = {}
pesan = []
gagal = {}
teman_saya = {}
bio_user = {}
foto_user = {}
desa_user = {}
lapak = []
chats = {}
otp_simpan = {}

GMAIL_KAMU = os.getenv("GMAIL_KAMU", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")

def boleh(nama):
    return '.' in nama and nama.rsplit('.',1)[1].lower() in ALLOWED

def simpan():
    try:
        d = {"database": database, "pesan": pesan, "teman_saya": teman_saya, "bio_user": bio_user, "foto_user": foto_user, "desa_user": desa_user, "lapak": lapak, "chats": chats}
        with open(DATA_FILE, 'w') as f: json.dump(d, f)
    except Exception as e: print("Gagal simpan:", e)

def load():
    global database, pesan, teman_saya, bio_user, foto_user, desa_user, lapak, chats
    if not os.path.exists(DATA_FILE): return
    try:
        with open(DATA_FILE, 'r') as f: data = json.load(f)
        database = data.get("database", {})
        for k in list(database.keys()): database[k] = tuple(database[k])
        pesan = data.get("pesan", [])
        teman_saya = data.get("teman_saya", {})
        bio_user = data.get("bio_user", {})
        foto_user = data.get("foto_user", {})
        desa_user = data.get("desa_user", {})
        lapak = data.get("lapak", [])
        chats = data.get("chats", {})
        for p in pesan:
            if len(p) == 4: p.append("")
            if len(p) == 5: p.append([])
        print(f"✅ Data ke-load: {len(database)} user, {len(lapak)} lapak")
    except Exception as e: print("Gagal load:", e)
load()

def kunci_chat(a,b): return "|".join(sorted([a,b]))