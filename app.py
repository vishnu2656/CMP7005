import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Hypertension Analytics Dashboard",
    layout="wide"
)

colors = ['#52796F', '#C58B52']


@st.cache_data
def load_data():
    path = Path(__file__).parent / 'hypertension_cleaned.csv'
    return pd.read_csv(path)


try:
    df = load_data()
except (FileNotFoundError, pd.errors.ParserError) as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()


st.title("Hypertension Analytics Dashboard")

st.markdown(
    "Clinical Population Insights and Educational Decision Support"
)

st.info(
    "This application supports population-level data exploration "
    "and clinical education. It is not a medical diagnostic "
    "or individual risk prediction tool."
)

st.sidebar.title("Navigation")

section = st.sidebar.radio(
    "Select Section",
    ["Data Overview", "Interactive Visualisation"]
)

st.sidebar.divider()

st.sidebar.markdown("### About the Application")
st.sidebar.write("CMP7005 – Programming for Data Analysis")
st.sidebar.write("Cardiff Metropolitan University")
st.sidebar.write("Student ID: St20367789")


if section == "Data Overview":

    st.header("Population Overview")

    total = len(df)
    htn_count = df['Hypertension_Status'].sum()
    prevalence = df['Hypertension_Status'].mean() * 100
    average_age = df['Age'].mean()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Patients", f"{total:,}")
    c2.metric("Hypertensive Patients", f"{htn_count:,}")
    c3.metric("Hypertension Prevalence", f"{prevalence:.1f}%")
    c4.metric("Average Age", f"{average_age:.2f} years")

    st.divider()

    st.subheader("Patient Population Summary")

    st.write(
        "This dataset provides demographic, anthropometric, "
        "lifestyle and clinical information for exploring "
        "hypertension patterns across the patient population."
    )


elif section == "Interactive Visualisation":

    st.header("Interactive Hypertension Exploration")

    st.write(
        "Explore hypertension prevalence and clinical "
        "characteristics across selected patient groups."
    )