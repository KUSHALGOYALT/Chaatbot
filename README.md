# Hexa Climate AI Chatbot

A simple and clean AI-powered chatbot built with Django backend and React frontend.

## Features
- OpenAI GPT-3.5-turbo integration
- PDF knowledge base support
- Clean React chat interface
- Django admin for PDF management

## Quick Start

### Backend (Django)
```bash
# Activate virtual environment
source .venv/bin/activate

# Run Django server
python manage.py runserver
```

### Frontend (React)
```bash
# Navigate to frontend
cd frontend

# Start React app
npm start
```

## Usage
1. **Chat**: Open http://localhost:3000
2. **Admin**: Open http://127.0.0.1:8000/admin/ (admin/admin123)
3. **Upload PDFs**: Use Django admin to manage knowledge base

## Project Structure
```
Chatbot/
├── chatbot_backend/    # Django settings
├── chatbot_app/        # Main Django app
│   ├── models.py       # PDF model
│   ├── views.py        # API endpoints
│   ├── utils.py        # OpenAI integration
│   └── urls.py         # API routes
├── frontend/           # React app
│   └── src/
│       ├── App.js      # Main app
│       ├── Chatbot.js  # Chat interface
│       └── index.js    # Entry point
├── media/              # PDF storage
└── manage.py           # Django management
```
