CYRI - how to run

1. Install Python 3.10+ and open this folder in VS Code.
2. Terminal:
     python -m venv venv
     venv\Scripts\activate          (Windows)   |   source venv/bin/activate (Mac/Linux)
     pip install -r requirements.txt
3. Rename .env.example to .env and paste your Gemini API key in it.
4. Run:  python app.py
5. Open http://127.0.0.1:5000 in your browser.
6. For testing/metrics: add examples in evaluate.py, then run  python evaluate.py
