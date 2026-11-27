import streamlit as st
import numpy as np
import scipy.integrate as integrate
import sympy as sp
import plotly.graph_objects as go
import json
import re
import traceback
from groq import Groq

st.set_page_config(
    page_title="EthioMind OS | Universal Autonomous STEM & Knowledge Lab",
    page_icon="🇪🇹",
    layout="centered"
)

st.title("🇪🇹 EthioMind Universal OS")
st.caption("Autonomous Self-Healing Simulation, First-Principles Reasoning & National Innovation Infrastructure across ALL Sciences.")

# --- ZERO-FRICTION API KEY (Works from Secrets OR right on screen!) ---
api_key = ""
try:
    if "GROQ_API_KEY" in st.secrets:
        api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

if not api_key:
    api_key = st.text_input("🔑 Paste your Free Groq API Key here (gsk_...):", type="password")

# --- SELF-HEALING UNIVERSAL ENGINE ---
def synthesize_universal_model(client, query, domain, level, lang, max_retries=3):
    base_prompt = f"""
    You are EthioMind OS, an autonomous scientific reasoning engine and master educator building national innovation infrastructure for Ethiopia.
    Discipline / Subject: {domain}
    Education / Research Tier: {level}
    Output Language: {lang}
    User Problem / Concept: "{query}"

    Think deeply from first principles. Synthesize a completely custom, interactive 2D or 3D computational model using `numpy`, `scipy.integrate`, `sympy`, and `plotly.graph_objects` (`go`).
    - For Elementary/Middle School or 1D/2D concepts, build clean, visual 2D interactive plots (`go.Scatter`, `go.Bar`, etc.).
    - For 3D spatial systems (molecular geometry, 3D physics fields, planetary orbits, 3D surfaces, phase spaces), build interactive 3D visualizations (`go.Scatter3d`, `go.Surface`).

    Return ONLY valid JSON with these exact keys (no markdown fences, no extra text outside JSON):
    {{
      "title": "Clear title of the concept or system",
      "subject_detected": "Specific subfield",
      "visualization_type": "2D Interactive Model or 3D Spatial Model",
      "first_principles_investigation": "Deep investigation: 1) Core phenomenon & mechanism, 2) Key assumptions & variables, 3) Step-by-step derivation from fundamental principles",
      "misconception_trap": "The exact conceptual mistake learners or practitioners make on this topic and how to master it",
      "ethiopia_global_impact": "Concrete application to Ethiopian national infrastructure, industry, healthcare, agriculture, energy, or technology",
      "governing_equations": "Key formula(s) or relationships in clean LaTeX format",
      "socratic_challenge": "Predictive thinking question asking the user to predict what changes before moving parameters",
      "parameters": {{
        "p1": {{"label": "Parameter 1 name with units", "min": 0.1, "max": 10.0, "default": 2.0}},
        "p2": {{"label": "Parameter 2 name with units", "min": 0.1, "max": 10.0, "default": 1.0}}
      }},
      "simulation_code": "Valid Python code defining `def run_sim(params):` using `np`, `integrate`, `sp`, and `go`. Read parameter values via `params['p1']`, etc., compute the mathematical/scientific model accurately, and return a Plotly Figure `fig`. Do NOT call `fig.show()`. Label all axes clearly with units."
    }}
    """

    error_feedback = ""
    for attempt in range(1, max_retries + 1):
        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You output strictly valid JSON only. Never wrap output in markdown code blocks."},
                {"role": "user", "content": base_prompt + error_feedback}
            ],
            temperature=0.2
        )
        raw_text = res.choices[0].message.content.strip()
        clean_json = re.sub(r"^```json|^```|```$", "", raw_text, flags=re.MULTILINE).strip()

        try:
            data = json.loads(clean_json)
            test_params = {k: float(v["default"]) for k, v in data["parameters"].items()}
            exec_env = {"np": np, "integrate": integrate, "sp": sp, "go": go}
            exec(data["simulation_code"], exec_env)
            test_fig = exec_env["run_sim"](test_params)
            if test_fig is None:
                raise ValueError("run_sim(params) returned None.")
            data["healing_attempts"] = attempt
            return data
        except Exception as e:
            tb = traceback.format_exc()
            error_feedback = f"""
            \n\nSELF-HEALING FIX REQUIRED (Attempt {attempt} failed):
            Error: {str(e)}
            Traceback: {tb}
            Fix the bug completely and return ONLY valid JSON.
            """
    raise RuntimeError("Self-healing engine could not converge on this phrasing. Try simplifying or clarifying the prompt.")

# --- MULTIDISCIPLINARY CONTROLS ---
col1, col2, col3 = st.columns(3)
with col1:
    domain = st.selectbox(
        "🧬 Discipline:",
        ["Auto-Detect Any Subject", "Physics", "Mathematics", "Chemistry", "Biology & Medicine", "Computer Science & AI", "Engineering & Energy", "Economics"]
    )
with col2:
    level = st.selectbox(
        "🎓 Level:",
        ["Elementary (Grades 1-6)", "High School (Grades 7-12)", "University BSc", "Graduate / Research"]
    )
with col3:
    lang = st.selectbox("🌍 Language:", ["English", "Amharic (አማርኛ) + English"])

query = st.text_area(
    "🔬 Ask ANY Problem, Concept, or System Across Any Science:",
    value="3D spiral trajectory of a charged particle in a magnetic field (or try Chemistry reaction kinetics, Biology enzyme dynamics, or Economics growth!)"
)

if st.button("🧠 Investigate & Synthesize Autonomous Lab", use_container_width=True):
    if not api_key:
        st.error("⚠️ Please paste your free Groq API Key (gsk_...) in the box at the top first!")
    else:
        with st.spinner("🔬 Thinking from first principles & running self-healing verification..."):
            try:
                client = Groq(api_key=api_key)
                lab_data = synthesize_universal_model(client, query, domain, level, lang)
                st.session_state["universal_lab"] = lab_data
            except Exception as e:
                st.error(f"Engine Notice: {e}")

# --- RENDER VERIFIED LAB ---
if "universal_lab" in st.session_state:
    lab = st.session_state["universal_lab"]
    st.divider()
    st.subheader(f"🌐 {lab['title']}")
    st.caption(f"Field: **{lab['subject_detected']}** | Mode: **{lab['visualization_type']}** | Self-Healing Check: **Verified (Pass {lab.get('healing_attempts', 1)})**")

    st.latex(lab["governing_equations"])
    st.info(f"🤔 **Predict First (Scientific Mindset):** {lab['socratic_challenge']}")

    st.markdown("### 🎛️ Live Interactive Parameters")
    live_params = {}
    for key, meta in lab["parameters"].items():
        live_params[key] = st.slider(
            label=meta["label"],
            min_value=float(meta["min"]),
            max_value=float(meta["max"]),
            value=float(meta["default"])
        )

    try:
        exec_env = {"np": np, "integrate": integrate, "sp": sp, "go": go}
        exec(lab["simulation_code"], exec_env)
        fig = exec_env["run_sim"](live_params)
        fig.update_layout(height=520, margin=dict(l=10, r=10, b=10, t=40))
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.warning(f"Parameter boundary reached ({e}). Adjust slider slightly.")

    t1, t2, t3 = st.tabs([
        "🧠 First-Principles Investigation",
        "⚠️ Misconception & Exam Trap",
        "🇪🇹 Ethiopian & Global Infrastructure"
    ])
    with t1:
        st.write(lab["first_principles_investigation"])
    with t2:
        st.write(lab["misconception_trap"])
    with t3:
        st.write(lab["ethiopia_global_impact"])

st.divider()
st.caption("© EthioMind Universal OS | Built in Addis Ababa, Ethiopia 🇪🇹 | Multidisciplinary Autonomous STEM Infrastructure")
