import os, re, json, secrets, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from functools import wraps
import jwt, psycopg2, psycopg2.extras
from flask import Flask, request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

class _FixPath:
    # Vercel rewrite inabadilisha path kuwa /api/index; path halisi inakuja kwenye ?__p=... (angalia vercel.json)
    def __init__(self, inner): self.inner = inner
    def __call__(self, environ, start_response):
        from urllib.parse import parse_qs, urlencode
        params = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=True)
        if "__p" in params:
            real = params.pop("__p")[0].lstrip("/")
            environ["PATH_INFO"] = "/api/" + real if real else "/api"
            environ["QUERY_STRING"] = urlencode(params, doseq=True)
        else:
            p = environ.get("PATH_INFO", "") or "/"
            if not p.startswith("/api"):
                environ["PATH_INFO"] = "/api" + (p if p.startswith("/") else "/" + p)
        return self.inner(environ, start_response)
app.wsgi_app = _FixPath(app.wsgi_app)
SECRET = os.environ.get("JWT_SECRET", "")
DB_URL = os.environ.get("DATABASE_URL", "")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "").strip().lower()
TZ_H = int(os.environ.get("TZ_OFFSET_HOURS", "3"))  # muda wa mechi unaingizwa kwa saa za Tanzania (UTC+3)
CLOSE_MIN = 15  # mauzo yanafungwa dakika hizi kabla ya mechi ya kwanza
PROVIDERS = ["Mpesa", "Tigo", "Airtel", "Halopesa", "Azampesa"]
MARKETS = ["Over 1.5", "Over 2.5", "Over 3.5", "Under 2.5", "GG", "NG", "Home Win", "Away Win",
           "Draw", "1X", "X2", "12", "Correct Score", "HT/FT"]
LANGS = ("en", "sw")  # lugha za app: English (default) na Kiswahili
M_RES = ("pending", "won", "lost", "cancelled")
T_RES = M_RES + ("completed",)

# ---------- helpers ----------
def db():
    if "db" not in g:
        g.db = psycopg2.connect(DB_URL, cursor_factory=psycopg2.extras.RealDictCursor)
    return g.db

@app.teardown_appcontext
def _close(_):
    c = g.pop("db", None)
    if c: c.close()

def q(sql, args=(), one=False, commit=False):
    with db().cursor() as cur:
        cur.execute(sql, args)
        rows = cur.fetchall() if cur.description else None
    if commit: db().commit()
    if one: return rows[0] if rows else None
    return rows

def err(msg, code=400): return jsonify(error=msg), code
def iso(v): return v.isoformat() if v else None

@app.after_request
def _sec(r):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Cache-Control"] = "no-store"
    return r

@app.errorhandler(Exception)
def _fail(e):
    if isinstance(e, HTTPException): return err(e.description + " | path=" + request.path, e.code)
    if isinstance(e, ValueError): return err(str(e))
    if isinstance(e, psycopg2.errors.UniqueViolation):
        db().rollback(); return err("Email hii imeshatumika", 409)
    app.logger.exception(e)
    if isinstance(e, RuntimeError): return err("Hitilafu ya seva: " + str(e), 500)  # makosa ya usanidi (config)
    return err("Hitilafu ya seva (%s)" % type(e).__name__, 500)

# ---------- health (uchunguzi wa haraka: fungua /api/health kwenye browser) ----------
@app.get("/api/health")
def health():
    out = {"jwt_secret": "missing" if not SECRET else ("short" if len(SECRET) < 16 else "ok"),
           "database_url": "set" if DB_URL else "missing", "admin_email": "set" if ADMIN_EMAIL else "missing"}
    try:
        q("select 1")
        out["database"] = "ok"
        try: q("select lang from users limit 1"); out["schema_lang"] = "ok"
        except psycopg2.errors.UndefinedColumn: db().rollback(); out["schema_lang"] = "missing (run schema.sql)"
        except psycopg2.errors.UndefinedTable: db().rollback(); out["schema_lang"] = "users table missing (run schema.sql)"
    except Exception as e:
        out["database"] = "error: " + type(e).__name__
    return jsonify(out)

# ---------- auth ----------
def _check_secret():
    # Bila JWT_SECRET imara, mtu yeyote angeweza kutengeneza token bandia (hata ya Admin)
    if not SECRET:
        raise RuntimeError("JWT_SECRET haijawekwa kwenye Vercel Environment Variables")
    if len(SECRET) < 16:
        app.logger.warning("JWT_SECRET ni fupi; tumia herufi 32+ kwa usalama")

def make_token(u):
    _check_secret()
    return jwt.encode({"sub": str(u["id"]), "v": u["token_version"], "exp": dt.datetime.utcnow() + dt.timedelta(days=7)}, SECRET, "HS256")

def promote(u):
    # Akaunti yenye email ya ADMIN_EMAIL inakuwa Admin kila inapoingia, hata kama ilisajiliwa kabla ya ADMIN_EMAIL kuwekwa
    if u and ADMIN_EMAIL and (u["email"] or "").strip().lower() == ADMIN_EMAIL and u["role"] != "admin":
        u = q("update users set role='admin' where id=%s returning *", (u["id"],), one=True, commit=True)
    return u

def current_user():
    h = request.headers.get("Authorization", "")
    if not h.startswith("Bearer "): return None
    _check_secret()
    try: d = jwt.decode(h[7:], SECRET, algorithms=["HS256"])
    except jwt.PyJWTError: return None
    u = promote(q("select * from users where id=%s", (int(d["sub"]),), one=True))
    return u if u and u["is_active"] and d.get("v") == u["token_version"] else None

def is_premium(u):
    if not u: return False
    return u["role"] == "admin" or bool(u["premium_until"] and u["premium_until"] > dt.datetime.utcnow())

def need(role):
    def deco(f):
        @wraps(f)
        def w(*a, **k):
            u = current_user()
            if not u: return err("Ingia kwanza", 401)
            if role == "admin" and u["role"] != "admin": return err("Huna ruhusa", 403)
            if role == "member" and u["role"] == "admin": return err("Hii ni kwa watumiaji tu", 403)
            g.user = u
            return f(*a, **k)
        return w
    return deco

def user_out(u):
    return {"id": u["id"], "name": u["name"], "email": u["email"], "role": u["role"],
            "premium": is_premium(u), "premium_until": iso(u["premium_until"]), "is_active": u["is_active"], "coins": u["coins"], "must_change": u["must_change_pw"], "lang": u.get("lang") or "en"}

@app.post("/api/register")
def register():
    d = request.get_json(silent=True) or {}
    name, email, pw = (d.get("name") or "").strip()[:60], (d.get("email") or "").strip().lower(), d.get("password") or ""
    if not name: raise ValueError("Weka jina")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email): raise ValueError("Email si sahihi")
    if len(pw) < 8: raise ValueError("Nenosiri liwe na herufi 8 au zaidi")
    role = "admin" if ADMIN_EMAIL and email == ADMIN_EMAIL else "user"
    lang = d.get("lang") if d.get("lang") in LANGS else "en"
    try:
        u = q("insert into users(name,email,password_hash,role,lang) values(%s,%s,%s,%s,%s) returning *",
              (name, email, generate_password_hash(pw), role, lang), one=True, commit=True)
    except psycopg2.errors.UndefinedColumn:  # schema.sql mpya haijaendeshwa bado
        db().rollback()
        u = q("insert into users(name,email,password_hash,role) values(%s,%s,%s,%s) returning *",
              (name, email, generate_password_hash(pw), role), one=True, commit=True)
    return jsonify(token=make_token(u), user=user_out(u))

@app.post("/api/me/lang")
@need("user")
def set_lang():
    lang = (request.get_json(silent=True) or {}).get("lang")
    if lang not in LANGS: raise ValueError("Lugha si sahihi")
    try: q("update users set lang=%s where id=%s", (lang, g.user["id"]), commit=True)
    except psycopg2.errors.UndefinedColumn:
        db().rollback(); raise ValueError("Endesha schema.sql kwenye Supabase kwanza (safu ya lugha haipo)")
    return jsonify(ok=True, lang=lang)

@app.post("/api/login")
def login():
    d = request.get_json(silent=True) or {}
    u = promote(q("select * from users where email=%s", ((d.get("email") or "").strip().lower(),), one=True))
    if not u or not check_password_hash(u["password_hash"], d.get("password") or ""):
        return err("Email au nenosiri si sahihi", 401)
    if not u["is_active"]: return err("Akaunti imesimamishwa", 403)
    return jsonify(token=make_token(u), user=user_out(u))

@app.get("/api/me")
@need("user")
def me():
    u = user_out(g.user)
    if g.user["role"] == "admin":
        u["unread"] = 0
        u["pending_orders"] = q("select count(*) c from coin_orders where status='pending'", one=True)["c"]
        return jsonify(user=u)
    u["unread"] = q("select count(*) c from notifications where (user_id is null or user_id=%s) and created_at > %s",
                    (g.user["id"], g.user["notif_seen_at"]), one=True)["c"]
    return jsonify(user=u)

# ---------- notifications ----------
# Arifa za mfumo zinahifadhiwa kwa Kiswahili; kila mtumiaji anaziona kwa lugha yake (English ni default).
# Matangazo ya Admin (kind="announcement") yanaonyeshwa kama yalivyoandikwa.
_N_TIP, _N_CHG, _N_RES = "Mkeka mpya: ", "Mkeka umebadilishwa: ", "Matokeo: "
def notif_text(kind, title, body, lang):
    if lang != "en": return title, body
    if kind == "tip" and title.startswith(_N_TIP):
        return "New tip: " + title[len(_N_TIP):], "A new tip has been published. Open to see."
    if kind == "change" and title.startswith(_N_CHG):
        return "Tip updated: " + title[len(_N_CHG):], "There are changes to this tip."
    if kind == "result" and title.startswith(_N_RES):
        return "Result: " + title[len(_N_RES):], {"Mkeka umeshinda ✅": "Tip won ✅", "Mkeka haukushinda": "Tip lost"}.get(body, body)
    return title, body

def _push_subs(user_id):
    where, args = (" and ps.user_id=%s", (user_id,)) if user_id else ("", ())
    base = " from push_subscriptions ps join users u on u.id=ps.user_id where u.is_active" + where + " limit 500"
    try: return q("select ps.*, u.lang" + base, args)
    except psycopg2.errors.UndefinedColumn:  # schema.sql mpya haijaendeshwa bado
        db().rollback(); return q("select ps.*" + base, args)

def push(title, body, url, user_id=None, kind="info"):
    pub, priv = os.environ.get("VAPID_PUBLIC_KEY"), os.environ.get("VAPID_PRIVATE_KEY")
    sub = os.environ.get("VAPID_SUBJECT") or ("mailto:" + ADMIN_EMAIL if ADMIN_EMAIL else "")
    if not (pub and priv and sub): return
    from pywebpush import webpush, WebPushException
    subs = _push_subs(user_id)
    def send(s):
        t, b = notif_text(kind, title, body, s.get("lang") or "en")
        payload = json.dumps({"title": t, "body": b, "url": url})
        try:
            webpush({"endpoint": s["endpoint"], "keys": {"p256dh": s["p256dh"], "auth": s["auth"]}}, data=payload,
                    vapid_private_key=priv, vapid_claims={"sub": sub}, ttl=3600)
        except WebPushException as e:
            if getattr(e.response, "status_code", None) in (404, 410): return s["id"]
        except Exception as e:
            app.logger.warning("push failed: %s", e)
        return None
    with ThreadPoolExecutor(8) as ex:
        dead = [x for x in ex.map(send, subs) if x]
    if dead: q("delete from push_subscriptions where id = any(%s)", (dead,), commit=True)

def notify(title, body="", url="#/", kind="info", user_id=None):
    """Hifadhi arifa ya ndani ya app kisha tuma Push. Hitilafu hapa zisivunje kitendo cha Admin."""
    try:
        q("insert into notifications(user_id,title,body,url,kind) values(%s,%s,%s,%s,%s)",
          (user_id, title[:120], body[:300], url, kind), commit=True)
        push(title[:120], body[:300], url, user_id, kind)
    except Exception as e:
        db().rollback(); app.logger.warning("notify failed: %s", e)

# ---------- tips (user side) ----------
def ko_iso(v):
    # kickoff inahifadhiwa kama saa za Tanzania (TZ_H); tunaituma na offset ili kila mtumiaji aone saa za kwake
    return v.isoformat() + "%+03d:00" % TZ_H

def match_out(m):
    return {"id": m["id"], "league": m["league"], "team_a": m["team_a"], "team_b": m["team_b"],
            "kickoff": ko_iso(m["kickoff"]), "market": m["market"], "pick": m["pick"],
            "odds": m["odds"], "result": m["result"]}

def unlocked_ids(u):
    if not u: return set()
    return {r["tip_id"] for r in q("select tip_id from user_tips where user_id=%s", (u["id"],))}

def can_view(u, t, owned, past=False):
    # mkeka uliopita (mechi zote zimeisha) unaonekana wazi kwa kila mtu, hata asiyeingia: ni uthibitisho wa rekodi
    return bool(past or t["is_free"] or is_premium(u) or t["id"] in owned)

def now_tz():
    # kickoff zinahifadhiwa kama saa za Tanzania, kwa hiyo "sasa" lazima iwe saa za Tanzania pia
    return dt.datetime.utcnow() + dt.timedelta(hours=TZ_H)

# Kickoff ya mechi ya MWISHO (mechi zilizofutwa hazihesabiwi; zikifutwa zote, tunatumia zote).
# Mkeka bila mechi hata moja una last_ko = NULL, kwa hiyo haihesabiki kama uliopita.
LAST_KO = """coalesce((select max(m.kickoff) from tip_matches m where m.tip_id=t.id and m.result<>'cancelled'),
                      (select max(m.kickoff) from tip_matches m where m.tip_id=t.id))"""

# Mkeka umepita ukiwa: kickoff ya mwisho imepita, AU Admin tayari ameweka matokeo ya mwisho
# (won/lost/cancelled/completed). Mkeka wenye matokeo hauwezi kubaki "wa sasa" hata kama saa haijafika.
PAST_COND = "(coalesce(last_ko <= %s, false) or result <> 'pending')"

def tip_is_past(tid):
    r = q("select coalesce(" + LAST_KO + " <= %s, false) or t.result <> 'pending' as past from tips t where t.id=%s", (now_tz(), tid), one=True)
    return bool(r and r["past"])

def sales_closed(ms):
    ks = [m["kickoff"] for m in ms if m["result"] != "cancelled"]
    return bool(ks) and min(ks) - dt.timedelta(minutes=CLOSE_MIN) <= dt.datetime.utcnow() + dt.timedelta(hours=TZ_H)

def tip_out(t, full, past=False, ms=None):
    o = {k: t[k] for k in ("id", "title", "status", "result", "total_odds", "is_free", "coin_price")}
    o["tip_date"] = iso(t["tip_date"])
    o["past"] = past
    if ms is None: ms = q("select * from tip_matches where tip_id=%s order by kickoff,id", (t["id"],))
    o["match_count"] = len(ms)
    o["locked"] = not full
    o["closed"] = sales_closed(ms)
    if full:  # maudhui yaliyofichwa HAYATUMWI kabisa kwa asiye na ruhusa
        o["description"] = t["description"]
        o["matches"] = [match_out(m) for m in ms]
    return o

@app.get("/api/tips")
def tips():
    u = current_user(); owned = unlocked_ids(u)
    # mikeka iliyopita haionekani hapa; iko kwenye /api/history
    rows = q("""select * from (select t.*, """ + LAST_KO + """ as last_ko from tips t where t.status='published') x
                where not """ + PAST_COND + """ order by tip_date desc, id desc limit 100""", (now_tz(),))
    return jsonify(tips=[tip_out(t, can_view(u, t, owned)) for t in rows])

HIST_N = 15

@app.get("/api/history")
def history():
    """Mikeka iliyopita (kickoff ya mwisho imepita). Wazi kwa kila mtu, hata bila kuingia."""
    flt = request.args.get("result", "all")
    if flt not in ("all", "won", "lost", "pending"): flt = "all"
    try: page = max(0, int(request.args.get("page", 0)))
    except ValueError: page = 0
    base = """from (select t.*, """ + LAST_KO + """ as last_ko from tips t where t.status='published') x where """ + PAST_COND
    now = now_tz()
    c = q("select count(*) n, count(*) filter (where result='won') won, count(*) filter (where result='lost') lost, "
          "count(*) filter (where result='pending') pending " + base, (now,), one=True)
    where = "" if flt == "all" else " and result='%s'" % flt  # flt imethibitishwa hapo juu (orodha ya maneno yaliyoruhusiwa)
    rows = q("select * " + base + where + " order by last_ko desc nulls last, id desc limit %s offset %s", (now, HIST_N + 1, page * HIST_N))
    more = len(rows) > HIST_N; rows = rows[:HIST_N]
    by = {}
    if rows:
        for m in q("select * from tip_matches where tip_id = any(%s) order by kickoff,id", ([t["id"] for t in rows],)):
            by.setdefault(m["tip_id"], []).append(m)
    return jsonify(tips=[tip_out(t, True, True, by.get(t["id"], [])) for t in rows], more=more,
                   counts={"all": c["n"], "won": c["won"], "lost": c["lost"], "pending": c["pending"]})

@app.get("/api/tips/<int:tid>")
def tip(tid):
    u = current_user(); adm = bool(u and u["role"] == "admin")
    t = q("select * from tips where id=%s" + ("" if adm else " and status='published'"), (tid,), one=True)
    if not t: return err("Mkeka haupatikani", 404)
    past = t["status"] == "published" and tip_is_past(tid)
    full = can_view(u, t, unlocked_ids(u), past)
    if full and u and not adm:
        q("insert into activity(user_id,action,tip_id) values(%s,'view_tip',%s)", (u["id"], tid), commit=True)
    return jsonify(tip=tip_out(t, full, past))

# ---------- coins ----------
@app.post("/api/tips/<int:tid>/unlock")
@need("member")
def unlock(tid):
    u = g.user
    t = q("select * from tips where id=%s and status='published'", (tid,), one=True)
    if not t: return err("Mkeka haupatikani", 404)
    if t["is_free"] or is_premium(u): return jsonify(ok=True, coins=u["coins"])
    if tid in unlocked_ids(u): return jsonify(ok=True, coins=u["coins"])
    if sales_closed(q("select kickoff,result from tip_matches where tip_id=%s", (tid,))):
        return err("Mauzo ya mkeka huu yamefungwa (dakika %d kabla ya mechi ya kwanza)" % CLOSE_MIN, 403)
    price = t["coin_price"]
    if price <= 0: return err("Mkeka huu ni wa Premium pekee", 403)
    # hatua zote kwenye transaction moja: hakuna kukatwa mara mbili
    got = q("insert into user_tips(user_id,tip_id,coins_spent) values(%s,%s,%s) on conflict do nothing returning tip_id",
            (u["id"], tid, price), one=True)
    if not got:
        db().rollback(); return jsonify(ok=True, coins=u["coins"])
    row = q("update users set coins=coins-%s where id=%s and coins>=%s returning coins", (price, u["id"], price), one=True)
    if not row:
        db().rollback(); return err("Coins hazitoshi. Nunua coins kwanza.", 402)
    q("insert into coin_tx(user_id,amount,kind,tip_id,note) values(%s,%s,'unlock',%s,%s)", (u["id"], -price, tid, t["title"][:60]))
    db().commit()
    return jsonify(ok=True, coins=row["coins"])

def get_plans():
    try: return q("select id,name,days,price_tzs from plans where active order by days")
    except psycopg2.errors.UndefinedTable:
        db().rollback(); return []  # schema.sql haijaendeshwa bado

def fulfill(o, note):
    """Kamilisha oda iliyolipwa: Unlimited (siku) au coins."""
    if o.get("plan_days"):
        q("""update users set premium_until = greatest(coalesce(premium_until, now()), now()) + (%s || ' days')::interval
             where id=%s""", (str(o["plan_days"]), o["user_id"]))
    else:
        q("update users set coins=coins+%s where id=%s", (o["coins"], o["user_id"]))
        q("insert into coin_tx(user_id,amount,kind,note) values(%s,%s,'purchase',%s)", (o["user_id"], o["coins"], note))

@app.get("/api/offers")
def offers():
    """Vifurushi na bei: wazi kwa kila mtu (hata asiyeingia). Kununua kunahitaji akaunti."""
    return jsonify(
        packages=q("select id,coins,price_tzs from coin_packages where active order by price_tzs"),
        plans=get_plans())

@app.get("/api/wallet")
@need("member")
def wallet():
    u = g.user
    return jsonify(coins=u["coins"],
        packages=q("select id,coins,price_tzs from coin_packages where active order by price_tzs"),
        plans=get_plans(),
        orders=q("select id,coins,plan_days,price_tzs,reference,status,created_at from coin_orders where user_id=%s order by id desc limit 10", (u["id"],)),
        history=q("select amount,kind,note,created_at from coin_tx where user_id=%s order by id desc limit 15", (u["id"],)))

def gateway():
    from dalipay import Dalipay
    try:
        return Dalipay(public_key=os.environ["DALIPAY_PUBLIC_KEY"], secret_key=os.environ["DALIPAY_SECRET_KEY"],
                       base_url=os.environ["DALIPAY_BASE_URL"])
    except KeyError:
        raise ValueError("Malipo hayajawekwa bado. Wasiliana na Admin.")

def norm_phone(p):
    p = re.sub(r"[\s\-+]", "", p or "")
    if p.startswith("255") and len(p) == 12: p = "0" + p[3:]
    if not re.fullmatch(r"0[67]\d{8}", p): raise ValueError("Namba ya simu si sahihi (mfano 0712345678)")
    return p

def settle(ext_id, ok):
    """Inatumika na webhook na polling. Ni salama kuitwa mara nyingi: coins zinaongezwa mara moja tu."""
    o = q("update coin_orders set status=%s where external_id=%s and status='pending' returning *",
          ("approved" if ok else "rejected", ext_id), one=True)
    if not o:
        db().rollback(); return False
    if ok: fulfill(o, "Malipo #%d" % o["id"])
    db().commit()
    return True

@app.post("/api/coins/buy")
@need("member")
def buy():
    d = request.get_json(silent=True) or {}
    plan = d.get("plan_id") not in (None, "")
    try: pid = int(d.get("plan_id") if plan else d.get("package_id"))
    except (TypeError, ValueError): raise ValueError("Chagua kifurushi")
    p = q("select * from %s where id=%%s and active" % ("plans" if plan else "coin_packages"), (pid,), one=True)
    if not p: raise ValueError("Kifurushi hakipatikani")
    p_coins, p_days = (0, p["days"]) if plan else (p["coins"], None)
    phone = norm_phone(d.get("phone"))
    prov = d.get("provider") if d.get("provider") in PROVIDERS else None
    u = g.user
    if q("select count(*) c from coin_orders where user_id=%s and status='pending' and created_at > now() - interval '10 minutes'",
         (u["id"],), one=True)["c"] >= 3:
        raise ValueError("Una malipo yanayosubiri. Subiri dakika chache kisha ujaribu tena.")
    ext = "EP" + secrets.token_hex(8)
    o = q("insert into coin_orders(user_id,coins,plan_days,price_tzs,reference,external_id) values(%s,%s,%s,%s,%s,%s) returning id",
          (u["id"], p_coins, p_days, p["price_tzs"], ext, ext), one=True, commit=True)
    try:
        col = gateway().create_collection(account_number=phone, amount=p["price_tzs"], external_id=ext,
                                          customer_name=u["name"][:40], **({"provider": prov} if prov else {}))
    except Exception as e:
        q("update coin_orders set status='rejected' where id=%s", (o["id"],), commit=True)
        app.logger.warning("dalipay create_collection failed: %s | type=%s code=%s", e, type(e).__name__, getattr(e, "code", None))
        if isinstance(e, ValueError) or getattr(e, "code", None) == 400:
            raise ValueError(getattr(e, "message", None) or str(e))
        raise ValueError("Imeshindwa kuanzisha malipo. Jaribu tena baadaye.")
    q("update coin_orders set gateway_uuid=%s where id=%s", (str(col.uuid), o["id"]), commit=True)
    return jsonify(order_id=o["id"])

@app.get("/api/coins/orders/<int:oid>")
@need("member")
def order_status(oid):
    o = q("select * from coin_orders where id=%s and user_id=%s", (oid, g.user["id"]), one=True)
    if not o: return err("Ombi halipatikani", 404)
    if o["status"] == "pending" and o["gateway_uuid"]:
        st = "processing"
        try: st = gateway().get_collection_status(o["gateway_uuid"]).status
        except Exception as e: app.logger.warning("dalipay status failed: %s", e)
        if st in ("success", "failed"):
            settle(o["external_id"], st == "success")
            o = q("select * from coin_orders where id=%s", (oid,), one=True)
    coins = q("select coins from users where id=%s", (g.user["id"],), one=True)["coins"]
    return jsonify(status=o["status"], coins=coins)

@app.post("/api/webhooks/dalipay")
def dalipay_webhook():
    from dalipay import verify_webhook, WebhookVerificationError
    secret = os.environ.get("DALIPAY_CALLBACK_SECRET", "")
    if not secret: return err("Webhook haijawekwa", 503)
    try:
        payload = verify_webhook(body=request.get_data(as_text=True),
                                 signature=request.headers.get("X-Signature", ""), callback_secret=secret)
    except WebhookVerificationError:
        return err("Saini si sahihi", 400)
    if payload.event in ("collection.success", "collection.failed"):
        settle(payload.data.external_id, payload.event == "collection.success")
    return jsonify(ok=True)

# ---------- admin ----------
def clean_matches(ms):
    if not ms: raise ValueError("Ongeza angalau mechi moja")
    out = []
    for m in ms:
        try: odds = float(m.get("odds"))
        except (TypeError, ValueError): raise ValueError("Odds si sahihi")
        if not 1.0 < odds <= 1000: raise ValueError("Odds ziwe kubwa kuliko 1.00")
        # soko linaweza kuwa lile la orodha au jina la Admin mwenyewe (mf. "Corners Over 8.5")
        mk = re.sub(r"\s+", " ", str(m.get("market") or "")).strip()[:40]
        if not mk: raise ValueError("Soko si sahihi")
        a, b = (m.get("team_a") or "").strip()[:80], (m.get("team_b") or "").strip()[:80]
        if not a or not b: raise ValueError("Weka timu zote mbili")
        try: ko = dt.datetime.fromisoformat(m.get("kickoff") or "")
        except ValueError: raise ValueError("Weka tarehe na muda wa mechi")
        res = m.get("result") if m.get("result") in M_RES else "pending"
        out.append(((m.get("league") or "").strip()[:80], a, b, ko, mk, (m.get("pick") or "").strip()[:40], odds, res))
    return out

def recalc(tid):
    old = q("select title,status,result from tips where id=%s", (tid,), one=True)
    ms = q("select odds,result from tip_matches where tip_id=%s", (tid,))
    live = [m for m in ms if m["result"] != "cancelled"]
    total = 1.0
    for m in live: total *= m["odds"]
    if ms and not live: res = "cancelled"
    elif any(m["result"] == "lost" for m in live): res = "lost"
    elif live and all(m["result"] == "won" for m in live): res = "won"
    else: res = "pending"
    q("update tips set total_odds=%s, result=%s where id=%s", (round(total, 2), res, tid), commit=True)
    if old and old["status"] == "published" and res != old["result"] and res in ("won", "lost"):
        notify("Matokeo: " + old["title"], "Mkeka umeshinda ✅" if res == "won" else "Mkeka haukushinda", "#/tip/%d" % tid, "result")

def save_tip(tid, d):
    title = (d.get("title") or "").strip()[:120]
    if not title: raise ValueError("Weka jina la mkeka")
    status = d.get("status") if d.get("status") in ("draft", "published", "hidden") else "draft"
    try: day = dt.date.fromisoformat(d.get("tip_date") or "")
    except ValueError: day = (dt.datetime.utcnow() + dt.timedelta(hours=TZ_H)).date()
    ms = clean_matches(d.get("matches"))
    try: price = max(0, min(int(d.get("coin_price") or 0), 100000))
    except (TypeError, ValueError): raise ValueError("Bei ya coins si sahihi")
    old = None
    vals = (title, (d.get("description") or "").strip()[:2000], status, bool(d.get("is_free")), day, price)
    if tid is None:
        tid = q("insert into tips(title,description,status,is_free,tip_date,coin_price) values(%s,%s,%s,%s,%s,%s) returning id", vals, one=True)["id"]
    else:
        old = q("select status from tips where id=%s", (tid,), one=True)
        if not old: raise ValueError("Mkeka haupatikani")
        old = old["status"]
        q("update tips set title=%s,description=%s,status=%s,is_free=%s,tip_date=%s,coin_price=%s where id=%s", vals + (tid,))
        q("delete from tip_matches where tip_id=%s", (tid,))
    for m in ms:
        q("insert into tip_matches(tip_id,league,team_a,team_b,kickoff,market,pick,odds,result) values(%s,%s,%s,%s,%s,%s,%s,%s,%s)", (tid,) + m)
    db().commit()
    recalc(tid)
    if status == "published" and old != "published":
        notify("Mkeka mpya: " + title, "Mkeka mpya umechapishwa. Fungua uone.", "#/tip/%d" % tid, "tip")
    elif status == "published" and d.get("notify_change"):
        notify("Mkeka umebadilishwa: " + title, "Kuna mabadiliko kwenye mkeka huu.", "#/tip/%d" % tid, "change")
    return tid

@app.get("/api/admin/stats")
@need("admin")
def stats():
    s = q("""select (select count(*) from users where role='user') users,
      (select count(*) from users where premium_until > now()) premium,
      (select count(*) from tips where status='published') published,
      (select count(*) from tips where status='published' and result='pending') pending,
      (select count(*) from tips where status='draft') drafts,
      (select count(*) from tips where status='published' and result='won') won,
      (select count(*) from tips where status='published' and result='lost') lost,
      (select count(*) from activity a join users x on x.id=a.user_id where x.role='user') views,
      (select coalesce(sum(price_tzs),0) from coin_orders where status='approved') revenue,
      (select count(*) from coin_orders where status='pending') pending_orders""", one=True)
    days = [dt.date.today() - dt.timedelta(days=i) for i in range(6, -1, -1)]
    def per_day(sql):
        m = {r["d"]: r["c"] for r in q(sql)}
        return [m.get(d, 0) for d in days]
    series = {"labels": [d.isoformat() for d in days],
      "signups": per_day("select created_at::date d, count(*) c from users where role='user' and created_at >= current_date - 6 group by 1"),
      "views": per_day("select a.created_at::date d, count(*) c from activity a join users x on x.id=a.user_id where x.role='user' and a.created_at >= current_date - 6 group by 1"),
      "revenue": per_day("select created_at::date d, sum(price_tzs) c from coin_orders where status='approved' and created_at >= current_date - 6 group by 1")}
    return jsonify(stats=s, series=series)

@app.get("/api/admin/tips")
@need("admin")
def admin_tips():
    rows = q("select * from tips order by created_at desc limit 200")
    return jsonify(tips=[tip_out(t, True) for t in rows])

@app.post("/api/admin/tips")
@need("admin")
def admin_create(): return jsonify(id=save_tip(None, request.get_json(silent=True) or {}))

@app.put("/api/admin/tips/<int:tid>")
@need("admin")
def admin_update(tid): return jsonify(id=save_tip(tid, request.get_json(silent=True) or {}))

@app.post("/api/admin/tips/<int:tid>/status")
@need("admin")
def admin_status(tid):
    d = request.get_json(silent=True) or {}
    old = q("select title,status from tips where id=%s", (tid,), one=True)
    if d.get("status") in ("draft", "published", "hidden"):
        q("update tips set status=%s where id=%s", (d["status"], tid), commit=True)
        if d["status"] == "published" and old and old["status"] != "published":
            notify("Mkeka mpya: " + old["title"], "Mkeka mpya umechapishwa. Fungua uone.", "#/tip/%d" % tid, "tip")
    if d.get("result") in T_RES:  # kubadilisha matokeo ya mkeka kwa mkono (mfano: completed)
        q("update tips set result=%s where id=%s", (d["result"], tid), commit=True)
    return jsonify(ok=True)

@app.delete("/api/admin/tips/<int:tid>")
@need("admin")
def admin_delete(tid):
    q("delete from tips where id=%s", (tid,), commit=True)
    return jsonify(ok=True)

@app.post("/api/admin/matches/<int:mid>/result")
@need("admin")
def match_result(mid):
    res = (request.get_json(silent=True) or {}).get("result")
    if res not in M_RES: raise ValueError("Matokeo si sahihi")
    m = q("update tip_matches set result=%s where id=%s returning tip_id", (res, mid), one=True, commit=True)
    if not m: return err("Mechi haipatikani", 404)
    recalc(m["tip_id"])
    return jsonify(ok=True)

@app.get("/api/admin/users")
@need("admin")
def admin_users():
    return jsonify(users=[dict(user_out(u), created_at=iso(u["created_at"])) for u in
                          q("select * from users where id<>%s order by created_at desc limit 500", (g.user["id"],))])

@app.post("/api/admin/users/<int:uid>/premium")
@need("admin")
def set_premium(uid):
    target_user(uid)
    days = int((request.get_json(silent=True) or {}).get("days", 0))
    if days <= 0:
        q("update users set premium_until=NULL where id=%s", (uid,), commit=True)
    else:
        q("""update users set premium_until = greatest(coalesce(premium_until, now()), now()) + (%s || ' days')::interval
             where id=%s""", (str(min(days, 3650)), uid), commit=True)
    return jsonify(ok=True)

@app.post("/api/admin/users/<int:uid>/active")
@need("admin")
def set_active(uid):
    if uid == g.user["id"]: raise ValueError("Huwezi kujisimamisha mwenyewe")
    target_user(uid)
    on = bool((request.get_json(silent=True) or {}).get("active"))
    q("update users set is_active=%s where id=%s", (on, uid), commit=True)
    return jsonify(ok=True)

@app.get("/api/admin/orders")
@need("admin")
def admin_orders():
    return jsonify(orders=q("""select o.id,o.coins,o.plan_days,o.price_tzs,o.reference,o.status,o.created_at,u.name,u.email
        from coin_orders o join users u on u.id=o.user_id
        order by (o.status='pending') desc, o.id desc limit 100"""))

@app.post("/api/admin/orders/<int:oid>/<act>")
@need("admin")
def order_act(oid, act):
    if act not in ("approve", "reject"): return err("Kitendo si sahihi")
    o = q("update coin_orders set status=%s where id=%s and status='pending' returning *",
          ("approved" if act == "approve" else "rejected", oid), one=True)
    if not o:
        db().rollback(); return err("Ombi limeshashughulikiwa au halipo", 404)
    if act == "approve": fulfill(o, "Oda #%d" % oid)
    db().commit()
    return jsonify(ok=True)

def _int(d, k, label, lo, hi):
    try: v = int(d.get(k))
    except (TypeError, ValueError): raise ValueError(label + " si sahihi")
    if not lo <= v <= hi: raise ValueError(label + " si sahihi")
    return v

@app.get("/api/admin/prices")
@need("admin")
def admin_prices():
    return jsonify(packages=q("select * from coin_packages order by price_tzs"), plans=get_all_plans())

def get_all_plans():
    try: return q("select * from plans order by days")
    except psycopg2.errors.UndefinedTable:
        db().rollback(); raise ValueError("Endesha schema.sql kwenye Supabase kwanza (meza ya plans haipo)")

@app.post("/api/admin/packages")
@need("admin")
def save_package():
    d = request.get_json(silent=True) or {}
    coins, price, act = _int(d, "coins", "Coins", 1, 1000000), _int(d, "price_tzs", "Bei", 1, 100000000), bool(d.get("active", True))
    if d.get("id"): q("update coin_packages set coins=%s,price_tzs=%s,active=%s where id=%s", (coins, price, act, int(d["id"])), commit=True)
    else: q("insert into coin_packages(coins,price_tzs,active) values(%s,%s,%s)", (coins, price, act), commit=True)
    return jsonify(ok=True)

@app.post("/api/admin/plans")
@need("admin")
def save_plan():
    d = request.get_json(silent=True) or {}
    name = (d.get("name") or "").strip()[:30]
    if not name: raise ValueError("Weka jina la kifurushi")
    days, price, act = _int(d, "days", "Siku", 1, 3650), _int(d, "price_tzs", "Bei", 1, 100000000), bool(d.get("active", True))
    if d.get("id"): q("update plans set name=%s,days=%s,price_tzs=%s,active=%s where id=%s", (name, days, price, act, int(d["id"])), commit=True)
    else: q("insert into plans(name,days,price_tzs,active) values(%s,%s,%s,%s)", (name, days, price, act), commit=True)
    return jsonify(ok=True)

@app.post("/api/admin/packages/<int:pid>/delete")
@need("admin")
def del_package(pid):
    q("delete from coin_packages where id=%s", (pid,), commit=True); return jsonify(ok=True)

@app.post("/api/admin/plans/<int:pid>/delete")
@need("admin")
def del_plan(pid):
    q("delete from plans where id=%s", (pid,), commit=True); return jsonify(ok=True)

@app.post("/api/admin/users/<int:uid>/coins")
@need("admin")
def adjust_coins(uid):
    target_user(uid)
    try: n = int((request.get_json(silent=True) or {}).get("amount", 0))
    except (TypeError, ValueError): raise ValueError("Kiasi si sahihi")
    if n == 0 or abs(n) > 100000: raise ValueError("Kiasi si sahihi")
    row = q("update users set coins=coins+%s where id=%s and coins+%s>=0 returning coins", (n, uid, n), one=True)
    if not row:
        db().rollback(); raise ValueError("Coins haziwezi kuwa chini ya 0")
    q("insert into coin_tx(user_id,amount,kind,note) values(%s,%s,'admin','Admin')", (uid, n))
    db().commit()
    return jsonify(ok=True, coins=row["coins"])

# ---------- notification endpoints ----------
@app.get("/api/push/key")
def push_key(): return jsonify(key=os.environ.get("VAPID_PUBLIC_KEY") or None)

@app.post("/api/push/subscribe")
@need("member")
def push_subscribe():
    d = request.get_json(silent=True) or {}
    k = d.get("keys") or {}
    ep, p256, au = (d.get("endpoint") or ""), (k.get("p256dh") or ""), (k.get("auth") or "")
    if not ep.startswith("https://") or len(ep) > 600 or not p256 or not au or len(p256) > 200 or len(au) > 200:
        raise ValueError("Usajili si sahihi")
    q("""insert into push_subscriptions(user_id,endpoint,p256dh,auth) values(%s,%s,%s,%s)
         on conflict (endpoint) do update set user_id=excluded.user_id, p256dh=excluded.p256dh, auth=excluded.auth""",
      (g.user["id"], ep, p256, au), commit=True)
    return jsonify(ok=True)

@app.post("/api/push/unsubscribe")
@need("member")
def push_unsubscribe():
    ep = (request.get_json(silent=True) or {}).get("endpoint") or ""
    q("delete from push_subscriptions where endpoint=%s and user_id=%s", (ep, g.user["id"]), commit=True)
    return jsonify(ok=True)

@app.get("/api/notifications")
@need("member")
def notifications():
    seen = g.user["notif_seen_at"]
    rows = q("select id,title,body,url,kind,created_at from notifications where user_id is null or user_id=%s order by id desc limit 30",
             (g.user["id"],))
    lang = g.user.get("lang") or "en"
    for r in rows:
        r["unread"] = r["created_at"] > seen
        r["title"], r["body"] = notif_text(r["kind"], r["title"], r["body"], lang)
    return jsonify(items=rows)

@app.post("/api/notifications/seen")
@need("member")
def notifications_seen():
    q("update users set notif_seen_at=now() where id=%s", (g.user["id"],), commit=True)
    return jsonify(ok=True)

@app.post("/api/admin/announce")
@need("admin")
def announce():
    d = request.get_json(silent=True) or {}
    title, body = (d.get("title") or "").strip()[:80], (d.get("body") or "").strip()[:200]
    if not title: raise ValueError("Weka kichwa cha tangazo")
    notify(title, body, "#/", "announcement")
    return jsonify(ok=True)

@app.get("/api/admin/notifications")
@need("admin")
def admin_notifications():
    lang = g.user.get("lang") or "en"
    items = q("select id,title,body,kind,created_at from notifications where user_id is null order by id desc limit 30")
    for r in items: r["title"], r["body"] = notif_text(r["kind"], r["title"], r["body"], lang)
    return jsonify(items=items, subs=q("select count(*) c from push_subscriptions", one=True)["c"])

# ---------- password & user management ----------
@app.post("/api/me/password")
@need("user")
def change_password():
    d = request.get_json(silent=True) or {}
    cur, new = d.get("current") or "", d.get("new") or ""
    if not check_password_hash(g.user["password_hash"], cur): return err("Nenosiri la sasa si sahihi")
    if len(new) < 8: raise ValueError("Nenosiri jipya liwe na herufi 8 au zaidi")
    if new == cur: raise ValueError("Nenosiri jipya liwe tofauti na la sasa")
    u = q("update users set password_hash=%s, must_change_pw=false, token_version=token_version+1 where id=%s returning *",
          (generate_password_hash(new), g.user["id"]), one=True, commit=True)
    return jsonify(token=make_token(u), user=user_out(u))

@app.post("/api/me/delete")
@need("user")
def delete_me():
    d = request.get_json(silent=True) or {}
    if g.user["role"] == "admin": return err("Akaunti ya Admin haiwezi kufutwa hapa")
    if not check_password_hash(g.user["password_hash"], d.get("password") or ""): return err("Nenosiri si sahihi")
    # Tables zote zenye user_id zina ON DELETE CASCADE: oda, miamala ya coins, mikeka iliyofunguliwa, arifa, push, activity
    q("delete from users where id=%s", (g.user["id"],), commit=True)
    return jsonify(ok=True)

def target_user(uid):
    t = q("select * from users where id=%s", (uid,), one=True)
    if not t: raise ValueError("Mtumiaji hapatikani")
    if t["role"] == "admin": raise ValueError("Hili haliruhusiwi kwa akaunti ya Admin")
    return t

@app.post("/api/admin/users/<int:uid>/reset-password")
@need("admin")
def reset_password(uid):
    target_user(uid)
    temp = secrets.token_urlsafe(8)
    q("update users set password_hash=%s, must_change_pw=true, token_version=token_version+1 where id=%s",
      (generate_password_hash(temp), uid), commit=True)
    return jsonify(temp_password=temp)

@app.delete("/api/admin/users/<int:uid>")
@need("admin")
def delete_user(uid):
    target_user(uid)
    q("delete from users where id=%s", (uid,), commit=True)
    return jsonify(ok=True)

@app.get("/api/stats")
def public_stats():
    r = q("""select count(*) filter (where result='won') won, count(*) filter (where result='lost') lost
             from tips where status='published' and tip_date >= current_date - 30""", one=True)
    form = q("select result from tips where status='published' and result in ('won','lost') order by tip_date desc, id desc limit 10")
    t = r["won"] + r["lost"]
    return jsonify(won=r["won"], lost=r["lost"], rate=round(100 * r["won"] / t) if t else None,
                   form=[f["result"] for f in reversed(form)])
