# Qlik to Power BI Accelerator

AI-powered tool to convert Qlik assets to Power BI artifacts.

## Features
- **DAX Converter**: Qlik Set Analysis → DAX measures
- **Backend Converter**: Qlik scripts → PySpark code
- **Visualization Converter**: Dashboard images → Power BI files

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Configure Azure OpenAI:
```bash
copy .env.example .env
```
Edit `.env` with your Azure OpenAI credentials.

3. Run Streamlit (Development):
```bash
streamlit run app.py
```

4. Run Production (React + FastAPI):
```bash
# Terminal 1 - Backend
uvicorn api.main:app --reload

# Terminal 2 - Frontend (PowerShell)
Push-Location frontend; npm start
```

## Folder Structure
```
QliktoPowerBI/
├── core/              # AI engine
├── converters/        # DAX, Backend, Viz converters
├── api/              # FastAPI backend
├── frontend/         # React UI
├── app.py            # Streamlit UI
└── outputs/          # Generated files
```

## Usage

### Streamlit
1. Open http://localhost:8501
2. Select converter tab
3. Upload/paste input
4. Download results

### Production UI
1. Backend: http://localhost:8000
2. Frontend: http://localhost:3000
3. Use web interface

## Architecture
- **AI-First**: Azure OpenAI handles all conversions
- **Minimal Code**: Single-file converters
- **No Comments**: Self-documenting code
- **Production-Ready**: FastAPI + React for scalability
