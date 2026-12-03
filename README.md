# PIVOT

**Student Performance Intelligence and Prediction System Using Multi-Task Deep Neural Networks**

PIVOT is a research prototype for estimating final Portuguese course grades and performance bands using independent full-information and early-prediction models, a FastAPI service, and a Streamlit interface designed for educator decision support.

## Environment & Dataset

Target runtime is Python **3.11+** (verified on Python 3.11 in CI and CPython 3.13.7 locally). Setup via PowerShell:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
The UCI Portuguese dataset resides at `data/raw/student-por.csv` (see `data/README.md`). Validate it with:
```powershell
python -c "from src.data.ingestion import load_dataset; print(load_dataset().shape)"
```

## Training, API, and Operations

* **Training & Evaluation:** Execute training, ablation, feature analysis, and fairness scripts via `python -m src.training.train` and related modules. Results export to `reports/experiments/training_results.json` and artifacts to `artifacts/versions`.
* **API & App:** Launch FastAPI (`uvicorn api.main:app --reload`, docs at `/docs`) and Streamlit (`streamlit run app/streamlit_app.py`). Endpoints cover prediction, batch evaluation, scenarios, student profiles, and history.
* **Database & Tracking:** Configure MongoDB Atlas via `.env` for prediction history (no local fallback). Track experiments locally using MLflow:
  ```powershell
  mlflow ui --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
  ```
* **Tests & Checks:** Run compilation and test suites:
  ```powershell
  python -m compileall -q src api app
  python -m pytest -q
  ```
  *(Mongo integration tests can be enabled using `\$env:PIVOT_RUN_MONGO_TESTS = "1"` alongside `tests/test_database.py`).* GitHub Actions automatically installs Python 3.11 dependencies and executes test/import checks.

## Repository Structure & Documentation

<<<<<<< Updated upstream
* `notebooks/`, `src/data/`, `src/preprocessing/`, `src/models/`, `src/training/`, `src/evaluation/`: Core pipelines and research notebooks.
* `api/` & `app/streamlit_app.py`: Service endpoints and the multi-page dashboard.
* `reports/`: Review `reports/model_card.md` for ethical/limitations guidelines and `reports/leakage_audit.md` for leakage checks. See `IMPLEMENTATION_STATUS.md` for project completion tracking.
=======
## API and app

Start API:

```powershell
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Open API documentation at `http://127.0.0.1:8000/docs`. Start the Streamlit app in another shell:

```powershell
python -m streamlit run app/streamlit_app.py
```

On first launch, create the administrator account from the app's setup screen. The administrator creates educator and student accounts, creates classes, and assigns members. Student, educator, and admin API permissions are checked server-side. The DNN is the default prediction model and uses its fitted preprocessing pipeline; Random Forest remains available for comparison. Technical evaluation details appear only in the admin Model Monitoring area.

## MongoDB Atlas and MLflow

Copy `.env.example` to `.env`, fill in an Atlas URI and database name, and set `PIVOT_AUTH_SECRET` to a private random value. The API loads `.env` at startup. No credentials belong in source control. The application does not start a local database fallback. Account login, class records, attendance, assignments and prediction history require Atlas to be configured and reachable.

MLflow uses local SQLite metadata and local artifacts:

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

## Tests and checks

```powershell
python -m compileall -q src api app
python -m pytest -q
```

The Atlas integration checks use a separate `pivot_test` database, create temporary test-only records, verify profile/history reads, and clean them up:

```powershell
$env:PIVOT_RUN_MONGO_TESTS = "1"
python -c "from dotenv import dotenv_values; import os,pytest; os.environ.update({k:v for k,v in dotenv_values('atlas-credentials.env').items() if v}); raise SystemExit(pytest.main(['-q','tests/test_database.py']))"
```

GitHub Actions installs Python 3.13.7 dependencies and runs import compilation/tests without retraining models or downloading data.

## Repository map

- `notebooks`: four reproducible data, feature, model and research review notebooks
- `src/data`: ingestion, schema validation and stratified split
- `src/preprocessing`: feature contracts and fold-fitted transformers
- `src/models`, `src/training`: multi-task Keras network and training entry point
- `src/evaluation`: metrics, calibration helper, fairness and feature analysis
- `api`: prediction, authentication, role authorization, class, attendance, academic-record and history endpoints
- `app/streamlit_app.py`: separate Student, Educator and Administrator portals
- `artifacts/versions`: versioned learned model bundles
- `reports/model_card.md`: intended use, limitations and ethical considerations

See [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) for verified completion and remaining gaps. Dataset acquisition and run results must not be represented as completed unless backed by the files and commands recorded there.
The leakage checks are documented in [reports/leakage_audit.md](reports/leakage_audit.md), and measured limitations/results are in [reports/model_card.md](reports/model_card.md).
>>>>>>> Stashed changes
