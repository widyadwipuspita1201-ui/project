"""Lapisan database SkinCek (MySQL via XAMPP)."""
import mysql.connector, bcrypt
from datetime import date

CFG = dict(host="localhost", user="root", password="", database="skincek")
Error = mysql.connector.Error


def q(sql, args=(), one=False, commit=False):
    c = mysql.connector.connect(**CFG)
    cur = c.cursor(dictionary=True)
    try:
        cur.execute(sql, args)
        if commit:
            c.commit()
            return cur.lastrowid
        return cur.fetchone() if one else cur.fetchall()
    finally:
        cur.close()
        c.close()


def register(name, email, pw):
    h = bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
    try:
        q("INSERT INTO users(name,email,password_hash) VALUES(%s,%s,%s)",
          (name, email, h), commit=True)
        return True, "Akun dibuat! Silakan masuk."
    except mysql.connector.IntegrityError:
        return False, "Email sudah terdaftar."


def login(email, pw):
    u = q("SELECT * FROM users WHERE email=%s", (email,), one=True)
    if u and bcrypt.checkpw(pw.encode(), u["password_hash"].encode()):
        return u
    return None


def save_scan(uid, r, photo):
    return q("""INSERT INTO scan_history
        (user_id,skin_type,score,hydration,oil,acne,glow,photo_path)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""",
        (uid, r["type"], r["score"], r["hydration"], r["oil"], r["acne"], r["glow"], photo),
        commit=True)


def history(uid):
    return q("SELECT * FROM scan_history WHERE user_id=%s ORDER BY scanned_at", (uid,))


def products(tag=None):
    if not tag or tag == "Semua":
        return q("SELECT * FROM products ORDER BY category")
    return q("SELECT * FROM products WHERE FIND_IN_SET(%s, skin_tags) ORDER BY category", (tag,))


def routine_done(uid):
    rows = q("SELECT step,period FROM routine_log WHERE user_id=%s AND log_date=%s",
             (uid, date.today()))
    return {(r["period"], r["step"]) for r in rows}


def routine_set(uid, step, period, on):
    if on:
        q("INSERT IGNORE INTO routine_log(user_id,step,period,log_date) VALUES(%s,%s,%s,%s)",
          (uid, step, period, date.today()), commit=True)
    else:
        q("DELETE FROM routine_log WHERE user_id=%s AND step=%s AND period=%s AND log_date=%s",
          (uid, step, period, date.today()), commit=True)
