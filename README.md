# OCR_API

API Django (WSGI) + interface web pour extraire les champs des documents d'identité ivoiriens (CNI, passeport, CMU, permis, RIB). Migration de Yako_OCR (FastAPI) vers Django pour compatibilité native avec Passenger/cPanel et limitation des threads (limite LVE).

## Lancer en local

```bash
python -m venv .venv
.\.venv\Scripts\activate          # Windows
# source .venv/bin/activate       # Linux / macOS

pip install -r requirements.txt
python manage.py runserver 8000
```

Ouvrir : http://votre-domaine.com/
Santé : http://votre-domaine.com/health
Documentation interactive : http://votre-domaine.com/docs

## Endpoints

| Méthode | Route | Entrées |
|---|---|---|
| GET | `/` | interface web |
| GET | `/health` | `{"status":"ok"}` |
| GET | `/api` | info endpoints |
| GET | `/docs` | documentation + console de test |
| GET | `/static/...` | assets frontend |
| POST | `/ocr/document` | multipart `recto`, `verso` (détection auto) |
| POST | `/ocr/rib` | multipart `recto` |
| POST | `/ocr/cni` | multipart `recto`, `verso` |
| POST | `/ocr/passeport` | multipart `recto`, `verso` |

## Déploiement cPanel (Setup Python App)

### Étape 0 — Préparer le package

```powershell
git add -A
git commit -m "..."
```

**Ne pas uploader** : `.venv/`, `__pycache__/`, `.git/`, `tests/`, `.env`.

### Étape 1 — Uploader le code

Créer un dossier **hors de `public_html`** :

```
/home/TON_USER/ocr_api
```

Y déposer : `app/`, `config/`, `ocr_api/`, `frontend/`, `manage.py`,
`passenger_wsgi.py`, `requirements.txt`, `.env.example`, `.gitignore`, `README.md`.

### Étape 2 — Créer l'application Python

**cPanel → Setup Python App → Create Application** :

| Champ | Valeur |
|---|---|
| Python version | **3.10 ou 3.11 ou 3.12 (recommandé)** |
| Application root | `ocr_api` |
| Application URL | `votre-domaine.com` |
| Application startup file | `passenger_wsgi.py` |
| Application entry point | `application` |

Le `.htaccess` Passenger généré dans le dossier public du sous-domaine ne doit pas être modifié.

### Étape 3 — Variables d'environnement

Dans **Setup Python App → Environment variables** :

```
OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1
OMP_THREAD_LIMIT=1
OCR_PREPROCESS_WORKERS=1
OCR_WARMUP=0
OCR_BACKEND=hybrid
OCR_FALLBACK_MIN_MISSING=2
PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True
DJANGO_SECRET_KEY=<clé-aléatoire>
DJANGO_DEBUG=0
```

Générer la clé en local :

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

### Étape 4 — Installer les dépendances

```bash
cd ~/ocr_api
source /home/TON_USER/virtualenv/NOM_APP/bin/activate   # commande fournie par cPanel
pip install --upgrade pip
pip install -r requirements.txt
```

⚠️ `paddlepaddle` (~100 Mo) + `opencv` + `onnxruntime` sont lourds (5-15 min).
Si `pip` échoue sur un paquet natif → ticket support O2Switch.
Le premier appel OCR télécharge les modèles (~200-500 Mo) — vérifier l'espace disque.

### Étape 5 — Redémarrer et vérifier

1. Bouton **Restart** dans Setup Python App
2. `curl https://votre-domaine.com/health` → `{"status": "ok"}`
3. `https://votre-domaine.com/` → interface
4. `https://votre-domaine.com/docs` → documentation + console de test
5. Faire **un vrai upload** pour valider le pipeline (1er appel lent, ~30-60 s : chargement des modèles)

### Dépannage

| Symptôme | Piste |
|---|---|
| `pip install` échoue sur paddle/opencv | Ticket O2Switch : paquets natifs → plan VPS |
| Erreur au démarrage Passenger | Vérifier `passenger_wsgi.py` + entry point `application` |
| 404 sur `/` | `.htaccess` Passenger présent dans le dossier public |
| Lent au 1er appel OCR | Normal (modèles). Si >2 min → logs cPanel → Errors |

## Structure

```
passenger_wsgi.py   # entrée cPanel (WSGI Django natif)
manage.py           # Django CLI
config/             # projet Django (settings, urls, wsgi)
ocr_api/            # vues + urls des endpoints OCR
app/                # moteur OCR (services, extractors, schemas Pydantic)
frontend/           # UI statique + docs.html
tests/              # tests extractors / schemas (pytest, ignoré par git)
requirements.txt
```
