import streamlit as st
import pandas as pd
import os
from utils.pdf_extractor import extract_text_from_pdf
from utils.claim_detector import extract_claims
from utils.web_search import search_web
from utils.verifier import verify_claim

st.set_page_config(page_title="Fact-Check Agent", layout="wide")

st.title("🕵️ Fact-Check Agent")
st.subheader("Upload a PDF and verify claims using live web data")

uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file:

    upload_path = os.path.join("uploads", uploaded_file.name)

    with open(upload_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.success("PDF uploaded successfully")

    if st.button("Start Fact Checking"):

        with st.spinner("Extracting text from PDF..."):
            pdf_text = extract_text_from_pdf(upload_path)

        st.success("Text extracted")

        with st.spinner("Detecting factual claims..."):
            claims = extract_claims(pdf_text)

        st.success(f"Found {len(claims)} claims")
        st.subheader("Extracted Claims")

        for c in claims:
            st.write("•", c)

        results = []

        progress_bar = st.progress(0)

        for idx, claim in enumerate(claims):

            web_results = search_web(claim)

            verification = verify_claim(claim, web_results)

            results.append({
                "Claim": claim,
                "Status": verification["status"],
                "Explanation": verification["explanation"],
                "Correct Fact": verification["correct_fact"]
            })

            progress_bar.progress((idx + 1) / len(claims))

        df = pd.DataFrame(results)

        st.subheader("Fact Checking Report")
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Report",
            data=csv,
            file_name="fact_check_report.csv",
            mime="text/csv"
        )
