import streamlit as st
import pandas as pd

st.title("Merged File Viewer")

# Upload the merged file
uploaded_file = st.file_uploader("Merged File", type=["xlsx", "csv"])

if uploaded_file:
    if uploaded_file.name.endswith('.xlsx'):
        df = pd.read_excel(uploaded_file)
    else:
        df = pd.read_csv(uploaded_file)
    st.write("Preview of merged file:")
    st.dataframe(df)
else:
    st.info("Please upload a merged file to view its contents.")
