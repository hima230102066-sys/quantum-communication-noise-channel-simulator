import streamlit as st
import os

from quantum_core import (
    run_simulation,
    single_epr_detection_circuit,
    dual_epr_detection_circuit
)

from plots import generate_all_plots

st.set_page_config(
    page_title="Quantum Communication Simulator",
    layout="wide"
)

# -----------------------------
# TITLE
# -----------------------------

st.title("🚀 Direct Quantum Communication Simulator")

st.markdown(
"""
Simulation of:

**Direct Quantum Communications  
in the Presence of Realistic Noisy Entanglement**
"""
)

# -----------------------------
# SIDEBAR
# -----------------------------

st.sidebar.header("Simulation Controls")

p = st.sidebar.slider(
    "Noise Probability (p)",
    0.0,
    0.5,
    0.1,
    0.05
)

method = st.sidebar.selectbox(
    "Select Method",
    [
        "Single EPR Detection",
        "Dual EPR Detection"
    ]
)

# -----------------------------
# SINGLE POINT SIMULATION
# -----------------------------

if st.sidebar.button("Run Simulation"):

    with st.spinner(
        "Running Quantum Circuit Simulation..."
    ):

        if method == "Single EPR Detection":

            qber, y, g, counts = run_simulation(
                single_epr_detection_circuit,
                p,
                "single"
            )

        else:

            qber, y, g, counts = run_simulation(
                dual_epr_detection_circuit,
                p,
                "dual"
            )

    st.subheader("📊 Simulation Results")

    col1, col2, col3 = st.columns(3)

    col1.metric("QBER", round(qber, 4))
    col2.metric("Yield", round(y, 4))
    col3.metric("Goodput", round(g, 4))

    st.write("### Measurement Counts")

    st.write(counts)

    st.bar_chart(counts)

# -----------------------------
# FULL PERFORMANCE GRAPH
# -----------------------------

st.divider()

st.subheader("📈 Full Performance Analysis")

if st.button("Generate Full Performance Graph"):

    with st.spinner(
        "Running full Monte Carlo sweep..."
    ):

        fig, file_path = generate_all_plots()

    st.success("Simulation Complete")

    # Display figure in the UI (just once!)
    st.pyplot(fig)

    # Download button linking to the saved 5-graph file
    with open(file_path, "rb") as f:

        st.download_button(
            label="📥 Download Full 5-Graph Analysis",
            data=f,
            file_name="full_quantum_analysis.png",
            mime="image/png"
        )
