# BLUETON Mobile Backend

REST API for the BLUETON mobile app.

---

## Files

```
mobile_backend/
├── app.py              # Flask API server
├── requirements.txt    # Python dependencies
├── Procfile            # Railway/Heroku start command
├── pyproject.toml      # Python project config
├── runtime.txt         # Python version
└── .gitignore          # Git ignore rules
```

---

## Deploy to Railway (FREE)

### Step 1: Create GitHub Repo

1. Go to github.com → New repository
2. Name: `blueton-backend`
3. Create repository (leave empty)

### Step 2: Push Code

```bash
cd mobile_backend
git init
git add .
git commit -m "BLUETON backend"
git remote add origin https://github.com/YOUR_USERNAME/blueton-backend.git
git branch -M main
git push -u origin main
```

### Step 3: Deploy on Railway

1. Go to [railway.app](https://railway.app)
2. Sign in with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select `blueton-backend`
5. Railway auto-deploys!

### Step 4: Get Your URL

After deploy, Railway gives you a URL like:
```
https://blueton-backend-production.up.railway.app
```

Use this URL in your Flutter app!

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/api/whatsapp/messages` | Get pending messages |
| POST | `/api/whatsapp/reply` | Send reply |
| GET | `/api/notifications` | Get push notifications |
| POST | `/api/commands/execute` | Run automation command |
| GET | `/api/status/devices` | Device connection status |

---

## Local Development

```bash
pip install -r requirements.txt
python app.py
```

Server runs on http://localhost:5000

