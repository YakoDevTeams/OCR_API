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

Ouvrir : http://127.0.0.1:8000/
Santé : http://127.0.0.1:8000/health

## Endpoints

| Méthode | Route | Entrées |
|---|---|---|
| GET | `/` | interface web |
| GET | `/health` | `{"status":"ok"}` |
| GET | `/api` | info endpoints |
| GET | `/static/...` | assets frontend |
| POST | `/ocr/document` | multipart `recto`, `verso` (détection auto) |
| POST | `/ocr/rib` | multipart `recto` |
| POST | `/ocr/cni` | multipart `recto`, `verso` |
| POST | `/ocr/passeport` | multipart `recto`, `verso` |

## Déploiement cPanel (Setup Python App)

| Champ | Valeur |
|---|---|
| Python version | 3.10 ou 3.11 |
| Application root | dossier **hors** de `public_html` (ex. `ocr_api`) |
| Application URL | `ocr.ynovservices.com` |
| Startup file | `passenger_wsgi.py` |
| Entry point | `application` |

### Variables d'environnement

```
OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1
OMP_THREAD_LIMIT=1
OCR_WARMUP=0
OCR_PREPROCESS_WORKERS=1
OCR_BACKEND=hybrid
OCR_FALLBACK_MIN_MISSING=2
PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True
DJANGO_SECRET_KEY=<clé-aléatoire>
DJANGO_DEBUG=0
```

### Installation

```bash
cd ~/ocr_api
source /home/USER/virtualenv/APP/bin/activate   # commande fournie par cPanel
pip install --upgrade pip
pip install -r requirements.txt
```

Puis **Restart** dans Setup Python App.

## Structure

```
passenger_wsgi.py   # entrée cPanel (WSGI Django natif)
manage.py           # Django CLI
config/             # projet Django (settings, urls, wsgi)
ocr_api/            # vues + urls des endpoints OCR
app/                # moteur OCR (services, extractors, schemas Pydantic)
frontend/           # UI statique
requirements.txt
tests/              # tests extractors / schemas (pytest)
```
