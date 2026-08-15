# 🌍 WanderGuide AI - Trip Planning Expert Chatbot

A modern, full-stack AI travel planning assistant built with **FastAPI**, **Azure OpenAI** (`gpt-5-mini`), and a single-page responsive web chat interface.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Azure OpenAI](https://img.shields.io/badge/Azure_OpenAI-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white)

---

## ✨ Features

- **Personalized Day-by-Day Itineraries**: Curates detailed morning, afternoon, and evening plans tailored to your destination, pace, and interests.
- **Local Food, Lodging & Logistics**: Suggests neighborhood stays, top culinary spots, transport options, and budgeting estimates.
- **Modern Glassmorphism Chat UI**: Single self-contained HTML page with responsive layout, quick-start prompt badges, and smooth animations.
- **Markdown Rendering**: Formats responses with headers, bullet points, checklists, and tables.
- **Thinking State & Status Indicator**: Live visual feedback while generating travel recommendations.
- **Travel Advisory Disclaimer**: Reminds travelers to verify visa rules, flight schedules, and official advisories.
- **Secure Backend**: Never exposes API keys to client requests or logs.

---

## 📁 Project Structure

```text
├── app.py              # FastAPI application & Azure OpenAI backend
├── index.html          # Single-page web chat UI (inline CSS + JS)
├── requirements.txt    # Project dependencies
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore rules (.venv, .env, caches)
└── README.md           # Documentation
```

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/adeelciit786-hue/TravelbotAug15th2026.git
cd TravelbotAug15th2026
```

### 2. Set Up Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your Azure OpenAI credentials:
```bash
cp .env.example .env
```
Inside `.env`:
```env
AZURE_ENDPOINT=https://your-resource-name.services.ai.azure.com/api/projects/proj-default
AZURE_DEPLOYMENT=gpt-5-mini
AZURE_API_KEY=your_azure_api_key_here
```

### 5. Launch the Application
```bash
uvicorn app:app --reload --port 8000
```
Open your browser and navigate to:
```
http://127.0.0.1:8000/
```

---

## 🔒 Security Notice
Do not commit your `.env` file to version control. The `.gitignore` file is pre-configured to keep your Azure credentials secure.
