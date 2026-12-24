
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="UrbanCool AI",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
with st.sidebar:
    st.title("UrbanCool AI")
    st.caption("Yangon Urban Heat Intelligence System")

    st.divider()

    st.subheader("Project Information")
    st.write("Module: Dashboard & Performance Evaluation")
    st.write("Developer: Member 6")
    st.write("Phase: Week 1")

    st.divider()
    st.info("Development Mode")

# Main header
st.title("UrbanCool AI Dashboard")

st.markdown(
    "AI-powered urban heat intelligence and equitable "
    "cooling decision support system for Yangon, Myanmar."
)

st.warning(
    "Development Mode: Real data has not been connected yet."
)

# Key performance indicators
st.subheader("Urban Heat Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Average LST", "N/A")
col2.metric("Maximum LST", "N/A")
col3.metric("High Risk Areas", "N/A")
col4.metric("Total Grid Cells", "N/A")

st.divider()

# Heat map section
st.header("Yangon Urban Heat Map")
st.info("Geospatial heat map will be displayed here.")

# Prediction section
st.header("AI Temperature Predictions")
st.info("Machine learning predictions will be displayed here.")

# Heat risk section
st.header("Heat Risk Analysis")
st.info("Heat risk scores and classifications will be displayed here.")

# Recommendation section
st.header("Cooling Recommendations")
st.info("Recommended cooling interventions will be displayed here.")

# Performance section
st.header("Performance Evaluation")

m1, m2, m3 = st.columns(3)

m1.metric("MAE", "N/A")
m2.metric("RMSE", "N/A")
m3.metric("R²", "N/A")

st.info("Processing benchmarks will be integrated later.")

# Footer
st.divider()
st.caption(
    "UrbanCool AI | Member 6 | Dashboard & Performance Evaluation"
)
