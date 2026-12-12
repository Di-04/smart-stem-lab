"""Google OIDC account linking. Streamlit validates OIDC tokens; never accept email from a form."""
import secrets
import streamlit as st
import storage as db

def configured():
    try:
        auth=st.secrets["auth"]
        return all(str(auth.get(k,"")).strip() for k in ("client_id","client_secret","cookie_secret","redirect_uri","server_metadata_url")) and len(auth["cookie_secret"])>=32
    except Exception:
        return False

def init():
    db.execute("CREATE TABLE IF NOT EXISTS google_identity_v1 (subject TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE, linked_at TEXT NOT NULL)")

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

def bind(subject,email,name,requested):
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
        # A legacy password could have been chosen by somebody who did not own the email.
        # Replace it with an unshared random password when binding verified Google identity.
        salt=secrets.token_hex(16); password=db.hashpw(secrets.token_urlsafe(48),salt)
        if a:
            c.execute(db.sql("UPDATE accounts SET salt=?,pw=? WHERE email=?"),(salt,password,email))
        else:
            c.execute(db.sql("INSERT INTO accounts VALUES(?,?,?,?,?,?,?,?,?)"),(email,name.strip()[:80],salt,password,requested,"",requested,int(requested=="student"),db.now()))
        c.execute(db.sql("INSERT INTO google_identity_v1 VALUES(?,?,?)"),(subject,email,db.now()))
        c.execute(db.sql("INSERT INTO verified_email_v3 VALUES(?,?) ON CONFLICT(email) DO NOTHING"),(email,db.now()))
    return "ok"

def resolve(subject,email):
    rows=db.query("SELECT email FROM google_identity_v1 WHERE subject=?",(subject,))
    if not rows:return None
    if rows[0]["email"]!=email:return "conflict"
    return db.account(email)
