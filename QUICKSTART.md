# Quick Start Guide

Get up and running in 5 minutes!

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Set Up Environment

```bash
cp .env.example .env
```

Edit `.env` with your API keys:
- OPENAI_API_KEY (required)
- LANGSMITH_API_KEY (required)
- OPENWEATHER_API_KEY (optional, for weather features)

## 3. Run the Application

```bash
streamlit run app.py
```

## 4. Try It Out

### Upload a Document
1. Click "Upload PDF Document" in the sidebar
2. Select any PDF file
3. Click "Process PDF"

### Ask Questions

**Weather:**
- "What's the weather in Paris?"
- "Temperature in Tokyo"

**Documents:**
- "Summarize the main points"
- "What does the document say about X?"

## 5. Run Tests (Optional)

```bash
pytest
```

## Troubleshooting

**Missing API keys?**
```bash
export OPENAI_API_KEY=your_key
export LANGSMITH_API_KEY=your_key
```

**Import errors?**
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

**Need help?** Check README.md for detailed documentation.
