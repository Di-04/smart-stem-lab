import os,time,secrets,hashlib,hmac,json,urllib.request,urllib.error,re
import storage as db
def configured():
    return bool(os.getenv("RESEND_API_KEY","").strip() and os.getenv("EMAIL_FROM","").strip())
def init():
    with db.connection() as c:
        c.execute("CREATE TABLE IF NOT EXISTS email_verification_v3 (email TEXT PRIMARY KEY, digest TEXT NOT NULL, salt TEXT NOT NULL, nonce TEXT NOT NULL, expires BIGINT NOT NULL, sent BIGINT NOT NULL, tries INTEGER NOT NULL, used INTEGER NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS verified_email_v3 (email TEXT PRIMARY KEY, verified_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS verification_mail_log (id TEXT PRIMARY KEY, sent BIGINT NOT NULL)")
def verified(email):
    return bool(db.query("SELECT email FROM verified_email_v3 WHERE email=?",(email.lower().strip(),)))
def mark(email):
    db.execute("INSERT INTO verified_email_v3 VALUES(?,?) ON CONFLICT(email) DO NOTHING",(email.lower().strip(),db.now()))
def valid(email):
    return len(email)<=150 and bool(re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+",email)) and not email.startswith(".") and ".." not in email
def digest(code,salt):
    return hashlib.pbkdf2_hmac("sha256",code.encode(),bytes.fromhex(salt),120000).hex()
def send(email,nonce,lang):
    if not configured():return "not_configured"
    email=email.lower().strip()
    if not valid(email):return "invalid"
    now=int(time.time())
    code=f"{secrets.randbelow(100000000):08d}";salt=secrets.token_hex(16)
    with db.connection() as c:
        if db.DB:c.execute("SELECT pg_advisory_xact_lock(38167209)")
        else:c.execute("BEGIN IMMEDIATE")
        old=c.execute(db.sql("SELECT sent FROM email_verification_v3 WHERE email=?"),(email,)).fetchone()
        if old and now-int(old["sent"])<90:return "cooldown"
        c.execute(db.sql("DELETE FROM verification_mail_log WHERE sent<?"),(now-86400,))
        count=c.execute(db.sql("SELECT COUNT(*) AS n FROM verification_mail_log WHERE sent>=?"),(now-3600,)).fetchone()["n"]
        day=c.execute("SELECT COUNT(*) AS n FROM verification_mail_log").fetchone()["n"]
        if count>=30 or day>=100:return "limit"
        c.execute(db.sql("INSERT INTO verification_mail_log VALUES(?,?)"),(db.uid(),now))
        c.execute(db.sql("INSERT INTO email_verification_v3 VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(email) DO UPDATE SET digest=excluded.digest,salt=excluded.salt,nonce=excluded.nonce,expires=excluded.expires,sent=excluded.sent,tries=0,used=0"),(email,digest(code,salt),salt,nonce,now+600,now,0,0))
    text=("Ваш код подтверждения Smart STEM Lab: " if lang=="Русский" else "Smart STEM Lab растау коды: ")+code+("\nДействует 10 минут. Не передавайте код другим." if lang=="Русский" else "\n10 минут жарамды. Кодты басқа адамға бермеңіз.")
    payload={"from":os.environ["EMAIL_FROM"],"to":[email],"subject":"Smart STEM Lab — email verification","text":text}
    try:
        req=urllib.request.Request("https://api.resend.com/emails",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+os.environ["RESEND_API_KEY"],"Content-Type":"application/json","User-Agent":"SmartSTEMLab/3"},method="POST")
        with urllib.request.urlopen(req,timeout=12) as response: result=json.load(response)
        return "sent" if result.get("id") else "failed"
    except Exception:return "failed"
def check(email,nonce,code):
    if not re.fullmatch(r"[0-9]{8}",code):return False
    with db.connection() as c:
        if db.DB:c.execute("SELECT pg_advisory_xact_lock(38167209)")
        else:c.execute("BEGIN IMMEDIATE")
        r=c.execute(db.sql("SELECT * FROM email_verification_v3 WHERE email=?"),(email,)).fetchone()
        if not r or r["nonce"]!=nonce or r["used"] or r["tries"]>=5 or r["expires"]<int(time.time()):return False
        ok=hmac.compare_digest(r["digest"],digest(code,r["salt"]))
        c.execute(db.sql("UPDATE email_verification_v3 SET tries=tries+1,used=? WHERE email=?"),(int(ok),email))
        return ok
