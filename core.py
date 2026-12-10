import sqlite3, hashlib, secrets, hmac, os
from pathlib import Path
from PIL import Image
import numpy as np
DB=Path(os.getenv('STEM_DB_PATH',str(Path(__file__).parent/'stem.db')))
def connect():
    c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row; return c
def digest(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),200000).hex()
def init(teacher_password=None):
    with connect() as c:
        c.executescript('CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,salt TEXT NOT NULL,pw TEXT NOT NULL,role TEXT NOT NULL); CREATE TABLE IF NOT EXISTS results(id INTEGER PRIMARY KEY,username TEXT,kind TEXT,module TEXT,score REAL,total REAL,detail TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);')
        if teacher_password and not c.execute('SELECT 1 FROM users WHERE username=?',('teacher',)).fetchone():
            salt=secrets.token_hex(16); c.execute('INSERT OR IGNORE INTO users VALUES(?,?,?,?)',('teacher',salt,digest(teacher_password,salt),'teacher'))
def register(user,pw):
    user=user.strip().lower()
    if not 3<=len(user)<=32 or not user.isascii() or not all(x.isalnum() or x in '_-' for x in user) or user=='teacher' or len(pw)<8 or len(pw)>128: return False
    salt=secrets.token_hex(16)
    try:
        with connect() as c: c.execute('INSERT INTO users VALUES(?,?,?,?)',(user,salt,digest(pw,salt),'student'))
        return True
    except sqlite3.IntegrityError: return False
def login(user,pw):
    if len(pw)>128: return None
    with connect() as c: r=c.execute('SELECT * FROM users WHERE username=?',(user.strip().lower(),)).fetchone()
    return (r['username'],r['role']) if r and hmac.compare_digest(r['pw'],digest(pw,r['salt'])) else None
def save(user,kind,module,score,total,detail=''):
    with connect() as c: c.execute('INSERT INTO results(username,kind,module,score,total,detail) VALUES(?,?,?,?,?,?)',(user,kind,module,score,total,detail))
def results(user=None):
    with connect() as c:
        q='SELECT username,kind,module,score,total,detail,created FROM results'; return [dict(r) for r in c.execute(q+' WHERE username=? ORDER BY created DESC',(user,))] if user else [dict(r) for r in c.execute(q+' ORDER BY created DESC')]
def detect_color(image):
    im=Image.open(image).convert('RGB'); im.thumbnail((400,400)); w,h=im.size; im=im.crop((w//4,h//4,3*w//4,3*h//4)); a=np.asarray(im.convert('HSV')).astype(float); hue=a[:,:,0]*360/255; sat=a[:,:,1]; val=a[:,:,2]; good=(sat>90)&(val>55)
    masks={'Қызыл':((hue<20)|(hue>340)),'Жасыл':((hue>75)&(hue<165)),'Көк':((hue>190)&(hue<265))}; scores={k:float(np.mean(v&good)) for k,v in masks.items()}; best=max(scores,key=scores.get); return (best if scores[best]>=.55 else 'Белгісіз'),scores
