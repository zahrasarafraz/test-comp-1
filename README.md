# PC Learner

A Streamlit app that teaches how PC parts work and builds a PC recommendation from a budget.

- **Learn PC Parts**: explanations for CPU, GPU, RAM, Motherboard, Storage, PSU and Case, plus a 10-question quiz for each part
- **Build My PC**: choose a use case and a budget, and the app picks the best parts that fit
- **Bonus: Ask AI**: a small helper powered by Groq (needs an API key)

## Run it in a GitHub Codespace

1. On the repo page click **Code > Codespaces > Create codespace on main**
2. In the terminal run: `streamlit run app.py`
3. Open the preview that appears (or the **PORTS** tab, port 8501)

For the Ask AI feature, create `.streamlit/secrets.toml` with:

```
GROQ_API_KEY = "your_key_here"
```

This file is listed in `.gitignore`, so it is never uploaded.

## Files

| File | What it does |
|---|---|
| `app.py` | The app: pages, recommendation logic, sidebar |
| `component_info.py` | Explanations for each PC part |
| `quiz_data.py` | The quizzes (10 questions per part) |
| `components.csv` | The parts, prices and scores |
| `styles.css` | The design |
| `.streamlit/config.toml` | The colour theme |
| `.devcontainer/devcontainer.json` | The Codespace setup |
