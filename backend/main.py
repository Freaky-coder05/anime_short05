from fastapi import FastAPI, Request, HTTPException, Depends, Form
from fastapi.responses import RedirectResponse, HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, ShortURL
import string, random, os, time

# Config (env override recommended)
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./anime_short.db')
ADMIN_TOKEN = os.getenv('ADMIN_TOKEN', 'change-me')
BASE_URL = os.getenv('BASE_URL', 'http://localhost:8000')
USE_INTERSTITIAL = os.getenv('USE_INTERSTITIAL', 'true').lower() == 'true'

# DB setup
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AnimeShort")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def generate_code(length=6):
    alphabet = string.ascii_letters + string.digits
    return ''.join(random.choice(alphabet) for _ in range(length))

@app.post("/api/shorten")
async def shorten(url: str = Form(...), custom: str = Form(None), source: str = Form('anime'), db=Depends(db_session)):
    # normalize url
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    code = custom.strip() if custom else generate_code(6)
    exists = db.query(ShortURL).filter(ShortURL.code == code).first()
    if exists:
        raise HTTPException(status_code=400, detail="Code already exists")
    item = ShortURL(code=code, target=url, source=source)
    db.add(item)
    db.commit()
    return {"short_url": f"{BASE_URL}/{code}", "code": code}

@app.get("/{code}")
async def redirect(code: str, request: Request, db=Depends(db_session)):
    entry = db.query(ShortURL).filter(ShortURL.code == code).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not found")
    # record click
    entry.clicks += 1
    entry.last_click = int(time.time())
    db.commit()

    # Interstitial ad page (monetize here by inserting ad provider code)
    if USE_INTERSTITIAL:
        ad_html = f"""
        <!doctype html>
        <html>
          <head>
            <meta name="referrer" content="no-referrer">
            <meta charset="utf-8">
            <title>AnimeShort — Redirecting</title>
            <style>
              body{{font-family:Inter,system-ui,Arial,Helvetica,sans-serif;background:#0f172a;color:#e6eef8;display:flex;align-items:center;justify-content:center;height:100vh;margin:0}}
              .card{{background:#071032;padding:28px;border-radius:12px;text-align:center;max-width:760px;width:90%}}
              a.button{{display:inline-block;margin-top:14px;padding:8px 12px;border-radius:8px;background:#1f6feb;color:white;text-decoration:none}}
              #ad{{margin:18px auto;min-height:90px;background:#0b1220;border-radius:8px;display:flex;align-items:center;justify-content:center;color:#94a3b8}}
            </style>
            <script>
              let t = 5;
              function tick(){{
                if(t===0){{ window.location = "{entry.target}"; }}
                else{{ document.getElementById('count').innerText = t; t--; setTimeout(tick,1000); }}
              }}
              window.onload = tick;
            </script>
          </head>
          <body>
            <div class="card">
              <h2 style="margin:0 0 6px 0">AnimeShort</h2>
              <p style="margin:0 0 10px 0">Redirecting in <strong id="count">5</strong> seconds…</p>

              <!-- AD PROVIDER SNIPPET PLACEHOLDER -->
              <div id="ad">
                <div>
                  <div style="font-size:14px;color:#cbd5e1">Ad space — replace this block with your ad network script (PropellerAds/Adsterra/etc.)</div>
                </div>
              </div>

              <div>
                <a class="button" href="{entry.target}" rel="noreferrer">Go now</a>
              </div>
              <p style="margin-top:12px;font-size:12px;color:#94a3b8">If not redirected automatically, click "Go now".</p>
            </div>
          </body>
        </html>
        """
        return HTMLResponse(content=ad_html)
    return RedirectResponse(entry.target)

@app.get("/api/admin/links")
async def admin_links(token: str, db=Depends(db_session)):
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Forbidden")
    items = db.query(ShortURL).order_by(ShortURL.created_at.desc()).limit(500).all()
    return JSONResponse([{
        "code": i.code,
        "target": i.target,
        "clicks": i.clicks,
        "created": i.created_at,
        "last_click": i.last_click,
        "source": i.source
    } for i in items])
