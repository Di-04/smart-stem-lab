"""Google OIDC account linking. Streamlit validates OIDC tokens; never accept email from a form."""
import secrets
from pathlib import Path
import streamlit as st
import storage as db

def config_status():
    try:
        auth=st.secrets["auth"]
        keys=("client_id","client_secret","cookie_secret","redirect_uri","server_metadata_url")
        missing=[k for k in keys if not isinstance(auth.get(k),str) or not auth.get(k,"").strip()]
        if missing:return "missing fields: "+", ".join(missing)
        if len(auth["cookie_secret"])<32:return "cookie_secret must be at least 32 characters"
        if not auth["client_id"].endswith(".apps.googleusercontent.com"):return "invalid Google client_id format"
        if auth["server_metadata_url"]!="https://accounts.google.com/.well-known/openid-configuration":return "invalid Google metadata URL"
        return "ok"
    except Exception as exc:
        exists=any(Path(p).is_file() for p in ("/etc/secrets/stem-google.toml","/etc/secrets/secrets.toml"))
        return ("secret file present; " if exists else "expected Render secret file not found; ")+type(exc).__name__
def configured():
    return config_status()=="ok"

def init():
    db.execute("CREATE TABLE IF NOT EXISTS google_identity_v1 (subject TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE, linked_at TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS google_password_v1 (email TEXT PRIMARY KEY, enabled_at TEXT NOT NULL)")

def identity():
    if not configured() or not st.user.is_logged_in:return None
    claims=st.user.to_dict()
    email=str(claims.get("email","")).strip().lower()
    subject=str(claims.get("sub","")).strip()
    if claims.get("email_verified") not in (True,"true") or not subject or len(subject)>255 or len(email)>150 or "@" not in email:return None
    # Google is authoritative for Gmail and verified Workspace hosted-domain accounts.
    if not email.endswith("@gmail.com") and not claims.get("hd"):return None
    return subject,email

def linked(email):
    return bool(db.query("SELECT subject FROM google_identity_v1 WHERE email=?",(email,)))

def requires_google(email):
    return linked(email) and not bool(db.query("SELECT email FROM google_password_v1 WHERE email=?",(email,)))

def bind(subject,email,name,requested,password=None):
    if requested not in ("student","teacher"):return "invalid"
    with db.connection() as c:
        if db.DB:c.execute("SELECT pg_advisory_xact_lock(38167210)")
        else:c.execute("BEGIN IMMEDIATE")
        old=c.execute(db.sql("SELECT email FROM google_identity_v1 WHERE subject=?"),(subject,)).fetchone()
        if old:return "ok" if old["email"]==email else "conflict"
        old=c.execute(db.sql("SELECT subject FROM google_identity_v1 WHERE email=?"),(email,)).fetchone()
        if old:return "conflict"
        a=c.execute(db.sql("SELECT role FROM accounts WHERE email=?"),(email,)).fetchone()
        if a and a["role"]=="admin":return "admin"
        verified_before=bool(c.execute(db.sql("SELECT email FROM verified_email_v3 WHERE email=?"),(email,)).fetchone())
        if a and not verified_before:return "conflict"
        allow_password=False
        if a:
            if verified_before:
                allow_password=True
            else:
                salt=secrets.token_hex(16); hashed=db.hashpw(secrets.token_urlsafe(48),salt)
                c.execute(db.sql("UPDATE accounts SET salt=?,pw=? WHERE email=?"),(salt,hashed,email))
                if a["role"]=="teacher":c.execute(db.sql("UPDATE accounts SET active=0 WHERE email=?"),(email,))
        else:
            if not isinstance(password,str) or not 10<=len(password)<=128:return "invalid"
            salt=secrets.token_hex(16);hashed=db.hashpw(password,salt)
            c.execute(db.sql("INSERT INTO accounts VALUES(?,?,?,?,?,?,?,?,?)"),(email,name.strip()[:80],salt,hashed,requested,"",requested,int(requested=="student"),db.now()))
            allow_password=True
        if allow_password:c.execute(db.sql("INSERT INTO google_password_v1 VALUES(?,?) ON CONFLICT(email) DO NOTHING"),(email,db.now()))
        c.execute(db.sql("INSERT INTO google_identity_v1 VALUES(?,?,?)"),(subject,email,db.now()))
        c.execute(db.sql("INSERT INTO verified_email_v3 VALUES(?,?) ON CONFLICT(email) DO NOTHING"),(email,db.now()))
    return "ok"

def resolve(subject,email):
    rows=db.query("SELECT email FROM google_identity_v1 WHERE subject=?",(subject,))
    if not rows:return None
    if rows[0]["email"]!=email:return "conflict"
    return db.account(email)
