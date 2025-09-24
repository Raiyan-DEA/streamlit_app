import os
from io import BytesIO

import pandas as pd
import streamlit as st

try:
    import boto3  # optional: only needed for S3 demo
except Exception:
    boto3 = None

st.set_page_config(page_title="Streamlit on EC2", page_icon="🟢", layout="wide")
st.title("Streamlit on EC2 — Starter App")

with st.sidebar:
    st.success("Status: OK")
    st.write("Env:")
    st.code({
        "APP_ENV": os.getenv("APP_ENV", "dev"),
        "APP_NAME": os.getenv("APP_NAME", "streamlit-starter"),
    }, language="json")

tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Upload CSV", "S3 Demo (optional)", "About"])

@st.cache_data
def generate_sample(n=100):
    import numpy as np
    idx = pd.date_range(end=pd.Timestamp.today(), periods=n, freq="H")
    df = pd.DataFrame({
        "value_a": np.random.randn(n).cumsum(),
        "value_b": np.random.randn(n).cumsum() + 10
    }, index=idx)
    return df

@st.cache_data
def load_csv_bytes(b: bytes):
    return pd.read_csv(BytesIO(b))

with tab1:
    st.subheader("Dashboard")
    df = generate_sample(240)
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", len(df))
    c2.metric("Min", round(df.min(numeric_only=True).min(), 2))
    c3.metric("Max", round(df.max(numeric_only=True).max(), 2))
    st.line_chart(df)

with tab2:
    st.subheader("Upload a CSV")
    up = st.file_uploader("Choose a CSV", type=["csv"])
    if up:
        try:
            dfu = load_csv_bytes(up.read())
            st.write("Preview", dfu.head())
            numeric = dfu.select_dtypes("number")
            if not numeric.empty:
                st.line_chart(numeric)
            else:
                st.info("No numeric columns to chart.")
        except Exception as e:
            st.error(f"Failed to read CSV: {e}")

with tab3:
    st.subheader("Read CSV from S3 (optional)")
    if boto3 is None:
        st.warning("Install boto3 to use this tab.")
    else:
        bucket = st.text_input("S3 Bucket")
        key = st.text_input("S3 Key (e.g., path/to/file.csv)")
        if st.button("Fetch from S3") and bucket and key:
            try:
                s3 = boto3.client("s3")
                obj = s3.get_object(Bucket=bucket, Key=key)
                dfs3 = pd.read_csv(obj["Body"])
                st.write("Preview", dfs3.head())
            except Exception as e:
                st.error(f"S3 fetch failed: {e}")

with tab4:
    st.subheader("About")
    st.write(
        "This starter shows caching, CSV upload, optional S3 fetch, "
        "and a quick dashboard—ready for EC2 with systemd + Nginx."
    )
