from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import os
import psycopg2

app = FastAPI()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASS = os.getenv("DB_PASS", "apppass")

def get_conn():
    return psycopg2.connect(host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASS)

@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Projet DevOps - FastAPI + PostgreSQL</title>
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, Arial;
           background: #0b1220; color: #e8eefc; margin: 0; }
    .wrap { max-width: 980px; margin: 0 auto; padding: 28px 18px; }
    .card { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.10);
            border-radius: 16px; padding: 18px; box-shadow: 0 10px 30px rgba(0,0,0,0.35); }
    .top { display: flex; gap: 16px; flex-wrap: wrap; align-items: center; justify-content: space-between; }
    h1 { margin: 0; font-size: 22px; letter-spacing: 0.3px; }
    .pill { display: inline-flex; gap: 8px; align-items: center; padding: 6px 10px; border-radius: 999px;
            background: rgba(0, 150, 255, 0.15); border: 1px solid rgba(0,150,255,0.35); }
    .grid { display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 14px; margin-top: 14px; }
    @media (max-width: 860px){ .grid { grid-template-columns: 1fr; } }
    button { background: #3b82f6; color: white; border: 0; border-radius: 12px; padding: 10px 14px;
             cursor: pointer; font-weight: 650; }
    button:hover { filter: brightness(1.08); }
    .muted { color: #a7b4d6; font-size: 13px; }
    table { width: 100%; border-collapse: collapse; overflow: hidden; border-radius: 12px; }
    th, td { text-align: left; padding: 10px 10px; border-bottom: 1px solid rgba(255,255,255,0.10); }
    th { color: #cfe2ff; font-weight: 700; }
    .ok { color: #22c55e; font-weight: 800; }
    .warn { color: #fbbf24; font-weight: 800; }
    code { background: rgba(255,255,255,0.08); padding: 2px 6px; border-radius: 8px; }
    .footer { margin-top: 14px; display:flex; gap: 10px; flex-wrap: wrap; align-items:center; justify-content: space-between; }
    a { color: #93c5fd; text-decoration: none; }
    a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <div class="top">
        <div>
          <h1>🚀 Projet DevOps – FastAPI + PostgreSQL</h1>
          <div class="muted">Déployé automatiquement avec <b>Terraform</b> (infra Azure) + <b>Ansible</b> (config). Niveaux 0 → 2.</div>
        </div>
        <div class="pill" id="statusPill">● <span id="statusText">Status: inconnu</span></div>
      </div>

      <div class="grid">
        <div class="card" style="padding:14px">
          <div style="display:flex; gap:10px; align-items:center; justify-content:space-between; flex-wrap: wrap;">
            <div>
              <div style="font-weight:800">📦 Données (depuis PostgreSQL)</div>
              <div class="muted">Clique “Rafraîchir” pour appeler l’API <code>/items</code>.</div>
            </div>
            <button onclick="loadItems()">Rafraîchir</button>
          </div>

          <div style="margin-top:12px; overflow:auto;">
            <table>
              <thead><tr><th>ID</th><th>Nom</th></tr></thead>
              <tbody id="itemsBody">
                <tr><td colspan="2" class="muted">Chargement…</td></tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="card" style="padding:14px">
          <div style="font-weight:800">🧾 Endpoints</div>
          <div class="muted" style="margin-top:8px">
            • Page web : <a href="/">/</a><br/>
            • API Items : <a href="/items">/items</a><br/>
            • API Health : <a href="/health">/health</a>
          </div>

          <div style="margin-top:12px; font-weight:800">✅ Ce que tu peux dire au prof</div>
          <div class="muted" style="margin-top:8px; line-height:1.5">
            1) Infra créée par Terraform (VM + réseau + IP + NSG).<br/>
            2) Déploiement auto par Ansible (Nginx + Postgres + service systemd).<br/>
            3) La page appelle l’API, qui lit/écrit en DB.
          </div>

          <div class="footer">
            <span class="muted">© Projet DevOps</span>
            <span class="muted">FastAPI • Nginx • PostgreSQL</span>
          </div>
        </div>
      </div>
    </div>
  </div>

<script>
async function loadHealth(){
  try {
    const r = await fetch('/health');
    if(!r.ok) throw new Error('HTTP '+r.status);
    const j = await r.json();
    document.getElementById('statusText').textContent = 'Status: ' + (j.status || 'ok');
    document.getElementById('statusPill').className = 'pill';
    document.getElementById('statusPill').style.borderColor = 'rgba(34,197,94,0.45)';
    document.getElementById('statusPill').style.background = 'rgba(34,197,94,0.12)';
  } catch(e){
    document.getElementById('statusText').textContent = 'Status: KO';
    document.getElementById('statusPill').style.borderColor = 'rgba(251,191,36,0.55)';
    document.getElementById('statusPill').style.background = 'rgba(251,191,36,0.12)';
  }
}

async function loadItems(){
  const body = document.getElementById('itemsBody');
  body.innerHTML = '<tr><td colspan="2" class="muted">Chargement…</td></tr>';
  try {
    const r = await fetch('/items');
    if(!r.ok) throw new Error('HTTP '+r.status);
    const items = await r.json();
    body.innerHTML = items.map(x => `<tr><td>${x.id}</td><td>${x.name}</td></tr>`).join('')
      || '<tr><td colspan="2" class="muted">Aucune donnée</td></tr>';
  } catch(e){
    body.innerHTML = `<tr><td colspan="2" class="muted">Erreur: ${e}</td></tr>`;
  }
}

loadHealth();
loadItems();
</script>
</body>
</html>
"""

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/items")
def items():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS items (id serial PRIMARY KEY, name text NOT NULL);")
    cur.execute("SELECT COUNT(*) FROM items;")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO items(name) VALUES ('apple'), ('banana'), ('cherry');")
    conn.commit()

    cur.execute("SELECT id, name FROM items ORDER BY id;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "name": r[1]} for r in rows]
