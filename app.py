import pandas as pd
import streamlit as st

from agent import generate
from negative import run as generate_negative

st.set_page_config(page_title="Test Data Generator Agent", layout="wide")
st.title("Test Data Generator Agent")
st.caption(
    "Generates customer test data with an LLM, validates every record "
    "against strict rules, and feeds errors back so the model fixes itself."
)

col1, col2 = st.columns(2)
n_pos = col1.slider("Valid records", 5, 30, 10)
n_neg = col2.slider("Invalid (negative) records", 3, 20, 8)

if st.button("Generate", type="primary"):
    try:
        with st.spinner("Generating and validating valid records..."):
            st.session_state["pos"] = generate(n_pos)
        with st.spinner("Generating negative cases and verifying them..."):
            st.session_state["neg"] = generate_negative(n_neg)
    except RuntimeError as e:
        st.error(str(e))

if "pos" in st.session_state:
    pos = st.session_state["pos"]
    neg = st.session_state.get("neg", [])

    m1, m2 = st.columns(2)
    m1.metric("Valid records passed validation", len(pos))
    m2.metric("Invalid records confirmed", len(neg))

    st.subheader("Valid records")
    pos_df = pd.DataFrame(pos)
    st.dataframe(pos_df)
    st.download_button("Download valid CSV", pos_df.to_csv(index=False),
                       "customers.csv", "text/csv")

    st.subheader("Negative test cases")
    if neg:
        neg_df = pd.DataFrame(neg)
        st.dataframe(neg_df)
        st.download_button("Download negative CSV", neg_df.to_csv(index=False),
                           "negative_cases.csv", "text/csv")
    else:
        st.info("No confirmed invalid records this run. Try again.")
