# Bafna Metabolic Centre — Deployment Guide

## Option 1: Streamlit Community Cloud (Recommended — Free, accessible anywhere)

### Steps:
1. Create a GitHub account at github.com
2. Create a new private repository called `bafna-metabolic-centre`
3. Upload these files to the repository:
   - `app.py`
   - `requirements.txt`
   - `NIN Guidelines/` folder (with both PDFs)
4. Go to share.streamlit.io → Sign in with GitHub
5. Click "New app" → select your repository → set main file as `app.py`
6. Under **Advanced settings → Secrets**, add:
   ```
   ANTHROPIC_API_KEY = "sk-ant-api03-..."
   ```
7. Click Deploy → your app gets a public URL like `https://bafna-metabolic.streamlit.app`
8. Share this URL with your staff — works on any browser, any device

### Your API Key Security:
- NEVER put your API key in app.py
- Always use Streamlit Secrets (step 6 above)
- Your current key (in the old app.py) has been exposed — rotate it at console.anthropic.com

---

## Option 2: Run Locally on Mac

```bash
# Install dependencies
pip install -r requirements.txt

# Set API key (run this once in terminal)
export ANTHROPIC_API_KEY="sk-ant-api03-yourkey"

# Run
streamlit run app.py
```

App opens at http://localhost:8501

---

## Folder Structure Required:
```
bafna-metabolic-centre/
├── app.py
├── requirements.txt
├── README.md
└── NIN Guidelines/
    ├── healthy eating diet.pdf
    └── NIN Guidelines.pdf
```

---

## What Changed in the Revamp:
1. **API key secured** — moved to environment variable / Streamlit secrets
2. **NIN Guidelines loaded** — both PDFs read at startup, injected into every Claude call
3. **Comorbidity engine** — 10 comorbidity-specific dietary protocols built in
4. **Upgraded to claude-sonnet-4-6** — much better clinical reasoning than Haiku
5. **PyPDF2 → pdfplumber** — more reliable PDF extraction
6. **Waist circumference** — added as input (critical for central obesity assessment)
7. **Additional labs** — FBS, PPBS, TG, eGFR, TSH added
8. **Additional meds field** — for antihypertensives, statins, thyroid meds
9. **Water intake** — tracked and referenced in output
10. **Cooking style** — affects practical advice
11. **Beautiful printable output** — A4-optimised CSS, styled tables, section headers
12. **Print button** — Cmd+P → Save as PDF gives clean A4 output
13. **max_tokens: 8000** — full comprehensive plan (was 4096)
14. **Session state** — last plan persists across interactions
