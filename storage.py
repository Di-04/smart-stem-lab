import os, sqlite3, json, re, secrets, hashlib, hmac
from contextlib import contextmanager
from datetime import datetime, timezone
DB=os.getenv("DATABASE_URL","")
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
@contextmanager
def connection():
    if DB:
        import psycopg
        from psycopg.rows import dict_row
        c=psycopg.connect(DB,row_factory=dict_row,connect_timeout=8)
    else:
        c=sqlite3.connect("platform_v2.db",timeout=15); c.row_factory=sqlite3.Row
    try:
        yield c
        c.commit()
    except Exception:
        c.rollback(); raise
    finally: c.close()
def sql(q): return q.replace("?", "%s") if DB else q
def query(q,p=()):
    with connection() as c: return [dict(x) for x in c.execute(sql(q),p).fetchall()]
def execute(q,p=()):
    with connection() as c: c.execute(sql(q),p)
def uid(): return secrets.token_hex(12)
def init():
    tables=[
    "CREATE TABLE IF NOT EXISTS accounts(email TEXT PRIMARY KEY, name TEXT NOT NULL, salt TEXT NOT NULL, pw TEXT NOT NULL, role TEXT NOT NULL, team TEXT NOT NULL, requested TEXT NOT NULL, active INTEGER NOT NULL, created TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS works(id TEXT PRIMARY KEY, email TEXT NOT NULL, project INTEGER NOT NULL, stage INTEGER NOT NULL, evidence TEXT NOT NULL, status TEXT NOT NULL, feedback TEXT NOT NULL, grade INTEGER NOT NULL, updated TEXT NOT NULL, UNIQUE(email,project,stage))",
    "CREATE TABLE IF NOT EXISTS materials(id TEXT PRIMARY KEY, author TEXT NOT NULL, team TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL, created TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS attempts(id TEXT PRIMARY KEY, email TEXT NOT NULL, title TEXT NOT NULL, kind TEXT NOT NULL, score INTEGER NOT NULL, total INTEGER NOT NULL, details TEXT NOT NULL, created TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS submissions(id TEXT PRIMARY KEY, email TEXT NOT NULL, material TEXT NOT NULL, answer TEXT NOT NULL, status TEXT NOT NULL, grade INTEGER NOT NULL, feedback TEXT NOT NULL, created TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS groups_v2(code TEXT PRIMARY KEY, title TEXT NOT NULL, teacher TEXT NOT NULL, created TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS audit_v2(id TEXT PRIMARY KEY, actor TEXT NOT NULL, action TEXT NOT NULL, detail TEXT NOT NULL, created TEXT NOT NULL)"]
    with connection() as c:
        for q in tables: c.execute(q)
def hashpw(p,s): return hashlib.pbkdf2_hmac("sha256",p.encode(),bytes.fromhex(s),240000).hex()
def account(email):
    a=query("SELECT * FROM accounts WHERE email=?",(email.lower().strip(),)); return a[0] if a else None
def signup(email,name,pw,requested,team="",setup=""):
    email=email.lower().strip(); name=name.strip()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email) or len(email)>150 or not 2<=len(name)<=80 or not 10<=len(pw)<=128: return "Email, аты-жөні және кемінде 10 таңбалық құпиясөз қажет."
    if requested not in ("student","teacher","admin"): return "Рөлді таңдаңыз."
    if account(email): return "Бұл email бұрын тіркелген."
    role="student"; active=1; team=""
    if requested=="admin":
        token=os.getenv("ADMIN_SETUP_TOKEN",""); owner=os.getenv("ADMIN_EMAIL","").lower()
        if not token or email!=owner or not hmac.compare_digest(setup,token) or query("SELECT email FROM accounts WHERE role='admin'"): return "Әкімшіге тек иесінің бір реттік коды арқылы тіркелуге болады."
        role="admin"
    elif requested=="teacher": role="teacher"; active=0
    salt=secrets.token_hex(16)
    try: execute("INSERT INTO accounts VALUES(?,?,?,?,?,?,?,?,?)",(email,name,salt,hashpw(pw,salt),role,team,requested,active,now()))
    except Exception: return "Тіркелу орындалмады. Email-ді тексеріңіз."
    return "ok"
def authenticate(email,pw):
    a=account(email)
    if not a or len(pw)>128 or not hmac.compare_digest(hashpw(pw,a["salt"]),a["pw"]): return None
    return a
def audit(actor,action,detail=""):
    execute("INSERT INTO audit_v2 VALUES(?,?,?,?,?)",(uid(),actor,action,detail,now()))
def members(a):
    if a["role"]=="admin": return query("SELECT email,name,role,team,active,requested,created FROM accounts ORDER BY created DESC")
    return query("SELECT a.email,a.name,a.role,a.team,a.active,a.requested,a.created FROM accounts a JOIN groups_v2 g ON a.team=g.code WHERE g.teacher=? AND a.role='student'",(a["email"],))
def allowed(a,email):
    return a["role"]=="admin" or a["email"]==email or (a["role"]=="teacher" and any(x["email"]==email for x in members(a)))
def visible_materials(a):
    rows=query("SELECT * FROM materials ORDER BY created DESC")
    own={g["code"] for g in query("SELECT code FROM groups_v2 WHERE teacher=?",(a["email"],))}
    return [r for r in rows if a["role"]=="admin" or r["author"]==a["email"] or (a["role"]=="teacher" and r["team"] in own) or (r["status"]=="published" and (r["team"]=="all" or (a["team"] and r["team"]==a["team"])))]
def attempt(a,title,kind,score,total,detail):
    execute("INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?)",(uid(),a["email"],title,kind,int(score),int(total),json.dumps(detail,ensure_ascii=False),now()))


def bootstrap_admin():
    email=os.getenv("ADMIN_EMAIL","").strip().lower(); salt=os.getenv("ADMIN_BOOTSTRAP_SALT",""); pw=os.getenv("ADMIN_BOOTSTRAP_HASH","")
    if not email or not re.fullmatch(r"[0-9a-f]{32}",salt) or not re.fullmatch(r"[0-9a-f]{64}",pw): return
    if account(email): return
    execute("INSERT INTO accounts VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(email) DO NOTHING",(email,"Diana · Administrator",salt,pw,"admin","","admin",1,now()))
def change_password(email,old,new):
    if not 12<=len(new)<=128 or not authenticate(email,old): return False
    salt=secrets.token_hex(16); execute("UPDATE accounts SET salt=?,pw=? WHERE email=?",(salt,hashpw(new,salt),email)); return True
