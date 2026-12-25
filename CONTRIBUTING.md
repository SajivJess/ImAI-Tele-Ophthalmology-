# Contributing to ImAI

Thank you for your interest in contributing to **ImAI (Intelligent Medical AI for Eyes)**!

This repository is a public fork of [`Niranjana-arul/ImAI`](https://github.com/Niranjana-arul/ImAI).

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/SajivJess/ImAI.git
   cd ImAI
   ```
2. Create and activate a Python virtual environment and install web dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   ```
   *(To run the EfficientNetB3 fundus classification notebooks, also install `pip install -r requirements-ml.txt`.)*

## Running Verification Checks

- Check Python syntax:
  ```bash
  python -m compileall app.py
  ```
- Start the Flask screening portal locally:
  ```bash
  python app.py
  ```

## Guidelines

- Keep pull requests focused and concise.
- Preserve existing copyright notices and upstream attribution ([LICENSE](LICENSE)).
- Never commit `.env` files, patient intake records (`imai_data/`), fundus uploads, or personal filesystem paths.

## License

By contributing, you agree that your contributions will be licensed under the MIT License (see [LICENSE](LICENSE)).
