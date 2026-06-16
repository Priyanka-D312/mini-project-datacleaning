import streamlit as st
import pandas as pd
import numpy as np

# Set up page configuration
st.set_page_config(page_title="Data Cleaning Dashboard", layout="wide")

st.title("🧼 Interactive Data Cleaning Portfolio Project")
st.write("Turn messy, raw e-commerce data into structured, analysis-ready datasets instantly.")

# File Uploader
uploaded_file = st.file_uploader("Upload your messy CSV file (e.g., laptopData.csv)", type=["csv"])

if uploaded_file is not None:
    # ------------------
    # RAW DATA PROCESSING
    # ------------------
    df_raw = pd.read_csv(uploaded_file)
    
    # ------------------
    # CLEANING PIPELINE
    # ------------------
    # 1. Handle missing values & duplicate rows
    df_cleaned = df_raw.drop(columns=['Unnamed: 0'], errors='ignore').dropna(how='all')
    df_cleaned = df_cleaned.drop_duplicates()
    
    # 2. Standardize RAM
    if 'Ram' in df_cleaned.columns and df_cleaned['Ram'].dtype == 'object':
        df_cleaned['Ram'] = df_cleaned['Ram'].str.replace('GB', '', case=False).astype(int)
        
    # 3. Standardize Weight safely
    if 'Weight' in df_cleaned.columns and df_cleaned['Weight'].dtype == 'object':
        df_cleaned['Weight'] = df_cleaned['Weight'].str.replace('kg', '', case=False).str.strip()
        df_cleaned['Weight'] = pd.to_numeric(df_cleaned['Weight'], errors='coerce')
        df_cleaned['Weight'] = df_cleaned['Weight'].fillna(df_cleaned['Weight'].mean())
        
    # 4. Feature Extraction (Text Standardization)
    if 'Cpu' in df_cleaned.columns:
        df_cleaned['Cpu_Brand'] = df_cleaned['Cpu'].str.split().str[0]
    if 'ScreenResolution' in df_cleaned.columns:
        df_cleaned['Resolution'] = df_cleaned['ScreenResolution'].str.extract(r'(\d+x\d+)')

    # ------------------
    # BEFORE VS AFTER DASHBOARD
    # ------------------
    st.markdown("## 📊 Impact Metrics (Before vs. After)")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Dataset Rows", value=f"{len(df_cleaned)}", delta=f"{len(df_cleaned) - len(df_raw)} Rows")
    with col2:
        # Calculate missing values in raw vs clean
        raw_nulls = df_raw.isnull().sum().sum()
        clean_nulls = df_cleaned.isnull().sum().sum()
        st.metric(label="Total Missing Values (Nulls)", value=f"{clean_nulls}", delta=f"{clean_nulls - raw_nulls} Nulls", delta_color="inverse")
    with col3:
        st.metric(label="Data Columns Available", value=f"{len(df_cleaned.columns)}", delta=f"{len(df_cleaned.columns) - len(df_raw.columns)} (New Features)")

    # Side-by-Side Data Preview Tabs
    st.markdown("### 🔍 Data Table Comparison")
    tab1, tab2 = st.tabs(["🔴 Original Messy Data View", "🟢 Cleaned & Standardized Data View"])
    
    with tab1:
        st.dataframe(df_raw.head(10), use_container_width=True)
    with tab2:
        st.dataframe(df_cleaned.head(10), use_container_width=True)

    # ------------------
    # EXPORT DATA
    # ------------------
    st.markdown("### 💾 Export Clean Dataset")
    csv_buffer = df_cleaned.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Cleaned CSV File",
        data=csv_buffer,
        file_name="cleaned_laptop_data.csv",
        mime="text/csv"
    )
    
    st.success("🎉 Project Impact Demonstrated: Missing data handled, types corrected, and new structured categories extracted!")