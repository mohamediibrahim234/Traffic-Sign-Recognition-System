"""Streamlit demonstration UI.

Run:  streamlit run app/streamlit_app.py
If the environment variable TSR_API_URL is set (e.g. http://localhost:8000) the UI
calls the FastAPI service; otherwise it loads the model in-process (used for the
single-container cloud deployment).
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402
import streamlit as st  # noqa: E402

from tsr.config import DEFAULT_MODEL_PATH, REPORTS_DIR  # noqa: E402
from tsr.inference import Predictor  # noqa: E402
from tsr.preprocess import InvalidImageError, decode_image  # noqa: E402

API_URL = os.environ.get("TSR_API_URL", "").rstrip("/")
SAMPLES_DIR = ROOT / "app" / "samples"

st.set_page_config(page_title="Traffic Sign Recognition", page_icon="🚦", layout="wide")


@st.cache_resource(show_spinner="Loading model ...")
def get_predictor() -> Predictor:
    return Predictor(DEFAULT_MODEL_PATH)


def predict(data: bytes, name: str) -> dict:
    if API_URL:
        r = requests.post(f"{API_URL}/predict", files={"file": (name, data, "application/octet-stream")}, timeout=30)
        if r.status_code != 200:
            raise InvalidImageError(r.json().get("detail", r.text))
        return r.json()
    return get_predictor().predict_bytes(data)


st.title("🚦 Traffic Sign Recognition System")
st.caption("GTSRB · 43 classes · PyTorch + FastAPI + Streamlit — DEPI graduation project (NHA-5-170). "
           "Research prototype: not validated for real driving.")
st.sidebar.markdown(f"**Backend:** {'FastAPI at ' + API_URL if API_URL else 'in-process model'}")

tab_img, tab_vid, tab_model = st.tabs(["🖼️ Image", "🎞️ Recorded video", "📊 Model"])

with tab_img:
    left, right = st.columns([1, 1])
    with left:
        up = st.file_uploader("Upload a cropped traffic-sign image",
                              type=["png", "jpg", "jpeg", "bmp", "webp", "ppm"])
        samples = sorted(SAMPLES_DIR.glob("*.png")) if SAMPLES_DIR.exists() else []
        pick = st.selectbox("…or choose a sample from the GTSRB test set", ["—"] + [s.name for s in samples])
        data, name = None, None
        if up is not None:
            data, name = up.getvalue(), up.name
        elif pick != "—":
            data, name = (SAMPLES_DIR / pick).read_bytes(), pick
        if data:
            try:
                st.image(decode_image(data), caption=name, width=220)
            except InvalidImageError as e:
                st.error(str(e))
                data = None
    with right:
        if data:
            try:
                res = predict(data, name)
                st.success(f"**{res['class_name']}** (class {res['class_id']})")
                st.metric("Confidence", f"{res['confidence']:.1%}", help=f"latency {res['latency_ms']} ms")
                df = pd.DataFrame(res["top_k"])
                st.bar_chart(df.set_index("class_name")["confidence"], horizontal=True)
                if res["confidence"] < 0.6:
                    st.warning("Low confidence — the image may not be a GTSRB sign or may be poorly cropped.")
            except Exception as e:  # noqa: BLE001
                st.error(f"Prediction failed: {e}")

with tab_vid:
    st.info("Classifier-only models need a sign crop. The video demo first proposes candidate regions with an "
            "HSV colour heuristic, then classifies each crop. It is a feasibility demo, not a validated detector.")
    vid = st.file_uploader("Upload a short recorded video (mp4/avi/mov)", type=["mp4", "avi", "mov", "mkv"])
    demo = ROOT / "reports" / "demo" / "demo_input.mp4"
    use_demo = st.checkbox("Use the bundled demo clip", value=vid is None and demo.exists(), disabled=not demo.exists())
    conf = st.slider("Confidence threshold", 0.5, 0.99, 0.85, 0.01)
    max_frames = st.number_input("Max frames to process", 30, 3000, 300, 30)
    if st.button("Process video", type="primary") and (vid or use_demo):
        from tsr.video import process_video
        with tempfile.TemporaryDirectory() as td:
            src = str(demo) if (use_demo and not vid) else str(Path(td) / vid.name)
            if vid:
                Path(src).write_bytes(vid.getvalue())
            dst = str(Path(td) / "annotated.mp4")
            with st.spinner("Processing frames ..."):
                stats = process_video(get_predictor(), src, dst, conf_thr=conf, max_frames=int(max_frames))
            import cv2
            cap = cv2.VideoCapture(dst)
            frames = []
            for idx in np.linspace(0, max(stats["frames"] - 1, 0), 6).astype(int):
                cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
                ok, f = cap.read()
                if ok:
                    frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
            cap.release()
            if frames:
                st.image(frames, width=320, caption=[f"annotated frame {i + 1}" for i in range(len(frames))])
            st.download_button("Download annotated video", Path(dst).read_bytes(), "annotated.mp4", "video/mp4")
        st.json(stats)

with tab_model:
    sel = REPORTS_DIR / "selected_model.json"
    comp = REPORTS_DIR / "model_comparison.csv"
    if comp.exists():
        st.subheader("Model comparison on the official GTSRB test set (12,630 images)")
        st.dataframe(pd.read_csv(comp), use_container_width=True)
    if sel.exists():
        m = json.loads(sel.read_text())
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Selected model", m["model"])
        c2.metric("Test accuracy", f"{m['accuracy']:.2%}")
        c3.metric("Macro F1", f"{m['macro_f1']:.3f}")
        c4.metric("CPU latency", f"{m['latency_ms_mean']:.1f} ms")
    for fig in ["model_comparison.png", f"confusion_{json.loads(sel.read_text())['model']}.png" if sel.exists() else "",
                "class_distribution.png"]:
        p = REPORTS_DIR / "figures" / fig
        if fig and p.exists():
            st.image(str(p), use_container_width=True)
