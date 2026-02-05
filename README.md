# Simple Shop (MVP)

Un magazin online minimal pentru produse 3D printate (bijuterii), construit cu **Python + FastAPI + PostgreSQL**. Este gândit modular pentru extinderea cu plugin-uri și un provider de plăți extern.

## Funcționalități (MVP)
- Interfață vizitatori pentru catalog (homepage).
- Interfață simplă de administrare cu autentificare și roluri.
- Categorii și produse.
- Plasare comenzi și calcul total.
- Inițiere/confirmare plată prin provider (stub) cu extensie ușoară către un 3rd-party real.
- Sistem de plugin-uri pentru integrarea cu servicii externe.
- Sistem de template-uri personalizabile pentru UI.

## Rulare locală

### 1) Dependențe
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) PostgreSQL local
Creează o bază și un user (exemplu):
```sql
CREATE DATABASE simple_shop;
CREATE USER shop_user WITH PASSWORD 'shop_pass';
GRANT ALL PRIVILEGES ON DATABASE simple_shop TO shop_user;
```

### 3) Variabile de mediu
```bash
export DATABASE_URL="postgresql+psycopg://shop_user:shop_pass@localhost:5432/simple_shop"
# Admin implicit (se crează automat la primul start)
export ADMIN_EMAIL="admin@example.com"
export ADMIN_PASSWORD="admin123"
# Plugin-uri opționale, separate prin virgulă
export SHOP_PLUGINS="plugins.sample_plugin:SamplePlugin"
# Director alternativ pentru template-uri UI
export TEMPLATE_DIR="app/templates"
```

### 4) Start API
```bash
uvicorn app.main:app --reload
```

UI & API sunt disponibile la:
- UI vizitatori: `http://localhost:8000/`
- UI admin (login): `http://localhost:8000/admin/login`
- Health check API: `http://localhost:8000/api/health`

## API rapid (exemple)

### Auth (token)
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}'
```

### Admin - categorii
```bash
curl -X POST "http://localhost:8000/admin/categories" \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Bijuterii","description":"Produse printate 3D"}'
```

### Admin - produse
```bash
curl -X POST "http://localhost:8000/admin/products" \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Inel 3D","description":"Inel din rășină","price":120.50,"active":true,"category_id":1}'
```

### Plasare comandă
```bash
curl -X POST "http://localhost:8000/orders" \
  -H "Content-Type: application/json" \
  -d '{"customer_name":"Ana","customer_email":"ana@example.com","items":[{"product_id":1,"quantity":2}]}'
```

### Inițiere plată
```bash
curl -X POST "http://localhost:8000/payments/init" \
  -H "Content-Type: application/json" \
  -d '{"order_id":1,"provider":"dummy"}'
```

### Confirmare plată
```bash
curl -X POST "http://localhost:8000/payments/1/confirm"
```

## Extensibilitate
- **Provider plăți real**: adaugă o clasă care implementează `PaymentProvider` și înregistreaz-o în `build_registry`.
- **Plugin-uri**: definește o clasă cu metodele `on_startup`, `on_order_created`, `on_payment_confirmed` și încarc-o prin `SHOP_PLUGINS`.
- **Template-uri UI**: setează `TEMPLATE_DIR` către un folder personalizat și păstrează numele fișierelor (`base.html`, `index.html`, `admin.html`, `admin_login.html`).

## Structura proiectului
```
app/
  main.py
  database.py
  models.py
  schemas.py
  routers/
    admin.py
    auth.py
    storefront.py
    payments.py
    web.py
  services/
    auth.py
    payment.py
    plugins.py
  templates/
    base.html
    index.html
    admin.html
    admin_login.html
plugins/
  sample_plugin.py
```
