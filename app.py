<<<<<<< HEAD

from pathlib import Path
from datetime import datetime
import json
import tempfile
import sqlite3
import hashlib
import secrets
import hmac

import streamlit as st
import pandas as pd
import plotly.express as px
from PIL import Image
from src.predict import (
    predict_image,
    predict_image_v2,
    CLASS_NAMES
)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="NeuroScan AI | Brain MRI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "last_image" not in st.session_state:
    st.session_state.last_image = None

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* Theme colors */
:root {
    --bg: #080d19;
    --panel: #101a2d;
    --panel2: #14213a;
    --border: #263753;
    --cyan: #54e4e2;
    --blue: #7b9cff;
    --muted: #9babc4;
}

/* Main application and typography */
.stApp,
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse at 5% 0%, #122343 0%, transparent 38%),
        #080d19 !important;
    color: #f1f5f9;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #f2f6ff !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: #0b1323;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: #e5edff;
}

hr {
    border-color: #263753;
}

footer,
#MainMenu {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: #080d19 !important;
}

[data-testid="stToolbar"],
[data-testid="stDecoration"] {
    background: transparent !important;
}

/* Hero, panels and metric cards */
.hero {
    background: linear-gradient(115deg, #142c49, #122039 60%, #132c3d);
    border: 1px solid #29435d;
    border-radius: 22px;
    padding: 28px 30px;
    margin-bottom: 24px;
}

.eyebrow {
    color: var(--cyan);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(26px, 4vw, 38px);
    font-weight: 700;
    margin: 8px 0;
    color: white;
}

.hero-subtitle {
    color: #b5c5dc;
    font-size: 15px;
    line-height: 1.7;
}

.panel {
    background: linear-gradient(145deg, #111d32, #0d1728);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 22px;
    margin-bottom: 18px;
}

.panel-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 19px;
    font-weight: 600;
    margin-bottom: 5px;
}

.muted {
    color: var(--muted);
    font-size: 13px;
}

.metric-card {
    background: linear-gradient(145deg, #14243c, #101a2b);
    border: 1px solid #2b405e;
    border-radius: 16px;
    padding: 18px;
    min-height: 118px;
}

.metric-label {
    color: #a7b8d0;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: #f5f8ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 700;
    margin-top: 8px;
}

.prediction-result {
    background: linear-gradient(120deg, #123d40, #112c39);
    border: 1px solid #286365;
    border-radius: 16px;
    padding: 20px;
    margin: 12px 0;
}

.prediction-name {
    color: #8af4e8;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 700;
}

/* General buttons */
.stButton > button {
    background: linear-gradient(90deg, #ef4444, #06b6d4) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 46px;
    transition: 0.2s ease;
}

.stButton > button p {
    color: #ffffff !important;
}

.stButton > button:hover {
    filter: brightness(1.12);
    border: 1px solid #67e8f9 !important;
}

/* Form submit buttons */
.stApp [data-testid="stFormSubmitButton"] button,
.stApp [data-testid="stFormSubmitButton"] button:hover,
.stApp [data-testid="stFormSubmitButton"] button:focus {
    background: #142b49 !important;
    background-color: #142b49 !important;
    color: #ffffff !important;
    border: 1px solid #2b527b !important;
    border-radius: 10px !important;
    opacity: 1 !important;
    box-shadow: none !important;
}

.stApp [data-testid="stFormSubmitButton"] button *,
.stApp [data-testid="stFormSubmitButton"] button p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}

.stApp [data-testid="stFormSubmitButton"] button:hover {
    background: #1b3b60 !important;
    border-color: #22d3ee !important;
}

/* Text and password inputs */
.stTextInput input,
.stTextInput input:focus,
.stTextInput input:hover,
.stPasswordInput input {
    background-color: #111c30 !important;
    color: #ffffff !important;
    border: 1px solid #34445f !important;
    border-radius: 10px !important;
    caret-color: #22d3ee !important;
}

.stTextInput label,
.stTextInput label p,
.stTabs [data-baseweb="tab"] p {
    color: #e2e8f0 !important;
}

.stTextInput input::placeholder {
    color: #94a3b8 !important;
    opacity: 1 !important;
}

/* MRI uploader and uploaded file rows */
[data-testid="stFileUploader"] {
    background: #111e32;
    border-radius: 13px;
    padding: 12px;
}

.stApp [data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    background-color: #101d31 !important;
    border: 1px dashed #22d3ee !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color: #f2f6ff !important;
}

.stApp [data-testid="stFileUploader"] button {
    background-color: #142b49 !important;
    color: #ffffff !important;
    border: 1px solid #2b527b !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background: #54e4e2 !important;
    color: #08111e !important;
    border: none !important;
}

.stApp [data-testid="stFileUploader"] button:hover {
    background-color: #1b3b60 !important;
    border-color: #22d3ee !important;
}

[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span {
    color: #cbd8ed !important;
}

.stApp [data-testid="stFileUploaderFile"],
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"],
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] > div {
    background-color: #142b49 !important;
    color: #f1f5f9 !important;
    border: 1px solid #2b527b !important;
    border-radius: 10px !important;
}

.stApp [data-testid="stFileUploaderFile"] *,
.stApp [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] * {
    color: #f1f5f9 !important;
    -webkit-text-fill-color: #f1f5f9 !important;
    opacity: 1 !important;
}

.stApp [data-testid="stFileUploaderFile"] svg,
.stApp [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] svg {
    color: #54e4e2 !important;
    fill: #54e4e2 !important;
}

/* Streamlit metric widgets */
[data-testid="stMetric"] {
    background: #14213a !important;
    border: 1px solid #304766 !important;
    padding: 15px;
    border-radius: 13px;
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] label *,
[data-testid="stMetric"] [data-testid="stMetricLabel"],
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #f2f6ff !important;
}

/* Download buttons */
[data-testid="stDownloadButton"] button {
    background: #14213a !important;
    color: #54e4e2 !important;
    border: 1px solid #54e4e2 !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
}

[data-testid="stDownloadButton"] button p {
    color: #54e4e2 !important;
}

[data-testid="stDownloadButton"] button:hover {
    background: #203451 !important;
}

/* Alerts, captions and expanders */
[data-testid="stAlert"] {
    background: #14213a !important;
    color: #f2f6ff !important;
    border: 1px solid #304766 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #f2f6ff !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #b8c9e1 !important;
}

[data-testid="stExpander"] {
    background: #101a2d !important;
    border: 1px solid #304766 !important;
    border-radius: 12px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
    color: #f2f6ff !important;
    -webkit-text-fill-color: #f2f6ff !important;
    opacity: 1 !important;
}

[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: #101a2d !important;
    color: #f2f6ff !important;
}

/* Data tables */
[data-testid="stDataFrame"],
[data-testid="stDataEditor"],
[data-testid="stTable"] {
    background: #101a2d !important;
    color: #f2f6ff !important;
    border: 1px solid #263753 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

[data-testid="stDataFrame"] *,
[data-testid="stTable"] * {
    color: #f2f6ff !important;
}

[data-testid="stDataFrame"] button {
    background: #142b49 !important;
    color: #f2f6ff !important;
    border-color: #304766 !important;
}

/* Chart containers */
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"],
[data-testid="stPyplotChart"],
[data-testid="stAltairChart"],
[data-testid="stPlotlyChart"] {
    background: #101a2d !important;
    border: 1px solid #263753 !important;
    border-radius: 14px !important;
    padding: 10px !important;
}

[data-testid="stVegaLiteChart"] canvas,
[data-testid="stVegaLiteChart"] svg,
[data-testid="stArrowVegaLiteChart"] canvas,
[data-testid="stArrowVegaLiteChart"] svg {
    background: transparent !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIMPLE MULTI-USER AUTHENTICATION ----------------
# Demo-ready local authentication. For a public production deployment,
# use a managed auth provider and persistent database.
AUTH_DB = Path(__file__).parent / "users.db"


def init_auth_db():
    with sqlite3.connect(AUTH_DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def hash_password(password, salt_hex=None):
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000)
    return salt.hex(), digest.hex()


def create_user(username, password):
    salt, password_hash = hash_password(password)
    try:
        with sqlite3.connect(AUTH_DB) as conn:
            conn.execute(
                "INSERT INTO users (username, salt, password_hash, created_at) VALUES (?, ?, ?, ?)",
                (username, salt, password_hash, datetime.now().isoformat(timespec="seconds")),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def verify_user(username, password):
    with sqlite3.connect(AUTH_DB) as conn:
        row = conn.execute(
            "SELECT salt, password_hash FROM users WHERE username = ?", (username,)
        ).fetchone()
    if not row:
        return False
    _, attempted_hash = hash_password(password, row[0])
    return hmac.compare_digest(attempted_hash, row[1])


init_auth_db()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = ""

if not st.session_state.authenticated:
    st.markdown("""
    <div class="hero">
        <div class="eyebrow">SECURE WORKSPACE</div>
        <div class="hero-title">🧠 NeuroScan AI</div>
        <div class="hero-subtitle">Sign in or create an account to access the Brain MRI Analysis Studio.</div>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])

    with login_tab:
        with st.form("login_form"):
            login_username = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submit = st.form_submit_button("Sign in", use_container_width=True)
        if login_submit:
            username = login_username.strip()
            if verify_user(username, login_password):
                st.session_state.authenticated = True
                st.session_state.username = username
                st.session_state.history = []
                st.session_state.last_result = None
                st.session_state.last_image = None
                st.rerun()
            else:
                st.error("Incorrect username or password.")

    with signup_tab:
        with st.form("signup_form"):
            new_username = st.text_input("Choose a username", key="signup_username")
            new_password = st.text_input("Create password (at least 8 characters)", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm password", type="password", key="signup_confirm")
            signup_submit = st.form_submit_button("Create account", use_container_width=True)
        if signup_submit:
            username = new_username.strip()
            if len(username) < 3:
                st.error("Username must contain at least 3 characters.")
            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif create_user(username, new_password):
                st.success("Account created. You can now sign in.")
            else:
                st.error("That username already exists. Please choose another.")

    st.caption("Educational project only. Do not upload identifiable patient records or use results for medical decisions.")
    st.stop()

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🧠 NeuroScan AI")
    st.caption("BRAIN MRI INTELLIGENCE")
    st.write(f"Signed in as **{st.session_state.username}**")
    if st.button("Sign out", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.username = ""
        st.session_state.history = []
        st.session_state.last_result = None
        st.session_state.last_image = None
        st.rerun()
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Prediction History",
            "Model Comparison",
            "About Model"
        ],
        label_visibility="visible",
    )

    st.divider()
    st.markdown("### Model information")
    st.write("**Architecture:** ResNet18")
    st.write("**Classes:** 4")
    st.write("**Input:** MRI image")
    st.write("**Image size:** 224 × 224")

    st.divider()
    st.caption("Educational project • Not for clinical diagnosis")

# ---------------- HELPERS ----------------
def metric_card(label, value, detail):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="muted">{detail}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def reset_current_result():
    st.session_state.last_result = None
    st.session_state.last_image = None


# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">AI-POWERED IMAGE CLASSIFICATION</div>
        <div class="hero-title">Brain MRI Analysis Studio</div>
        <div class="hero-subtitle">
            Upload an MRI image, run the trained model, and explore
            its predicted class and class scores in one workspace.
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Model", "ResNet18", "Fine-tuned CNN")

    with c2:
        metric_card("Categories", "04", "Classification classes")

    with c3:
        metric_card("Test accuracy", "95.06%", "On your current 1,600-image test set")

    with c4:
        metric_card("Images analyzed", str(len(st.session_state.history)),
                    "This session only")

    st.write("")

    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">01 · MRI Image</div>
            <div class="muted">Choose an image to preview before analysis.</div>
        </div>
        """, unsafe_allow_html=True)

        
        uploaded_files = st.file_uploader(
            "Upload MRI images",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            help="Upload one or more MRI images.",
            key="mri_upload",
        )

        if uploaded_files:
            st.caption(f"{len(uploaded_files)} image(s) selected")

            # Preview all selected images
            preview_cols = st.columns(min(len(uploaded_files), 3))

            for index, uploaded in enumerate(uploaded_files):
                try:
                    image = Image.open(uploaded).convert("RGB")
                    with preview_cols[index % len(preview_cols)]:
                        st.image(
                            image,
                            caption=uploaded.name,
                            use_container_width=True,
                        )
                except Exception as error:
                    st.error(f"Could not open {uploaded.name}: {error}")

            if st.button(
                "✦ Analyze All MRI Images",
                type="primary",
                use_container_width=True,
            ):
                batch_results = []
                progress = st.progress(0)

                for index, uploaded in enumerate(uploaded_files):
                    temp_path = None

                    try:
                        image = Image.open(uploaded).convert("RGB")

                        with tempfile.NamedTemporaryFile(
                            suffix=".jpg", delete=False
                        ) as temp:
                            temp_path = Path(temp.name)

                        image.save(temp_path, format="JPEG")

                        
                        with st.spinner(
                            f"Analyzing with ResNet18: {uploaded.name}"
                        ):
                            result = predict_image(temp_path)

                        item = {
                            "image": uploaded.name,
                            "predicted_class": result["predicted_class"],
                            "confidence": result["confidence"],
                            "class_probabilities": result[
                                "class_probabilities"
                            ],
                        }

                        batch_results.append(item)

                        st.session_state.history.insert(0, {
                            "time": datetime.now().strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                            **item,
                        })

                    except Exception as error:
                        st.error(
                            f"Prediction failed for {uploaded.name}: {error}"
                        )

                    finally:
                        if temp_path is not None:
                            try:
                                temp_path.unlink(missing_ok=True)
                            except OSError:
                                pass

                    progress.progress((index + 1) / len(uploaded_files))

                st.session_state.batch_results = batch_results

                if batch_results:
                    latest = batch_results[-1]
                    st.session_state.last_result = {
                        "predicted_class": latest["predicted_class"],
                        "confidence": latest["confidence"],
                        "class_probabilities": latest["class_probabilities"],
                    }
                    st.session_state.last_image = latest["image"]

                    st.success(
                        f"Completed analysis for {len(batch_results)} image(s)."
                    )
                    st.rerun()

        else:
            st.info("Upload one or more MRI images to begin.")


    with right:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">02 · Analysis Results</div>
            <div class="muted">Your latest model prediction appears here.</div>
        </div>
        """, unsafe_allow_html=True)

        result = st.session_state.last_result
        
        batch_results = st.session_state.get("batch_results", [])

        if batch_results:
            st.markdown("#### Results for all uploaded images")

            results_df = pd.DataFrame([
                {
                    "Image": item["image"],
                    "Predicted class": item["predicted_class"],
                    "Model score (%)": round(
                        float(item["confidence"]), 2
                    ),
                }
                for item in batch_results
            ])

            st.dataframe(
                results_df,
                use_container_width=True,
                hide_index=True,
            )

            st.download_button(
                "Download results (CSV)",
                data=results_df.to_csv(index=False).encode("utf-8"),
                file_name="neuroscan_results.csv",
                mime="text/csv",
                use_container_width=True,
            )


        if result is None:
            st.markdown("""
            <div class="panel" style="text-align:center; padding:48px 20px;">
                <div style="font-size:48px;">⌁</div>
                <div class="panel-title">Awaiting MRI image</div>
                <div class="muted">
                    Upload an image and select Analyze MRI to view results.
                </div>
            </div>
            """, unsafe_allow_html=True)

        else:
            
            batch_results = st.session_state.get("batch_results", [])

            if not batch_results:
                batch_results = [{
                    "image": st.session_state.last_image or "MRI image",
                    "predicted_class": result["predicted_class"],
                    "confidence": result["confidence"],
                    "class_probabilities": result["class_probabilities"],
                }]


 
        st.markdown("### ResNet18 Predictions & Class Scores")

        for item in batch_results:

            predicted = item["predicted_class"]
            score = float(item["confidence"])
            probabilities = item["class_probabilities"]

            st.markdown(f"#### MRI Image: {item['image']}")

            st.success(
                f"Prediction: {predicted.replace('_', ' ').title()}"
            )

            st.metric("ResNet18 Confidence", f"{score:.2f}%")

            st.markdown("**Class score distribution**")

            for class_name, class_score in probabilities.items():

                value = max(0.0, min(100.0, float(class_score)))

                st.write(
                    f"{class_name.replace('_', ' ').title()}: {value:.2f}%"
                )

                st.progress(value / 100)

            st.divider()


            # Keep the existing educational information and report code working.
            
            predicted_class = result["predicted_class"]
            confidence = float(result["confidence"])



            # General educational information, not an individual diagnosis.
            tumor_information = {
                "glioma": {
                    "title": "Glioma",
                    "description": "A group of tumors that arise from glial cells in the brain or spinal cord. The behavior and treatment depend on the specific type and grade.",
                    "symptoms": "Possible symptoms include persistent or worsening headache, seizures, nausea or vomiting, weakness, changes in speech or vision, and balance or memory difficulties.",
                },
                "meningioma": {
                    "title": "Meningioma",
                    "description": "A tumor that develops from the membranes surrounding the brain and spinal cord. Many grow slowly, and some cause no symptoms; behavior varies by type and location.",
                    "symptoms": "Possible symptoms include headache, seizures, changes in vision or hearing, weakness or numbness, and problems with balance. Symptoms depend on the tumor's location and size.",
                },
                "pituitary": {
                    "title": "Pituitary-region tumor category",
                    "description": "This model label represents images in the dataset's pituitary category. It cannot confirm the exact tumor type, hormone activity, or clinical diagnosis.",
                    "symptoms": "Depending on the cause, possible symptoms may include headaches, changes in peripheral vision, menstrual or fertility changes, unusual milk production, or changes in growth, energy, or other hormone-related functions.",
                },
                "notumor": {
                    "title": "No-tumor dataset category",
                    "description": "The model classified this image as the dataset's no-tumor class. This does not prove that the scan is normal or rule out disease.",
                    "symptoms": "No tumor-related symptoms can be inferred from this model label. If symptoms or concerns exist, a qualified clinician should review the scan and clinical history.",
                },
            }
            info = tumor_information.get(predicted_class.lower(), {
                "title": predicted_class.replace("_", " ").title(),
                "description": "No additional educational information is configured for this class.",
                "symptoms": "Symptoms cannot be determined from this model output.",
            })

            
            st.markdown("### About predicted category")

            batch_results = st.session_state.get("batch_results", [])

            if batch_results:
                for item in batch_results:
                    predicted_class_item = item["predicted_class"]

                    info_item = tumor_information.get(
                        predicted_class_item.lower(),
                        {
                            "title": predicted_class_item.replace(
                                "_", " "
                            ).title(),
                            "description": (
                                "No additional educational information "
                                "is configured for this class."
                            ),
                            "symptoms": (
                                "Symptoms cannot be determined from "
                                "this model output."
                            ),
                        },
                    )

                    with st.expander(
                        
                        f"{item['image']} — {info_item['title']}",
                        expanded=True,
                    ):
                        st.markdown(
                            f"""
                            <div style="
                                background-color: #162640;
                                color: #ffffff;
                                padding: 12px;
                                border-radius: 8px;
                                border: 1px solid #26D3BE;
                                margin-bottom: 12px;
                            ">
                                <strong style="color: #26D3BE;">Image filename</strong><br>
                                <span style="color: #FFFFFF; font-size: 16px;">
                                    {item['image']}
                                </span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        st.write("**Predicted category:**",
                                 info_item["title"])
                        st.write("**Model score:**",
                                 f"{float(item['confidence']):.2f}%")
                        st.write("**Description:**",
                                 info_item["description"])
                        st.write("**Possible symptoms (not guaranteed):**")
                        st.write(info_item["symptoms"])
            else:
                st.info("Analyze images to see their category descriptions.")

            st.info(
                "These descriptions are general educational information, "
                "not a diagnosis. Model predictions cannot confirm or rule "
                "out a brain tumor. Consult a qualified medical professional."
            )

        

            
            # Prepare a report for every analyzed image
            report_items = st.session_state.get("batch_results", [])

            if not report_items and result is not None:
                report_items = [{
                    "image": st.session_state.last_image or "MRI image",
                    "predicted_class": result["predicted_class"],
                    "confidence": result["confidence"],
                    "class_probabilities": result["class_probabilities"],
                }]

            reports = [
                {
                    "image": item["image"],
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "predicted_class": item["predicted_class"],
                    "model_confidence_percent": float(item["confidence"]),
                    "class_scores_percent": item["class_probabilities"],
                    "notice": (
                        "Educational classification only; "
                        "not a medical diagnosis."
                    ),
                }
                for item in report_items
            ]

            # Download all image reports as JSON
            st.download_button(
                "⬇ Download All Reports (JSON)",
                data=json.dumps(reports, indent=2),
                file_name="NeuroScan_All_MRI_Reports.json",
                mime="application/json",
                use_container_width=True,
            )

            # Build a text report for every image
            report_text = [
                "NEUROSCAN AI",
                "BRAIN MRI IMAGE CLASSIFICATION REPORT",
                "=" * 45,
                f"Report date: {datetime.now().strftime('%d-%m-%Y')}",
                f"Total images analyzed: {len(report_items)}",
                "",
            ]

            for index, item in enumerate(report_items, start=1):
                report_text.extend([
                    "-" * 45,
                    f"IMAGE {index}: {item['image']}",
                    "-" * 45,
                    f"Predicted category: "
                    f"{item['predicted_class'].replace('_', ' ').title()}",
                    f"Model score: {float(item['confidence']):.2f}%",
                    "",
                    "CLASS SCORES:",
                ])

                for class_name, score in item["class_probabilities"].items():
                    report_text.append(
                        f"{class_name.replace('_', ' ').title()}: "
                        f"{float(score):.2f}%"
                    )

                report_text.append("")

            report_text.extend([
                "=" * 45,
                "DISCLAIMER",
                "This is an educational AI classification report, not a "
                "medical diagnosis. Model confidence is not a clinically "
                "validated probability. Consult a qualified medical "
                "professional for interpretation of MRI images.",
                "",
                "Generated by NeuroScan AI",
            ])

            st.download_button(
                "📄 Download All Reports (TXT)",
                data="\n".join(report_text),
                file_name="NeuroScan_MRI_Reports.txt",
                mime="text/plain",
                use_container_width=True,
            )


            
            report_text = f"""
NEUROSCAN AI
BRAIN MRI IMAGE CLASSIFICATION REPORT
======================================

Image filename: {st.session_state.last_image}
Report date: {datetime.now().strftime("%d-%m-%Y")}
Report time: {datetime.now().strftime("%I:%M:%S %p")}

MODEL INFORMATION
-----------------
Architecture: ResNet18 (fine-tuned)
Input size: 224 x 224 pixels

ANALYSIS RESULTS
----------------
Predicted category: {predicted_class.replace("_", " ").title()}
Model confidence: {confidence:.2f}%

CLASS SCORES
------------
"""

            for class_name, score in result["class_probabilities"].items():
                report_text += (
                    f"{class_name.replace('_', ' ').title()}: "
                    f"{float(score):.2f}%\n"
                )

            report_text += """
DISCLAIMER
----------
This is an educational AI classification report, not a medical
diagnosis or a radiologist's report. Model confidence is not a
clinically validated probability. Please consult a qualified
medical professional for interpretation of MRI images.

Generated by NeuroScan AI
"""


            if st.button("↻  Clear current result", use_container_width=True):
                def reset_current_result():
                    st.session_state.last_result = None
                    st.session_state.last_image = None
                    st.session_state.batch_results = []
                st.rerun()

    st.divider()

    st.markdown("### Supported categories")

    class_columns = st.columns(4)
    descriptions = {
        "glioma": "A tumor category in the training dataset.",
        "meningioma": "A tumor category in the training dataset.",
        "notumor": "The dataset's no-tumor category.",
        "pituitary": "A tumor category in the training dataset.",
    }

    for column, class_name in zip(class_columns, CLASS_NAMES):
        with column:
            st.markdown(f"""
            <div class="panel">
                <div style="color:#54e4e2;font-size:13px;">MRI CLASS</div>
                <div class="panel-title">
                    {class_name.replace("_", " ").title()}
                </div>
                <div class="muted">{descriptions.get(class_name, "Model class.")}</div>
            </div>
            """, unsafe_allow_html=True)

    st.warning(
        "Important: This educational model is not validated for clinical use. "
        "Predictions and confidence scores must not be used to diagnose, "
        "exclude, or treat a brain tumor. Consult a qualified medical professional."
    )

# ---------------- HISTORY ----------------
elif page == "Prediction History":

    st.markdown("## Prediction History")
    st.caption("Predictions made during the current Streamlit session.")

    history = st.session_state.history

    if not history:
        st.info("No predictions yet. Visit Dashboard to analyze an MRI image.")
    else:
        df = pd.DataFrame([
            {
                "Time": item["time"],
                "Image": item["image"],
                "Predicted class": item["predicted_class"],
                "Model score (%)": item["confidence"],
            }
            for item in history
        ])

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇ Download history as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="prediction_history.csv",
            mime="text/csv",
        )

        st.download_button(
            "⬇ Download full history as JSON",
            data=json.dumps(history, indent=2),
            file_name="prediction_history.json",
            mime="application/json",
        )

        if st.button("Clear prediction history"):
            st.session_state.history = []
            st.rerun()

# ---------------- MODEL COMPARISON ----------------
elif page == "Model Comparison":

    st.markdown("## Model Comparison")
    st.caption(
        "Upload MRI images to compare ResNet18 and Custom CNN."
    )

    uploaded_comparison = st.file_uploader(
        "Upload MRI images for comparison",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="comparison_upload",
    )

    if uploaded_comparison:
        st.write(f"{len(uploaded_comparison)} image(s) selected.")

        if st.button(
            "Compare Both Models",
            type="primary",
            use_container_width=True,
            key="compare_models",
        ):

            comparison_results = []

            for uploaded in uploaded_comparison:
                temp_path = None

                try:
                    image = Image.open(uploaded).convert("RGB")

                    with tempfile.NamedTemporaryFile(
                        suffix=".jpg", delete=False
                    ) as temp:
                        temp_path = Path(temp.name)

                    image.save(temp_path, format="JPEG")

                    with st.spinner(
                        f"Comparing models: {uploaded.name}"
                    ):
                        resnet = predict_image(temp_path)
                        cnn = predict_image_v2(temp_path)

                    comparison_results.append({
                        "image": uploaded.name,
                        "resnet": resnet,
                        "cnn": cnn,
                    })

                except Exception as error:
                    st.error(
                        f"Comparison failed for {uploaded.name}: {error}"
                    )

                finally:
                    if temp_path is not None:
                        temp_path.unlink(missing_ok=True)

            st.session_state.comparison_results = comparison_results

    # Display comparison results
    comparison_results = st.session_state.get(
        "comparison_results", []
    )

    for item in comparison_results:

        st.divider()
        st.markdown(f"### MRI: {item['image']}")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### ResNet18")

            st.success(
                item["resnet"]["predicted_class"].replace(
                    "_", " "
                ).title()
            )

            st.metric(
                "Confidence",
                f"{item['resnet']['confidence']:.2f}%"
            )

            st.markdown("**Class probabilities**")

            for name, score in item["resnet"][
                "class_probabilities"
            ].items():
                st.write(f"{name.title()}: {score:.2f}%")
                st.progress(float(score) / 100)

        with col2:
            st.markdown("#### Custom CNN")

            st.info(
                item["cnn"]["predicted_class"].replace(
                    "_", " "
                ).title()
            )

            st.metric(
                "Confidence",
                f"{item['cnn']['confidence']:.2f}%"
            )

            st.markdown("**Class probabilities**")

            for name, score in item["cnn"][
                "class_probabilities"
            ].items():
                st.write(f"{name.title()}: {score:.2f}%")
                st.progress(float(score) / 100)

        if (
            item["resnet"]["predicted_class"]
            == item["cnn"]["predicted_class"]
        ):
            st.success("Both models agree on the predicted category.")
        else:
            st.warning("The models predicted different categories.")
                # X-Y Line Graph: Compare class confidence
        st.markdown("#### Confidence Comparison Graph")

        graph_df = pd.DataFrame({
            "Tumor Class": list(
                item["resnet"]["class_probabilities"].keys()
            ),
            "ResNet18": list(
                item["resnet"]["class_probabilities"].values()
            ),
            "Custom CNN V2": list(
                item["cnn"]["class_probabilities"].values()
            ),
        })

        fig = px.line(
            graph_df,
            x="Tumor Class",
            y=["ResNet18", "Custom CNN V2"],
            markers=True,
            color_discrete_map={
                "ResNet18": "#00E5FF",
                "Custom CNN V2": "#FF4B91"
            },
            labels={
                "value": "Confidence (%)",
                "variable": "Model",
                "Tumor Class": "Tumor Class"
            },
            title="ResNet18 vs Custom CNN V2"
        )

        fig.update_layout(
            template="plotly_dark",
            height=450,
            yaxis=dict(
                title="Confidence (%)",
                range=[0, 105]
            ),
            xaxis_title="Tumor Class",
            legend_title="Models"
        )

        st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Individual-image confidence is not the same as test-set accuracy. "
        "Educational use only; not a medical diagnosis."
    )


    st.markdown("""
    <div class="hero">
        <div class="eyebrow">MODEL PERFORMANCE ANALYTICS</div>
        <div class="hero-title">ResNet18 vs Custom CNN </div>
        <div class="hero-subtitle">
            Comparison of two trained models on the same
            1,600-image brain MRI test dataset.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Model accuracy
    col1, col2 = st.columns(2)

    with col1:
        metric_card("ResNet18 Test Accuracy", "95.06%", "1,521 / 1,600 correct")

    with col2:
        metric_card("Custom CNN Test Accuracy", "83.19%", "1,331 / 1,600 correct")

    st.markdown("### Accuracy Comparison")

    accuracy_df = pd.DataFrame({
        "Model": ["ResNet18", "Custom CNN"],
        "Test Accuracy (%)": [95.06, 83.19]
    })

    fig = px.bar(
        accuracy_df,
        x="Model",
        y="Test Accuracy (%)",
        color="Model",
        color_discrete_map={
            "ResNet18": "#00E5FF",
            "Custom CNN": "#FF4B91"
        },
        category_orders={
            "Model": ["ResNet18", "Custom CNN"]
        },
        text="Test Accuracy (%)"
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        template="plotly_dark",
        yaxis=dict(title="Test Accuracy (%)", range=[0, 105]),
        xaxis_title="Model",
        showlegend=False,
        height=420
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("ResNet18 achieved 11.87 percentage points higher test accuracy.")

    # Performance metrics
    st.markdown("### Evaluation Metrics Comparison")

    metrics_df = pd.DataFrame({
        "Metric": ["Precision", "Recall", "F1-score"],
        "ResNet18 (%)": [95.44, 95.06, 94.97],
        "Custom CNN V2 (%)": [84.14, 83.19, 82.52]
    })

    st.dataframe(
        metrics_df,
        use_container_width=True,
        hide_index=True
    )

    # Class-wise F1 scores
    st.markdown("### Class-wise F1-score Comparison")

    class_df = pd.DataFrame({
        "Tumor Class": ["Glioma", "Meningioma", "No Tumor", "Pituitary"],
        "ResNet18 (%)": [90.00, 94.00, 97.00, 99.00],
        "Custom CNN V2 (%)": [76.42, 74.35, 88.91, 90.40]
    })

    fig = px.bar(
        class_df,
        x="Tumor Class",
        y=["ResNet18 (%)", "Custom CNN V2 (%)"],
        barmode="group",
        color_discrete_map={
            "ResNet18 (%)": "#00E5FF",
            "Custom CNN V2 (%)": "#FF4B91"
        },
        labels={
            "value": "F1-score (%)",
            "variable": "Model"
        },
        title="Class-wise F1-score Comparison"
    )

    fig.update_layout(
        template="plotly_dark",
        height=420,
        yaxis=dict(title="F1-score (%)", range=[0, 105]),
        xaxis_title="Tumor Class"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Confusion matrices
    st.markdown("### Confusion Matrix Comparison")

    class_names = ["Glioma", "Meningioma", "No Tumor", "Pituitary"]

    resnet_cm = [
        [328, 45, 27, 0],
        [1, 395, 1, 3],
        [0, 0, 400, 0],
        [0, 2, 0, 398]
    ]

    cnn_v2_cm = [
        [256, 78, 13, 53],
        [13, 287, 51, 49],
        [1, 2, 397, 0],
        [0, 8, 1, 391]
    ]

    cm_col1, cm_col2 = st.columns(2)

    with cm_col1:
        st.markdown("#### ResNet18")
        st.dataframe(
            pd.DataFrame(
                resnet_cm,
                index=class_names,
                columns=class_names
            ),
            use_container_width=True
        )

    with cm_col2:
        st.markdown("#### Custom CNN ")
        st.dataframe(
            pd.DataFrame(
                cnn_v2_cm,
                index=class_names,
                columns=class_names
            ),
            use_container_width=True
        )

    st.markdown("### Final Model Selection")

    st.success(
        "ResNet18 achieved the higher test accuracy (95.06%) "
        "and is the recommended model based on these evaluation results."
    )

    st.caption(
        "Educational project comparison only. Dataset performance "
        "does not establish clinical diagnostic reliability."
    )

# ---------------- MODEL INFORMATION ----------------
elif page == "About Model":

    st.markdown("## About the Model")
    st.markdown("""
    <div class="panel">
        <div class="panel-title">ResNet18 · Fine-tuned classifier</div>
        <p class="muted">
            This project uses a ResNet18 convolutional neural network
            fine-tuned to classify MRI images into four dataset categories.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Model details")

    details = {
        "Architecture": "ResNet18",
        "Input image size": "224 × 224 pixels",
        "Number of classes": len(CLASS_NAMES),
        "Preprocessing": "RGB, resize, ImageNet normalization",
        "Inference framework": "PyTorch",
        "Interface": "Streamlit",
        "API": "FastAPI (separate backend)",
    }

    st.table(pd.DataFrame(
        list(details.items()),
        columns=["Property", "Value"],
    ))

    st.markdown("### Evaluation results")

    st.info(
        "The model achieved 95.06% accuracy on the current test set "
        "(1,521 correct out of 1,600 images)."
    )

    st.markdown("""
    **Limitations**
    - Dataset accuracy does not guarantee correct predictions on new hospitals,
      scanners, or patient populations.
    - Confidence scores are not necessarily calibrated probabilities.
    - The model classifies images; it does not segment or locate a tumor.
    - Independent patient-level evaluation and clinical validation are needed
      before any medical use.
    """)

    st.markdown("### Classes")
    for class_name in CLASS_NAMES:
        st.write(f"• {class_name.replace('_', ' ').title()}")

# ---------------- FOOTER ----------------
st.divider()
st.caption(
    "NEUROSCAN AI  ·  MLOps Project  ·  "
)
=======

from pathlib import Path
from datetime import datetime
import json
import tempfile
import sqlite3
import hashlib
import secrets
import hmac

import streamlit as st
import pandas as pd
import plotly.express as px
from PIL import Image
from src.predict import (
    predict_image,
    predict_image_v2,
    CLASS_NAMES
)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="NeuroScan AI | Brain MRI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "last_image" not in st.session_state:
    st.session_state.last_image = None

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* Theme colors */
:root {
    --bg: #080d19;
    --panel: #101a2d;
    --panel2: #14213a;
    --border: #263753;
    --cyan: #54e4e2;
    --blue: #7b9cff;
    --muted: #9babc4;
}

/* Main application and typography */
.stApp,
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse at 5% 0%, #122343 0%, transparent 38%),
        #080d19 !important;
    color: #f1f5f9;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #f2f6ff !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: #0b1323;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: #e5edff;
}

hr {
    border-color: #263753;
}

footer,
#MainMenu {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: #080d19 !important;
}

[data-testid="stToolbar"],
[data-testid="stDecoration"] {
    background: transparent !important;
}

/* Hero, panels and metric cards */
.hero {
    background: linear-gradient(115deg, #142c49, #122039 60%, #132c3d);
    border: 1px solid #29435d;
    border-radius: 22px;
    padding: 28px 30px;
    margin-bottom: 24px;
}

.eyebrow {
    color: var(--cyan);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(26px, 4vw, 38px);
    font-weight: 700;
    margin: 8px 0;
    color: white;
}

.hero-subtitle {
    color: #b5c5dc;
    font-size: 15px;
    line-height: 1.7;
}

.panel {
    background: linear-gradient(145deg, #111d32, #0d1728);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 22px;
    margin-bottom: 18px;
}

.panel-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 19px;
    font-weight: 600;
    margin-bottom: 5px;
}

.muted {
    color: var(--muted);
    font-size: 13px;
}

.metric-card {
    background: linear-gradient(145deg, #14243c, #101a2b);
    border: 1px solid #2b405e;
    border-radius: 16px;
    padding: 18px;
    min-height: 118px;
}

.metric-label {
    color: #a7b8d0;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: #f5f8ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 700;
    margin-top: 8px;
}

.prediction-result {
    background: linear-gradient(120deg, #123d40, #112c39);
    border: 1px solid #286365;
    border-radius: 16px;
    padding: 20px;
    margin: 12px 0;
}

.prediction-name {
    color: #8af4e8;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 700;
}

/* General buttons */
.stButton > button {
    background: linear-gradient(90deg, #ef4444, #06b6d4) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 46px;
    transition: 0.2s ease;
}

.stButton > button p {
    color: #ffffff !important;
}

.stButton > button:hover {
    filter: brightness(1.12);
    border: 1px solid #67e8f9 !important;
}

/* Form submit buttons */
.stApp [data-testid="stFormSubmitButton"] button,
.stApp [data-testid="stFormSubmitButton"] button:hover,
.stApp [data-testid="stFormSubmitButton"] button:focus {
    background: #142b49 !important;
    background-color: #142b49 !important;
    color: #ffffff !important;
    border: 1px solid #2b527b !important;
    border-radius: 10px !important;
    opacity: 1 !important;
    box-shadow: none !important;
}

.stApp [data-testid="stFormSubmitButton"] button *,
.stApp [data-testid="stFormSubmitButton"] button p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}

.stApp [data-testid="stFormSubmitButton"] button:hover {
    background: #1b3b60 !important;
    border-color: #22d3ee !important;
}

/* Text and password inputs */
.stTextInput input,
.stTextInput input:focus,
.stTextInput input:hover,
.stPasswordInput input {
    background-color: #111c30 !important;
    color: #ffffff !important;
    border: 1px solid #34445f !important;
    border-radius: 10px !important;
    caret-color: #22d3ee !important;
}

.stTextInput label,
.stTextInput label p,
.stTabs [data-baseweb="tab"] p {
    color: #e2e8f0 !important;
}

.stTextInput input::placeholder {
    color: #94a3b8 !important;
    opacity: 1 !important;
}

/* MRI uploader and uploaded file rows */
[data-testid="stFileUploader"] {
    background: #111e32;
    border-radius: 13px;
    padding: 12px;
}

.stApp [data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    background-color: #101d31 !important;
    border: 1px dashed #22d3ee !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color: #f2f6ff !important;
}

.stApp [data-testid="stFileUploader"] button {
    background-color: #142b49 !important;
    color: #ffffff !important;
    border: 1px solid #2b527b !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background: #54e4e2 !important;
    color: #08111e !important;
    border: none !important;
}

.stApp [data-testid="stFileUploader"] button:hover {
    background-color: #1b3b60 !important;
    border-color: #22d3ee !important;
}

[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span {
    color: #cbd8ed !important;
}

.stApp [data-testid="stFileUploaderFile"],
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"],
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] > div {
    background-color: #142b49 !important;
    color: #f1f5f9 !important;
    border: 1px solid #2b527b !important;
    border-radius: 10px !important;
}

.stApp [data-testid="stFileUploaderFile"] *,
.stApp [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] * {
    color: #f1f5f9 !important;
    -webkit-text-fill-color: #f1f5f9 !important;
    opacity: 1 !important;
}

.stApp [data-testid="stFileUploaderFile"] svg,
.stApp [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] svg {
    color: #54e4e2 !important;
    fill: #54e4e2 !important;
}

/* Streamlit metric widgets */
[data-testid="stMetric"] {
    background: #14213a !important;
    border: 1px solid #304766 !important;
    padding: 15px;
    border-radius: 13px;
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] label *,
[data-testid="stMetric"] [data-testid="stMetricLabel"],
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #f2f6ff !important;
}

/* Download buttons */
[data-testid="stDownloadButton"] button {
    background: #14213a !important;
    color: #54e4e2 !important;
    border: 1px solid #54e4e2 !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
}

[data-testid="stDownloadButton"] button p {
    color: #54e4e2 !important;
}

[data-testid="stDownloadButton"] button:hover {
    background: #203451 !important;
}

/* Alerts, captions and expanders */
[data-testid="stAlert"] {
    background: #14213a !important;
    color: #f2f6ff !important;
    border: 1px solid #304766 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #f2f6ff !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #b8c9e1 !important;
}

[data-testid="stExpander"] {
    background: #101a2d !important;
    border: 1px solid #304766 !important;
    border-radius: 12px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
    color: #f2f6ff !important;
    -webkit-text-fill-color: #f2f6ff !important;
    opacity: 1 !important;
}

[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: #101a2d !important;
    color: #f2f6ff !important;
}

/* Data tables */
[data-testid="stDataFrame"],
[data-testid="stDataEditor"],
[data-testid="stTable"] {
    background: #101a2d !important;
    color: #f2f6ff !important;
    border: 1px solid #263753 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

[data-testid="stDataFrame"] *,
[data-testid="stTable"] * {
    color: #f2f6ff !important;
}

[data-testid="stDataFrame"] button {
    background: #142b49 !important;
    color: #f2f6ff !important;
    border-color: #304766 !important;
}

/* Chart containers */
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"],
[data-testid="stPyplotChart"],
[data-testid="stAltairChart"],
[data-testid="stPlotlyChart"] {
    background: #101a2d !important;
    border: 1px solid #263753 !important;
    border-radius: 14px !important;
    padding: 10px !important;
}

[data-testid="stVegaLiteChart"] canvas,
[data-testid="stVegaLiteChart"] svg,
[data-testid="stArrowVegaLiteChart"] canvas,
[data-testid="stArrowVegaLiteChart"] svg {
    background: transparent !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIMPLE MULTI-USER AUTHENTICATION ----------------
# Demo-ready local authentication. For a public production deployment,
# use a managed auth provider and persistent database.
AUTH_DB = Path(__file__).parent / "users.db"


def init_auth_db():
    with sqlite3.connect(AUTH_DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def hash_password(password, salt_hex=None):
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000)
    return salt.hex(), digest.hex()


def create_user(username, password):
    salt, password_hash = hash_password(password)
    try:
        with sqlite3.connect(AUTH_DB) as conn:
            conn.execute(
                "INSERT INTO users (username, salt, password_hash, created_at) VALUES (?, ?, ?, ?)",
                (username, salt, password_hash, datetime.now().isoformat(timespec="seconds")),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def verify_user(username, password):
    with sqlite3.connect(AUTH_DB) as conn:
        row = conn.execute(
            "SELECT salt, password_hash FROM users WHERE username = ?", (username,)
        ).fetchone()
    if not row:
        return False
    _, attempted_hash = hash_password(password, row[0])
    return hmac.compare_digest(attempted_hash, row[1])


init_auth_db()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = ""

if not st.session_state.authenticated:
    st.markdown("""
    <div class="hero">
        <div class="eyebrow">SECURE WORKSPACE</div>
        <div class="hero-title">🧠 NeuroScan AI</div>
        <div class="hero-subtitle">Sign in or create an account to access the Brain MRI Analysis Studio.</div>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])

    with login_tab:
        with st.form("login_form"):
            login_username = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submit = st.form_submit_button("Sign in", use_container_width=True)
        if login_submit:
            username = login_username.strip()
            if verify_user(username, login_password):
                st.session_state.authenticated = True
                st.session_state.username = username
                st.session_state.history = []
                st.session_state.last_result = None
                st.session_state.last_image = None
                st.rerun()
            else:
                st.error("Incorrect username or password.")

    with signup_tab:
        with st.form("signup_form"):
            new_username = st.text_input("Choose a username", key="signup_username")
            new_password = st.text_input("Create password (at least 8 characters)", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm password", type="password", key="signup_confirm")
            signup_submit = st.form_submit_button("Create account", use_container_width=True)
        if signup_submit:
            username = new_username.strip()
            if len(username) < 3:
                st.error("Username must contain at least 3 characters.")
            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif create_user(username, new_password):
                st.success("Account created. You can now sign in.")
            else:
                st.error("That username already exists. Please choose another.")

    st.caption("Educational project only. Do not upload identifiable patient records or use results for medical decisions.")
    st.stop()

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🧠 NeuroScan AI")
    st.caption("BRAIN MRI INTELLIGENCE")
    st.write(f"Signed in as **{st.session_state.username}**")
    if st.button("Sign out", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.username = ""
        st.session_state.history = []
        st.session_state.last_result = None
        st.session_state.last_image = None
        st.rerun()
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Prediction History",
            "Model Comparison",
            "About Model"
        ],
        label_visibility="visible",
    )

    st.divider()
    st.markdown("### Model information")
    st.write("**Architecture:** ResNet18")
    st.write("**Classes:** 4")
    st.write("**Input:** MRI image")
    st.write("**Image size:** 224 × 224")

    st.divider()
    st.caption("Educational project • Not for clinical diagnosis")

# ---------------- HELPERS ----------------
def metric_card(label, value, detail):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="muted">{detail}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def reset_current_result():
    st.session_state.last_result = None
    st.session_state.last_image = None


# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">AI-POWERED IMAGE CLASSIFICATION</div>
        <div class="hero-title">Brain MRI Analysis Studio</div>
        <div class="hero-subtitle">
            Upload an MRI image, run the trained model, and explore
            its predicted class and class scores in one workspace.
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Model", "ResNet18", "Fine-tuned CNN")

    with c2:
        metric_card("Categories", "04", "Classification classes")

    with c3:
        metric_card("Test accuracy", "95.06%", "On your current 1,600-image test set")

    with c4:
        metric_card("Images analyzed", str(len(st.session_state.history)),
                    "This session only")

    st.write("")

    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">01 · MRI Image</div>
            <div class="muted">Choose an image to preview before analysis.</div>
        </div>
        """, unsafe_allow_html=True)

        
        uploaded_files = st.file_uploader(
            "Upload MRI images",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            help="Upload one or more MRI images.",
            key="mri_upload",
        )

        if uploaded_files:
            st.caption(f"{len(uploaded_files)} image(s) selected")

            # Preview all selected images
            preview_cols = st.columns(min(len(uploaded_files), 3))

            for index, uploaded in enumerate(uploaded_files):
                try:
                    image = Image.open(uploaded).convert("RGB")
                    with preview_cols[index % len(preview_cols)]:
                        st.image(
                            image,
                            caption=uploaded.name,
                            use_container_width=True,
                        )
                except Exception as error:
                    st.error(f"Could not open {uploaded.name}: {error}")

            if st.button(
                "✦ Analyze All MRI Images",
                type="primary",
                use_container_width=True,
            ):
                batch_results = []
                progress = st.progress(0)

                for index, uploaded in enumerate(uploaded_files):
                    temp_path = None

                    try:
                        image = Image.open(uploaded).convert("RGB")

                        with tempfile.NamedTemporaryFile(
                            suffix=".jpg", delete=False
                        ) as temp:
                            temp_path = Path(temp.name)

                        image.save(temp_path, format="JPEG")

                        
                        with st.spinner(
                            f"Analyzing with ResNet18: {uploaded.name}"
                        ):
                            result = predict_image(temp_path)

                        item = {
                            "image": uploaded.name,
                            "predicted_class": result["predicted_class"],
                            "confidence": result["confidence"],
                            "class_probabilities": result[
                                "class_probabilities"
                            ],
                        }

                        batch_results.append(item)

                        st.session_state.history.insert(0, {
                            "time": datetime.now().strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                            **item,
                        })

                    except Exception as error:
                        st.error(
                            f"Prediction failed for {uploaded.name}: {error}"
                        )

                    finally:
                        if temp_path is not None:
                            try:
                                temp_path.unlink(missing_ok=True)
                            except OSError:
                                pass

                    progress.progress((index + 1) / len(uploaded_files))

                st.session_state.batch_results = batch_results

                if batch_results:
                    latest = batch_results[-1]
                    st.session_state.last_result = {
                        "predicted_class": latest["predicted_class"],
                        "confidence": latest["confidence"],
                        "class_probabilities": latest["class_probabilities"],
                    }
                    st.session_state.last_image = latest["image"]

                    st.success(
                        f"Completed analysis for {len(batch_results)} image(s)."
                    )
                    st.rerun()

        else:
            st.info("Upload one or more MRI images to begin.")


    with right:
        st.markdown("""
        <div class="panel">
            <div class="panel-title">02 · Analysis Results</div>
            <div class="muted">Your latest model prediction appears here.</div>
        </div>
        """, unsafe_allow_html=True)

        result = st.session_state.last_result
        
        batch_results = st.session_state.get("batch_results", [])

        if batch_results:
            st.markdown("#### Results for all uploaded images")

            results_df = pd.DataFrame([
                {
                    "Image": item["image"],
                    "Predicted class": item["predicted_class"],
                    "Model score (%)": round(
                        float(item["confidence"]), 2
                    ),
                }
                for item in batch_results
            ])

            st.dataframe(
                results_df,
                use_container_width=True,
                hide_index=True,
            )

            st.download_button(
                "Download results (CSV)",
                data=results_df.to_csv(index=False).encode("utf-8"),
                file_name="neuroscan_results.csv",
                mime="text/csv",
                use_container_width=True,
            )


        if result is None:
            st.markdown("""
            <div class="panel" style="text-align:center; padding:48px 20px;">
                <div style="font-size:48px;">⌁</div>
                <div class="panel-title">Awaiting MRI image</div>
                <div class="muted">
                    Upload an image and select Analyze MRI to view results.
                </div>
            </div>
            """, unsafe_allow_html=True)

        else:
            
            batch_results = st.session_state.get("batch_results", [])

            if not batch_results:
                batch_results = [{
                    "image": st.session_state.last_image or "MRI image",
                    "predicted_class": result["predicted_class"],
                    "confidence": result["confidence"],
                    "class_probabilities": result["class_probabilities"],
                }]


 
        st.markdown("### ResNet18 Predictions & Class Scores")

        for item in batch_results:

            predicted = item["predicted_class"]
            score = float(item["confidence"])
            probabilities = item["class_probabilities"]

            st.markdown(f"#### MRI Image: {item['image']}")

            st.success(
                f"Prediction: {predicted.replace('_', ' ').title()}"
            )

            st.metric("ResNet18 Confidence", f"{score:.2f}%")

            st.markdown("**Class score distribution**")

            for class_name, class_score in probabilities.items():

                value = max(0.0, min(100.0, float(class_score)))

                st.write(
                    f"{class_name.replace('_', ' ').title()}: {value:.2f}%"
                )

                st.progress(value / 100)

            st.divider()


            # Keep the existing educational information and report code working.
            
            predicted_class = result["predicted_class"]
            confidence = float(result["confidence"])



            # General educational information, not an individual diagnosis.
            tumor_information = {
                "glioma": {
                    "title": "Glioma",
                    "description": "A group of tumors that arise from glial cells in the brain or spinal cord. The behavior and treatment depend on the specific type and grade.",
                    "symptoms": "Possible symptoms include persistent or worsening headache, seizures, nausea or vomiting, weakness, changes in speech or vision, and balance or memory difficulties.",
                },
                "meningioma": {
                    "title": "Meningioma",
                    "description": "A tumor that develops from the membranes surrounding the brain and spinal cord. Many grow slowly, and some cause no symptoms; behavior varies by type and location.",
                    "symptoms": "Possible symptoms include headache, seizures, changes in vision or hearing, weakness or numbness, and problems with balance. Symptoms depend on the tumor's location and size.",
                },
                "pituitary": {
                    "title": "Pituitary-region tumor category",
                    "description": "This model label represents images in the dataset's pituitary category. It cannot confirm the exact tumor type, hormone activity, or clinical diagnosis.",
                    "symptoms": "Depending on the cause, possible symptoms may include headaches, changes in peripheral vision, menstrual or fertility changes, unusual milk production, or changes in growth, energy, or other hormone-related functions.",
                },
                "notumor": {
                    "title": "No-tumor dataset category",
                    "description": "The model classified this image as the dataset's no-tumor class. This does not prove that the scan is normal or rule out disease.",
                    "symptoms": "No tumor-related symptoms can be inferred from this model label. If symptoms or concerns exist, a qualified clinician should review the scan and clinical history.",
                },
            }
            info = tumor_information.get(predicted_class.lower(), {
                "title": predicted_class.replace("_", " ").title(),
                "description": "No additional educational information is configured for this class.",
                "symptoms": "Symptoms cannot be determined from this model output.",
            })

            
            st.markdown("### About predicted category")

            batch_results = st.session_state.get("batch_results", [])

            if batch_results:
                for item in batch_results:
                    predicted_class_item = item["predicted_class"]

                    info_item = tumor_information.get(
                        predicted_class_item.lower(),
                        {
                            "title": predicted_class_item.replace(
                                "_", " "
                            ).title(),
                            "description": (
                                "No additional educational information "
                                "is configured for this class."
                            ),
                            "symptoms": (
                                "Symptoms cannot be determined from "
                                "this model output."
                            ),
                        },
                    )

                    with st.expander(
                        
                        f"{item['image']} — {info_item['title']}",
                        expanded=True,
                    ):
                        st.markdown(
                            f"""
                            <div style="
                                background-color: #162640;
                                color: #ffffff;
                                padding: 12px;
                                border-radius: 8px;
                                border: 1px solid #26D3BE;
                                margin-bottom: 12px;
                            ">
                                <strong style="color: #26D3BE;">Image filename</strong><br>
                                <span style="color: #FFFFFF; font-size: 16px;">
                                    {item['image']}
                                </span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        st.write("**Predicted category:**",
                                 info_item["title"])
                        st.write("**Model score:**",
                                 f"{float(item['confidence']):.2f}%")
                        st.write("**Description:**",
                                 info_item["description"])
                        st.write("**Possible symptoms (not guaranteed):**")
                        st.write(info_item["symptoms"])
            else:
                st.info("Analyze images to see their category descriptions.")

            st.info(
                "These descriptions are general educational information, "
                "not a diagnosis. Model predictions cannot confirm or rule "
                "out a brain tumor. Consult a qualified medical professional."
            )

        

            
            # Prepare a report for every analyzed image
            report_items = st.session_state.get("batch_results", [])

            if not report_items and result is not None:
                report_items = [{
                    "image": st.session_state.last_image or "MRI image",
                    "predicted_class": result["predicted_class"],
                    "confidence": result["confidence"],
                    "class_probabilities": result["class_probabilities"],
                }]

            reports = [
                {
                    "image": item["image"],
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "predicted_class": item["predicted_class"],
                    "model_confidence_percent": float(item["confidence"]),
                    "class_scores_percent": item["class_probabilities"],
                    "notice": (
                        "Educational classification only; "
                        "not a medical diagnosis."
                    ),
                }
                for item in report_items
            ]

            # Download all image reports as JSON
            st.download_button(
                "⬇ Download All Reports (JSON)",
                data=json.dumps(reports, indent=2),
                file_name="NeuroScan_All_MRI_Reports.json",
                mime="application/json",
                use_container_width=True,
            )

            # Build a text report for every image
            report_text = [
                "NEUROSCAN AI",
                "BRAIN MRI IMAGE CLASSIFICATION REPORT",
                "=" * 45,
                f"Report date: {datetime.now().strftime('%d-%m-%Y')}",
                f"Total images analyzed: {len(report_items)}",
                "",
            ]

            for index, item in enumerate(report_items, start=1):
                report_text.extend([
                    "-" * 45,
                    f"IMAGE {index}: {item['image']}",
                    "-" * 45,
                    f"Predicted category: "
                    f"{item['predicted_class'].replace('_', ' ').title()}",
                    f"Model score: {float(item['confidence']):.2f}%",
                    "",
                    "CLASS SCORES:",
                ])

                for class_name, score in item["class_probabilities"].items():
                    report_text.append(
                        f"{class_name.replace('_', ' ').title()}: "
                        f"{float(score):.2f}%"
                    )

                report_text.append("")

            report_text.extend([
                "=" * 45,
                "DISCLAIMER",
                "This is an educational AI classification report, not a "
                "medical diagnosis. Model confidence is not a clinically "
                "validated probability. Consult a qualified medical "
                "professional for interpretation of MRI images.",
                "",
                "Generated by NeuroScan AI",
            ])

            st.download_button(
                "📄 Download All Reports (TXT)",
                data="\n".join(report_text),
                file_name="NeuroScan_MRI_Reports.txt",
                mime="text/plain",
                use_container_width=True,
            )


            
            report_text = f"""
NEUROSCAN AI
BRAIN MRI IMAGE CLASSIFICATION REPORT
======================================

Image filename: {st.session_state.last_image}
Report date: {datetime.now().strftime("%d-%m-%Y")}
Report time: {datetime.now().strftime("%I:%M:%S %p")}

MODEL INFORMATION
-----------------
Architecture: ResNet18 (fine-tuned)
Input size: 224 x 224 pixels

ANALYSIS RESULTS
----------------
Predicted category: {predicted_class.replace("_", " ").title()}
Model confidence: {confidence:.2f}%

CLASS SCORES
------------
"""

            for class_name, score in result["class_probabilities"].items():
                report_text += (
                    f"{class_name.replace('_', ' ').title()}: "
                    f"{float(score):.2f}%\n"
                )

            report_text += """
DISCLAIMER
----------
This is an educational AI classification report, not a medical
diagnosis or a radiologist's report. Model confidence is not a
clinically validated probability. Please consult a qualified
medical professional for interpretation of MRI images.

Generated by NeuroScan AI
"""


            if st.button("↻  Clear current result", use_container_width=True):
                def reset_current_result():
                    st.session_state.last_result = None
                    st.session_state.last_image = None
                    st.session_state.batch_results = []
                st.rerun()

    st.divider()

    st.markdown("### Supported categories")

    class_columns = st.columns(4)
    descriptions = {
        "glioma": "A tumor category in the training dataset.",
        "meningioma": "A tumor category in the training dataset.",
        "notumor": "The dataset's no-tumor category.",
        "pituitary": "A tumor category in the training dataset.",
    }

    for column, class_name in zip(class_columns, CLASS_NAMES):
        with column:
            st.markdown(f"""
            <div class="panel">
                <div style="color:#54e4e2;font-size:13px;">MRI CLASS</div>
                <div class="panel-title">
                    {class_name.replace("_", " ").title()}
                </div>
                <div class="muted">{descriptions.get(class_name, "Model class.")}</div>
            </div>
            """, unsafe_allow_html=True)

    st.warning(
        "Important: This educational model is not validated for clinical use. "
        "Predictions and confidence scores must not be used to diagnose, "
        "exclude, or treat a brain tumor. Consult a qualified medical professional."
    )

# ---------------- HISTORY ----------------
elif page == "Prediction History":

    st.markdown("## Prediction History")
    st.caption("Predictions made during the current Streamlit session.")

    history = st.session_state.history

    if not history:
        st.info("No predictions yet. Visit Dashboard to analyze an MRI image.")
    else:
        df = pd.DataFrame([
            {
                "Time": item["time"],
                "Image": item["image"],
                "Predicted class": item["predicted_class"],
                "Model score (%)": item["confidence"],
            }
            for item in history
        ])

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇ Download history as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="prediction_history.csv",
            mime="text/csv",
        )

        st.download_button(
            "⬇ Download full history as JSON",
            data=json.dumps(history, indent=2),
            file_name="prediction_history.json",
            mime="application/json",
        )

        if st.button("Clear prediction history"):
            st.session_state.history = []
            st.rerun()

# ---------------- MODEL COMPARISON ----------------
elif page == "Model Comparison":

    st.markdown("## Model Comparison")
    st.caption(
        "Upload MRI images to compare ResNet18 and Custom CNN."
    )

    uploaded_comparison = st.file_uploader(
        "Upload MRI images for comparison",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="comparison_upload",
    )

    if uploaded_comparison:
        st.write(f"{len(uploaded_comparison)} image(s) selected.")

        if st.button(
            "Compare Both Models",
            type="primary",
            use_container_width=True,
            key="compare_models",
        ):

            comparison_results = []

            for uploaded in uploaded_comparison:
                temp_path = None

                try:
                    image = Image.open(uploaded).convert("RGB")

                    with tempfile.NamedTemporaryFile(
                        suffix=".jpg", delete=False
                    ) as temp:
                        temp_path = Path(temp.name)

                    image.save(temp_path, format="JPEG")

                    with st.spinner(
                        f"Comparing models: {uploaded.name}"
                    ):
                        resnet = predict_image(temp_path)
                        cnn = predict_image_v2(temp_path)

                    comparison_results.append({
                        "image": uploaded.name,
                        "resnet": resnet,
                        "cnn": cnn,
                    })

                except Exception as error:
                    st.error(
                        f"Comparison failed for {uploaded.name}: {error}"
                    )

                finally:
                    if temp_path is not None:
                        temp_path.unlink(missing_ok=True)

            st.session_state.comparison_results = comparison_results

    # Display comparison results
    comparison_results = st.session_state.get(
        "comparison_results", []
    )

    for item in comparison_results:

        st.divider()
        st.markdown(f"### MRI: {item['image']}")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### ResNet18")

            st.success(
                item["resnet"]["predicted_class"].replace(
                    "_", " "
                ).title()
            )

            st.metric(
                "Confidence",
                f"{item['resnet']['confidence']:.2f}%"
            )

            st.markdown("**Class probabilities**")

            for name, score in item["resnet"][
                "class_probabilities"
            ].items():
                st.write(f"{name.title()}: {score:.2f}%")
                st.progress(float(score) / 100)

        with col2:
            st.markdown("#### Custom CNN")

            st.info(
                item["cnn"]["predicted_class"].replace(
                    "_", " "
                ).title()
            )

            st.metric(
                "Confidence",
                f"{item['cnn']['confidence']:.2f}%"
            )

            st.markdown("**Class probabilities**")

            for name, score in item["cnn"][
                "class_probabilities"
            ].items():
                st.write(f"{name.title()}: {score:.2f}%")
                st.progress(float(score) / 100)

        if (
            item["resnet"]["predicted_class"]
            == item["cnn"]["predicted_class"]
        ):
            st.success("Both models agree on the predicted category.")
        else:
            st.warning("The models predicted different categories.")
                # X-Y Line Graph: Compare class confidence
        st.markdown("#### Confidence Comparison Graph")

        graph_df = pd.DataFrame({
            "Tumor Class": list(
                item["resnet"]["class_probabilities"].keys()
            ),
            "ResNet18": list(
                item["resnet"]["class_probabilities"].values()
            ),
            "Custom CNN V2": list(
                item["cnn"]["class_probabilities"].values()
            ),
        })

        fig = px.line(
            graph_df,
            x="Tumor Class",
            y=["ResNet18", "Custom CNN V2"],
            markers=True,
            color_discrete_map={
                "ResNet18": "#00E5FF",
                "Custom CNN V2": "#FF4B91"
            },
            labels={
                "value": "Confidence (%)",
                "variable": "Model",
                "Tumor Class": "Tumor Class"
            },
            title="ResNet18 vs Custom CNN V2"
        )

        fig.update_layout(
            template="plotly_dark",
            height=450,
            yaxis=dict(
                title="Confidence (%)",
                range=[0, 105]
            ),
            xaxis_title="Tumor Class",
            legend_title="Models"
        )

        st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Individual-image confidence is not the same as test-set accuracy. "
        "Educational use only; not a medical diagnosis."
    )


    st.markdown("""
    <div class="hero">
        <div class="eyebrow">MODEL PERFORMANCE ANALYTICS</div>
        <div class="hero-title">ResNet18 vs Custom CNN </div>
        <div class="hero-subtitle">
            Comparison of two trained models on the same
            1,600-image brain MRI test dataset.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Model accuracy
    col1, col2 = st.columns(2)

    with col1:
        metric_card("ResNet18 Test Accuracy", "95.06%", "1,521 / 1,600 correct")

    with col2:
        metric_card("Custom CNN Test Accuracy", "83.19%", "1,331 / 1,600 correct")

    st.markdown("### Accuracy Comparison")

    accuracy_df = pd.DataFrame({
        "Model": ["ResNet18", "Custom CNN"],
        "Test Accuracy (%)": [95.06, 83.19]
    })

    fig = px.bar(
        accuracy_df,
        x="Model",
        y="Test Accuracy (%)",
        color="Model",
        color_discrete_map={
            "ResNet18": "#00E5FF",
            "Custom CNN": "#FF4B91"
        },
        category_orders={
            "Model": ["ResNet18", "Custom CNN"]
        },
        text="Test Accuracy (%)"
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        template="plotly_dark",
        yaxis=dict(title="Test Accuracy (%)", range=[0, 105]),
        xaxis_title="Model",
        showlegend=False,
        height=420
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("ResNet18 achieved 11.87 percentage points higher test accuracy.")

    # Performance metrics
    st.markdown("### Evaluation Metrics Comparison")

    metrics_df = pd.DataFrame({
        "Metric": ["Precision", "Recall", "F1-score"],
        "ResNet18 (%)": [95.44, 95.06, 94.97],
        "Custom CNN V2 (%)": [84.14, 83.19, 82.52]
    })

    st.dataframe(
        metrics_df,
        use_container_width=True,
        hide_index=True
    )

    # Class-wise F1 scores
    st.markdown("### Class-wise F1-score Comparison")

    class_df = pd.DataFrame({
        "Tumor Class": ["Glioma", "Meningioma", "No Tumor", "Pituitary"],
        "ResNet18 (%)": [90.00, 94.00, 97.00, 99.00],
        "Custom CNN V2 (%)": [76.42, 74.35, 88.91, 90.40]
    })

    fig = px.bar(
        class_df,
        x="Tumor Class",
        y=["ResNet18 (%)", "Custom CNN V2 (%)"],
        barmode="group",
        color_discrete_map={
            "ResNet18 (%)": "#00E5FF",
            "Custom CNN V2 (%)": "#FF4B91"
        },
        labels={
            "value": "F1-score (%)",
            "variable": "Model"
        },
        title="Class-wise F1-score Comparison"
    )

    fig.update_layout(
        template="plotly_dark",
        height=420,
        yaxis=dict(title="F1-score (%)", range=[0, 105]),
        xaxis_title="Tumor Class"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Confusion matrices
    st.markdown("### Confusion Matrix Comparison")

    class_names = ["Glioma", "Meningioma", "No Tumor", "Pituitary"]

    resnet_cm = [
        [328, 45, 27, 0],
        [1, 395, 1, 3],
        [0, 0, 400, 0],
        [0, 2, 0, 398]
    ]

    cnn_v2_cm = [
        [256, 78, 13, 53],
        [13, 287, 51, 49],
        [1, 2, 397, 0],
        [0, 8, 1, 391]
    ]

    cm_col1, cm_col2 = st.columns(2)

    with cm_col1:
        st.markdown("#### ResNet18")
        st.dataframe(
            pd.DataFrame(
                resnet_cm,
                index=class_names,
                columns=class_names
            ),
            use_container_width=True
        )

    with cm_col2:
        st.markdown("#### Custom CNN ")
        st.dataframe(
            pd.DataFrame(
                cnn_v2_cm,
                index=class_names,
                columns=class_names
            ),
            use_container_width=True
        )

    st.markdown("### Final Model Selection")

    st.success(
        "ResNet18 achieved the higher test accuracy (95.06%) "
        "and is the recommended model based on these evaluation results."
    )

    st.caption(
        "Educational project comparison only. Dataset performance "
        "does not establish clinical diagnostic reliability."
    )

# ---------------- MODEL INFORMATION ----------------
elif page == "About Model":

    st.markdown("## About the Model")
    st.markdown("""
    <div class="panel">
        <div class="panel-title">ResNet18 · Fine-tuned classifier</div>
        <p class="muted">
            This project uses a ResNet18 convolutional neural network
            fine-tuned to classify MRI images into four dataset categories.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Model details")

    details = {
        "Architecture": "ResNet18",
        "Input image size": "224 × 224 pixels",
        "Number of classes": len(CLASS_NAMES),
        "Preprocessing": "RGB, resize, ImageNet normalization",
        "Inference framework": "PyTorch",
        "Interface": "Streamlit",
        "API": "FastAPI (separate backend)",
    }

    st.table(pd.DataFrame(
        list(details.items()),
        columns=["Property", "Value"],
    ))

    st.markdown("### Evaluation results")

    st.info(
        "The model achieved 95.06% accuracy on the current test set "
        "(1,521 correct out of 1,600 images)."
    )

    st.markdown("""
    **Limitations**
    - Dataset accuracy does not guarantee correct predictions on new hospitals,
      scanners, or patient populations.
    - Confidence scores are not necessarily calibrated probabilities.
    - The model classifies images; it does not segment or locate a tumor.
    - Independent patient-level evaluation and clinical validation are needed
      before any medical use.
    """)

    st.markdown("### Classes")
    for class_name in CLASS_NAMES:
        st.write(f"• {class_name.replace('_', ' ').title()}")

# ---------------- FOOTER ----------------
st.divider()
st.caption(
    "NEUROSCAN AI  ·  MLOps Project  ·  "
)
>>>>>>> b5ed1b13c5941db31cacddc561bbb7f02ba5c432
