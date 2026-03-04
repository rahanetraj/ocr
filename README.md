# 🔍 OCR Studio

Extraction intelligente de documents — images & PDF — via moteurs OCR interchangeables.

**Stack** : Next.js 14 (App Router + TypeScript strict) · FastAPI (Python 3.11) · Docker Compose

---

## 🚀 Démarrage rapide

### Option A — Docker Compose (recommandé)

```bash
# Copier et configurer les variables
cp backend/.env.example backend/.env

# Démarrer (front :3000 + back :8000)
docker compose up --build

# Accéder
open http://localhost:3000       # UI
open http://localhost:8000/docs  # Swagger API
```

### Option B — Développement local (sans Docker)

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend** (autre terminal)

```bash
cd frontend
npm install
npm run dev   # http://localhost:3000
```

Ou simplement depuis la racine :

```bash
chmod +x run_backend.sh run_frontend.sh
./run_backend.sh   # terminal 1
./run_frontend.sh  # terminal 2
```

---

## ⚙️ Changer de moteur OCR

### Via variable d'environnement

```bash
# backend/.env
OCR_ENGINE=tesseract       # défaut, CLI system
OCR_ENGINE=pytesseract     # liaison Python vers Tesseract
OCR_ENGINE=paddle          # PaddleOCR (require: pip install paddleocr)
OCR_ENGINE=olmocr          # LLM multimodal via OpenRouter
OCR_FALLBACK_ENGINE=tesseract  # utilisé si le moteur principal est indisponible
```

### Via query param (par requête)

```bash
curl -X POST http://localhost:8000/v1/ocr?engine=pytesseract \
  -F "file=@/path/to/id_card.jpg"
```

### Via Docker Compose

```bash
OCR_ENGINE=paddle docker compose up --build
```

---

## 🤖 Activer OlmOCR (OpenRouter)

1. Créer un compte sur [openrouter.ai](https://openrouter.ai) et générer une clé API
2. Dans `backend/.env` :

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxx
OPENROUTER_MODEL=allenai/olmocr-7b-0225-preview
OCR_ENGINE=olmocr
```

3. Redémarrer le backend

> **Sécurité** : la clé n'est jamais loggée. Si absente, l'engine retourne `available: false` avec `reason: "missing_openrouter_api_key"` et le fallback s'applique.

---

## 📡 Exemples curl

### OCR synchrone

```bash
# Image simple
curl -X POST http://localhost:8000/v1/ocr \
  -F "file=@id_card.jpg" | jq .

# PDF
curl -X POST http://localhost:8000/v1/ocr \
  -F "file=@document.pdf" | jq .

# Forcer un moteur spécifique
curl -X POST "http://localhost:8000/v1/ocr?engine=paddle" \
  -F "file=@id_card.png" | jq '.fields'
```

### OCR asynchrone (jobs)

```bash
# 1. Soumettre
JOB=$(curl -s -X POST http://localhost:8000/v1/ocr/jobs \
  -F "file=@document.pdf" | jq -r .job_id)

# 2. Interroger
curl http://localhost:8000/v1/ocr/jobs/$JOB | jq '.status, .result.fields'
```

### Moteurs disponibles

```bash
curl http://localhost:8000/v1/supported-engines | jq .
```

### Health check

```bash
curl http://localhost:8000/v1/health
```

---

## 📋 Exemple de réponse JSON

```json
{
  "engine": "tesseract",
  "text": "CARTE NATIONALE D'IDENTITE\nNOM : DUPONT\nPRENOM : JEAN\n...",
  "blocks": [
    {
      "text": "DUPONT",
      "bbox": { "x": 120, "y": 85, "w": 110, "h": 22 },
      "confidence": 0.96,
      "page": 0
    }
  ],
  "fields": [
    { "key": "nom", "value": "DUPONT", "confidence": 0.88, "source": "regex" },
    { "key": "prenom", "value": "JEAN", "confidence": 0.85, "source": "regex" },
    {
      "key": "date_naissance",
      "value": "01/01/1985",
      "confidence": 0.91,
      "source": "regex"
    },
    {
      "key": "cin_number",
      "value": "123 456 789 012",
      "confidence": 0.95,
      "source": "regex"
    }
  ],
  "pages": [{ "page": 0, "width": 1024, "height": 648, "warnings": [] }],
  "warnings": []
}
```

---

## 🗂️ Structure du projet

```
OCR/
├── backend/
│   ├── app/
│   │   ├── main.py                          # FastAPI app factory
│   │   ├── api/v1/
│   │   │   ├── routes.py                    # Tous les endpoints
│   │   │   └── schemas.py                   # Pydantic I/O schemas
│   │   ├── core/
│   │   │   ├── config.py                    # Settings (pydantic-settings)
│   │   │   ├── logging.py                   # Structured JSON logging
│   │   │   └── security.py                  # Rate-limit middleware
│   │   ├── domain/
│   │   │   └── models.py                    # Pure domain dataclasses
│   │   ├── services/
│   │   │   ├── ocr_service.py               # Pipeline orchestration
│   │   │   ├── field_extractor.py           # Regex + heuristic extraction
│   │   │   ├── pdf_service.py               # PDF → images (PyMuPDF)
│   │   │   └── upload_validator.py          # MIME + size validation
│   │   ├── infrastructure/
│   │   │   ├── ocr/
│   │   │   │   ├── base.py                  # OcrEngine interface (Strategy)
│   │   │   │   ├── factory.py               # Factory + fallback
│   │   │   │   ├── tesseract_engine.py      # Tesseract CLI
│   │   │   │   ├── pytesseract_engine.py    # PyTesseract
│   │   │   │   ├── paddle_engine.py         # PaddleOCR
│   │   │   │   └── olmocr_engine.py         # OlmOCR (OpenRouter)
│   │   │   ├── preprocessing/
│   │   │   │   └── image_processor.py       # OpenCV deskew/denoise
│   │   │   └── job_store.py                 # Async job store (in-memory → Redis)
│   │   └── tests/
│   │       └── test_api.py                  # Integration tests
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── pytest.ini
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── layout.tsx                       # Root layout (fonts, SEO)
│   │   ├── page.tsx                         # Page principale (état machine)
│   │   ├── globals.css                      # Design system complet
│   │   ├── components/
│   │   │   ├── DropZone.tsx                 # Drag & drop accessible
│   │   │   ├── FilePreview.tsx              # Preview image/PDF
│   │   │   ├── EngineSelector.tsx           # Radio group moteurs
│   │   │   ├── ResultTabs.tsx               # Onglets Fields/Text/JSON
│   │   │   └── Toasts.tsx                   # Notifications
│   │   └── lib/
│   │       ├── api.ts                       # Typed fetch wrappers
│   │       ├── types.ts                     # Types TS (mirror schemas Pydantic)
│   │       └── useToasts.ts                 # Toast hook
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.ts
│   └── Dockerfile
├── docker-compose.yml
├── run_backend.sh
├── run_frontend.sh
└── README.md
```

---

## 🔧 Troubleshooting

| Symptôme                         | Cause probable               | Solution                                                      |
| -------------------------------- | ---------------------------- | ------------------------------------------------------------- |
| `503 engine unavailable`         | Tesseract absent/PATH        | `apt install tesseract-ocr` ou Docker                         |
| `415 unsupported media type`     | Mauvais MIME envoyé          | Envoyer image/jpeg, image/png, application/pdf                |
| `413 file too large`             | Dépasse `MAX_UPLOAD_SIZE_MB` | Augmenter dans `.env` ou compresser le fichier                |
| `missing_openrouter_api_key`     | OlmOCR sans clé              | Définir `OPENROUTER_API_KEY` dans `.env`                      |
| `429 rate_limit_exceeded`        | >30 req/60s par IP           | Patienter ou augmenter `RATE_LIMIT_REQUESTS`                  |
| CORS bloqué                      | Origin non autorisée         | Ajouter l'origin dans `CORS_ORIGINS`                          |
| Frontend ne contacte pas le back | Mauvaise URL                 | Vérifier `NEXT_PUBLIC_API_URL` dans `.env.local`              |
| PaddleOCR non disponible         | Non installé                 | `pip install paddleocr` + décommenter dans `requirements.txt` |
| PDF vide / no text extracted     | PDF vectoriel scann          | Augmenter DPI dans `pdf_service.py` (défaut: 200)             |

### Ajouter un nouveau moteur OCR

1. Créer `backend/app/infrastructure/ocr/mon_moteur.py` — implémenter `OcrEngine`
2. Ajouter l'enum dans `core/config.py` → `OcrEngineEnum`
3. Enregistrer dans `infrastructure/ocr/factory.py` → `_ENGINE_MAP`
4. C'est tout — aucune autre modification nécessaire

---

## 🧪 Tests

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

---

## API Reference

| Méthode | Endpoint                | Description                   |
| ------- | ----------------------- | ----------------------------- |
| POST    | `/v1/ocr`               | OCR synchrone                 |
| POST    | `/v1/ocr/jobs`          | Soumettre job async           |
| GET     | `/v1/ocr/jobs/{id}`     | Statut/résultat job           |
| GET     | `/v1/supported-engines` | Liste moteurs + disponibilité |
| GET     | `/v1/supported-formats` | Formats acceptés + taille max |
| GET     | `/v1/health`            | Health check                  |
| GET     | `/docs`                 | Swagger UI                    |
