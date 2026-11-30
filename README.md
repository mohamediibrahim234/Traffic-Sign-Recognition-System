# 🚦 Traffic Sign Recognition System Using Deep Learning

DEPI ML Diploma graduation project — **Traffic Vision Team (NHA-5-170)**
Abanoub (Team Lead / Backend) · Moussa (Data Analyst) · Mohamed Ibrahim (ML Engineer) · Peter (QA, Video Demo & Docs)

An end-to-end, reproducible prototype that classifies traffic-sign images into the 43 classes of the
**German Traffic Sign Recognition Benchmark (GTSRB)**, served through a **FastAPI** REST service and a
**Streamlit** web UI, with a recorded-video feasibility demo.

> ⚠️ Research prototype. It is **not** validated for real driving and must not be used for vehicle control.

## Results (official GTSRB test set, 12,630 images)

| Model | Input | Params | Accuracy | Macro F1 | CPU latency (ms) | Size (MB) |
|---|---|---|---|---|---|---|
| ResNet-18 (transfer) | 64 px | 11.20 M | 99.37% | 0.9927 | 83.8 | 44.9 |
| **Baseline CNN (custom) — deployed** | 48 px | 1.08 M | **99.37%** | **0.9915** | **27.4** | **4.3** |
| MobileNetV2 (transfer) | 64 px | 2.28 M | 98.35% | 0.9778 | 78.3 | 9.4 |

- All three models were trained on a free **Google Colab Tesla T4 GPU** (~11.5 min in total); latency is measured
  per image on a laptop CPU (Intel i7-10810U), including preprocessing.
- **Selection rule:** the fastest model whose macro F1 is within 0.005 of the best and whose p95 latency is < 100 ms.
  The baseline CNN matches ResNet-18 within 0.0012 macro F1 while being ~3× faster and ~10× smaller.
- Targets from the project plan: ≥ 95% accuracy, ≥ 0.90 macro F1, < 100 ms latency, ≥ 10 FPS video — **all met**.
- **Video demo:** 11.9 processed FPS at 640×360; 14 of 21 signs in the demo clip recognised, 0 wrong labels.
- **Tests:** 24/24 automated tests pass (unit, data integrity, API end-to-end, latency, video) + 7 manual system tests.

| | |
|---|---|
| ![confusion](reports/figures/confusion_baseline_cnn.png) | ![comparison](reports/figures/model_comparison.png) |

## Features

- **Leakage-safe data pipeline** — validation built from whole physical-sign *tracks* (no near-duplicate frames across splits); official test set untouched until the final evaluation.
- **Shared preprocessing** — CLAHE contrast enhancement → resize → normalisation, identical for training, API and UI.
- **Three models under one protocol** — multi-scale custom CNN (Sermanet & LeCun-inspired), ImageNet-pretrained ResNet-18 and MobileNetV2; class-weighted loss for the 10.7× class imbalance.
- **Full evaluation** — accuracy, macro precision/recall/F1, per-class report, confusion matrix, error gallery, CPU latency.
- **FastAPI service** — `/predict`, `/predict/batch`, `/health`, `/model-info`, `/classes`, with input validation (400/413/415/422).
- **Streamlit UI** — image, recorded-video and model-metrics tabs; works with the API or standalone.
- **Video demo** — HSV colour region proposals → crop → classify → annotated video + FPS.
- **Quality** — pytest suite and GitHub Actions CI; Docker / Streamlit Cloud / Render deployment configs.

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

uvicorn api.main:app --port 8000          # API -> http://localhost:8000/docs
streamlit run app/streamlit_app.py        # UI  -> http://localhost:8501
```

Or with Docker: `docker compose up --build`. Cloud options are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Reproduce the experiments

**Training on a free GPU (used for the reported results):** upload
[notebooks/train_gpu_colab.ipynb](notebooks/train_gpu_colab.ipynb) to Google Colab, choose *Runtime → Change runtime
type → T4 GPU*, then *Run all*. The notebook is self-contained (it embeds `src/tsr`, downloads GTSRB, trains the three
models) and downloads `tsr_gpu_results.zip`. Then, locally:

```powershell
pip install -r requirements-dev.txt
python scripts/download_data.py              # GTSRB -> data/raw (~350 MB), needed for evaluation
python scripts/eda.py                        # EDA figures + reports/eda_summary.json
python scripts/colab/import_results.py tsr_gpu_results.zip
$env:PYTHONPATH = "src"
python -m tsr.evaluate                       # test-set comparison + models/best_model.pt
python scripts/export_samples.py
python scripts/make_demo_video.py; python scripts/run_video_demo.py
pytest -q
```

Training locally also works (`python -m tsr.train --model baseline_cnn --epochs 20`, or `scripts/run_training.ps1`)
but is slow without a GPU. After changing `src/tsr`, regenerate the notebook with `python scripts/colab/build_notebook.py`.

## Repository layout

```
api/                 FastAPI service
app/                 Streamlit UI (+ samples/: one GTSRB test image per class)
src/tsr/             config, classes, preprocess, data, models, train, evaluate, inference, video
notebooks/           self-contained Google Colab GPU training notebook
scripts/             download, EDA, samples, demo video, video benchmark, diagrams, Colab build/import
tests/               pytest suite (TC-01 … TC-20)
models/              best_model.pt (deployed) + baseline_cnn.pt
reports/             metrics JSON/CSV, figures, experiment log, demo videos, test results
docs/
  stage_submissions/ Stage 1–6 deliverables (PDF + DOCX/PPTX)
  diagrams/          architecture, use-case, sequence, model diagrams
  builder/           scripts that generate the Stage 3–6 documents from reports/
  DEPLOYMENT.md
```

## Project documents

| Stage | Files |
|---|---|
| 1. Project Planning & Management | [PDF](docs/stage_submissions/01_Project_Planning_and_Management.pdf) |
| 2. Literature Review | [PDF](docs/stage_submissions/02_Literature_Review.pdf) |
| 3. Requirements Gathering | [PDF](docs/stage_submissions/03_Requirements_Gathering.pdf) · [DOCX](docs/stage_submissions/03_Requirements_Gathering.docx) |
| 4. System Analysis & Design | [PDF](docs/stage_submissions/04_System_Analysis_and_Design.pdf) · [DOCX](docs/stage_submissions/04_System_Analysis_and_Design.docx) |
| 5. Implementation | [PDF](docs/stage_submissions/05_Implementation.pdf) · [DOCX](docs/stage_submissions/05_Implementation.docx) |
| 6. Final Report & Testing | [PDF](docs/stage_submissions/06_Final_Report_and_Testing.pdf) · [DOCX](docs/stage_submissions/06_Final_Report_and_Testing.docx) |
| 6. Final Presentation | [PDF](docs/stage_submissions/06_Final_Presentation.pdf) · [PPTX](docs/stage_submissions/06_Final_Presentation.pptx) |

## Limitations

- Trained only on German signs (GTSRB, 2011); other countries, night, rain and heavy occlusion are not represented.
- The classifier expects a cropped sign; the video demo's colour-based region proposer is a heuristic, not a trained detector, and misses white/grey signs.
- The bundled demo clip is synthetic (unseen GTSRB test images moved over a drawn road); it shows the pipeline works, not road performance.
- Confidence is an uncalibrated softmax probability.

## References

1. J. Stallkamp et al., "The German Traffic Sign Recognition Benchmark," IJCNN 2011.
2. D. Cireșan et al., "Multi-column deep neural networks for image classification," CVPR 2012.
3. P. Sermanet and Y. LeCun, "Traffic sign recognition with multi-scale convolutional networks," IJCNN 2011.
4. T. Lin, "Comparative Analysis of Deep Learning Models for Efficient Traffic Sign Recognition," ACE 2025.

Dataset: GTSRB © INI, Ruhr-Universität Bochum — free for research and educational use.
