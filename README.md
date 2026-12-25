# ImAI — Intelligent Medical AI for Eyes

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)](requirements.txt)
[![Flask](https://img.shields.io/badge/Flask-Tele--Ophthalmology-000000?style=flat&logo=flask&logoColor=white)](app.py)
[![Upstream Fork](https://img.shields.io/badge/Upstream-Niranjana--arul%2FImAI-181717?style=flat&logo=github)](https://github.com/Niranjana-arul/ImAI)

**ImAI** (pronounced `/ɪmɐɪ̯/`, from the Tamil word *இமை* meaning *eyelid*) is a tele-ophthalmology web screening and retinal disease classification platform designed to bring accessible vision screening and specialist review to rural and underserved communities.

> **Upstream Attribution:** This repository is a maintained open-source fork of [`Niranjana-arul/ImAI`](https://github.com/Niranjana-arul/ImAI) (MIT License — Copyright (c) 2024 Niranjana A).

---

## 🎯 Purpose & What Problem Does It Solve?

Millions of people—particularly in rural or resource-constrained regions—lack timely access to qualified ophthalmologists, leading to preventable vision loss from cataract, glaucoma, diabetic retinopathy, and macular degeneration. Conducting large-scale eye camps manually requires substantial specialist manpower and delays fundus image triage.

**ImAI** addresses this bottleneck by:
- Providing a **guided Snellen visual acuity screening workflow** (left eye → right eye) usable in camp or clinic intake settings.
- Capturing **structured patient history + fundus image uploads** organized by hospital/clinic for remote specialist review.
- Training an **EfficientNetB3 multi-class ocular disease classifier (`notebooks/`)** on retinal fundus imagery to support automated pre-screening.

---

## ✨ Innovation & Key Highlights

- **Guided Left & Right Eye Snellen Acuity Screening (`/L_eyetest`, `/R_eyetest`, `/2session`)**: Digitizes interactive Snellen eye chart line verification and tracks per-eye acuity remarks (`Normal Vision`, `Near normal vision`, `Low vision`) across Flask sessions.
- **Hospital-Partitioned Intake & Fundus Archiving (`/submit`)**: Sanitizes clinic names and uploaded fundus images (`secure_filename`), saves fundus imagery safely under configurable `IMAI_DATA_DIR`, and appends structured patient intake records to clinic-specific `data.csv` logs.
- **Deep Learning Ocular Classifier Notebooks (`notebooks/`)**: Two Keras/TensorFlow `EfficientNetB3` transfer-learning training & evaluation notebooks (`eye_diseases_classification_initial.ipynb` and `ocular_disease_classify.ipynb`) with stratified train/val/test splitting, confusion matrices, and model/class-dictionary export.

---

## 🚀 Features

- **Tele-Ophthalmology Web Portal (`app.py`, `templates/`, `static/`)**:
  - Overview & feature showcase (`GET /`)
  - Left-eye and right-eye Snellen visual acuity screening (`GET/POST /L_eyetest`, `/R_eyetest`)
  - Patient demographic & ophthalmic history intake form with fundus upload (`GET/POST /2session`, `POST /submit`)
  - Env-gated doctor portal access verification (`POST /diagnosis` using `DOCTOR_ACCESS_ID`)
- **Deep Learning Training Notebooks (`notebooks/`)**:
  - `eye_diseases_classification_initial.ipynb`
  - `ocular_disease_classify.ipynb`

---

## 🛠️ Tech Stack

| Layer | Technology |
| --- | --- |
| **Web Portal** | Python 3.10+, Flask, Werkzeug Security, Jinja2 Templates, HTML/CSS |
| **ML Notebooks** | TensorFlow / Keras (`EfficientNetB3`), NumPy, Pandas, scikit-learn, OpenCV, Matplotlib, Seaborn |

---

## 📋 Prerequisites & Step-by-Step Installation

### Prerequisites
- **Python 3.10+**
- `pip` (plus Jupyter / Kaggle / Colab if running the training notebooks)

### 1. Clone the Repository
```bash
git clone https://github.com/SajivJess/ImAI.git
cd ImAI
```

### 2. Set Up & Install Web Dependencies
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

*(Optional — only needed to run the ML notebooks or load a trained `.h5` model via `IMAI_MODEL_PATH`:)*
```bash
pip install -r requirements-ml.txt
```

### 3. Run the Flask Screening Portal
```bash
python app.py
```
Open `http://localhost:5000` in your browser.

---

## 🧭 Step-by-Step How to Use

### Web Screening Workflow
1. **Home Screen (`/`)**: Review the vision screening options and click **Start Session** under Basic or Advanced Vision Test.
2. **Left Eye Screening (`/L_eyetest`)**: Enter the Snellen chart characters visible for each line and click **Submit**.
3. **Right Eye Screening (`/R_eyetest`)**: Repeat with the right eye and submit to calculate both `L_remarks` and `R_remarks`.
4. **Patient Intake & Fundus Upload (`/2session` → `/submit`)**: Enter patient demographics, ophthalmic history (glaucoma/macular degeneration history, BP, diabetes, chief complaints), clinic/hospital name, and attach a fundus image. Records are stored under `<IMAI_DATA_DIR>/<hospital>/data.csv` and `<IMAI_DATA_DIR>/<hospital>/fundus_images/`.
5. **Doctor Verification (`/diagnosis`)**: Set `DOCTOR_ACCESS_ID=<your-access-code>` in `.env` before submitting the doctor verification form on the home page.

### Retinal Classification Notebooks (`notebooks/`)
1. Download an ocular fundus image dataset (structured by class subdirectories) and set `OCULAR_DATASET_DIR` (or Kaggle dataset path) plus `IMAI_SAVE_DIR` (defaults to `./outputs`).
2. Open and run `notebooks/ocular_disease_classify.ipynb` or `notebooks/eye_diseases_classification_initial.ipynb` in JupyterLab / Google Colab / Kaggle.

---

## ⚙️ Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | Interface bound by Flask |
| `PORT` | `5000` | Port served by Flask |
| `FLASK_DEBUG` | `false` | Enable Flask debug mode (`true`/`false`) |
| `FLASK_SECRET_KEY` | *(random hex)* | Session signing key |
| `IMAI_DATA_DIR` | `imai_data` | Directory where hospital CSVs and fundus images are written |
| `IMAI_MODEL_PATH` | *(empty)* | Optional path to a trained Keras `.h5`/`.keras` ocular model |
| `DOCTOR_ACCESS_ID` | *(empty)* | Optional doctor verification ID for `POST /diagnosis` |
| `OCULAR_DATASET_DIR` | `/kaggle/input/ocular-disease/dataset/dataset` | Dataset folder for notebook training |
| `IMAI_SAVE_DIR` | `./outputs` | Export directory for trained `.h5` weights and class dictionaries |

---

## 📁 Project Structure

```text
ImAI/
├── app.py                     # Flask tele-ophthalmology screening web application
├── templates/                 # Jinja2 HTML views (home, Snellen left/right eye tests, intake, diagnosis)
├── static/                    # Stylesheets, Snellen eye chart, and screening graphics
├── notebooks/                 # Cleaned EfficientNetB3 fundus classification notebooks
│   ├── eye_diseases_classification_initial.ipynb
│   └── ocular_disease_classify.ipynb
├── requirements.txt           # Lightweight Flask web dependencies
├── requirements-ml.txt        # Optional TensorFlow/ML notebook dependencies
├── .env.example               # Environment configuration template
├── CONTRIBUTING.md            # Contribution guidelines
├── LICENSE                    # MIT License (Copyright (c) 2024 Niranjana A)
└── README.md                  # Documentation & setup guide
```

---

## 🙏 Attribution & 📄 License

- **Upstream Repository:** [`Niranjana-arul/ImAI`](https://github.com/Niranjana-arul/ImAI)
- **License:** **MIT License** — see [LICENSE](LICENSE) for full copyright and permission details.
- **Contributions:** See [CONTRIBUTING.md](CONTRIBUTING.md) before opening pull requests.
