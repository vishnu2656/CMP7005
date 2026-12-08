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
    left, right = st.columns(2)

    status_counts = df['Hypertension'].value_counts().reset_index()
    status_counts.columns = ['Status', 'Patients']

    fig_status = px.pie(
        status_counts,
        names='Status',
        values='Patients',
        title='Hypertension Status Distribution',
        hole=0.45,
        color='Status',
        color_discrete_map={'No': colors[0], 'Yes': colors[1]}
    )

    fig_status.update_traces(textinfo='percent+label')
    left.plotly_chart(fig_status, use_container_width=True)

    gender_counts = df['Gender'].value_counts().reset_index()
    gender_counts.columns = ['Gender', 'Patients']

    fig_gender = px.bar(
        gender_counts,
        x='Gender',
        y='Patients',
        text='Patients',
        title='Gender Distribution',
        color_discrete_sequence=[colors[0]]
    )

    fig_gender.update_traces(textposition='outside')
    right.plotly_chart(fig_gender, use_container_width=True)

    fig_age = px.histogram(
        df,
        x='Age',
        nbins=25,
        title='Age Distribution of Patients',
        color_discrete_sequence=[colors[0]],
        labels={'Age': 'Age (years)'}
    )

    fig_age.update_layout(yaxis_title='Number of Patients')
    st.plotly_chart(fig_age, use_container_width=True)

    st.divider()
    st.subheader("Clinical Characteristics")

    clinical_columns = {
        'BMI': 'BMI (kg/m²)',
        'Waist_Circumference_cm': 'Waist Circumference (cm)',
        'Systolic_BP_mmHg': 'Systolic BP (mmHg)',
        'Diastolic_BP_mmHg': 'Diastolic BP (mmHg)',
        'Pulse_Pressure': 'Pulse Pressure (mmHg)',
        'MAP': 'Mean Arterial Pressure (mmHg)',
        'Creatinine_mg_dL': 'Creatinine (mg/dL)',
        'Fasting_Glucose_mg_dL': 'Fasting Glucose (mg/dL)',
        'Cholesterol_mg_dL': 'Cholesterol (mg/dL)'
    }

    summary = df[list(clinical_columns)].agg(
        ['mean', 'median', 'min', 'max']
    ).T.round(2)

    summary.index = summary.index.map(clinical_columns)
    summary.columns = ['Mean', 'Median', 'Minimum', 'Maximum']
    summary.index.name = 'Clinical Measurement'

    st.dataframe(summary, use_container_width=True)

    st.caption(
        "Blood pressure measurements are presented for descriptive "
        "purposes rather than independent risk factor assessment."
    )

    st.divider()
    st.subheader("Data Quality and Preparation")

    q1, q2, q3 = st.columns(3)

    q1.metric("Records Retained", f"{len(df):,}")
    q2.metric("Remaining Missing Values", int(df.isnull().sum().sum()))
    q3.metric("Duplicate Records", int(df.duplicated().sum()))

    with st.expander("View Preprocessing Decisions"):

        st.markdown("""
        - Numerical missing values were replaced using median imputation.
        - Missing categorical values were represented as Unknown.
        - Clinically plausible extreme values were retained.
        - Original measurement scales were preserved.
        - Pulse pressure, MAP, age groups and BMI categories were derived.
        - Hypertension status was encoded for prevalence calculations.
        """)

        st.write(
            "Median imputation may reduce numerical variability. "
            "Missing categorical information may also affect "
            "the interpretation of population patterns."
        )

    st.divider()
    st.subheader("Key Population Findings")

    st.markdown("""
    - Hypertension prevalence increases from 13.77% in patients
      aged 18-29 to 58.15% in patients aged 60 and above.
    - Male patients exhibit higher prevalence than female patients.
    - Obese patients have a hypertension prevalence of 48.05%.
    - Very high salt intake and sedentary behaviour are associated
      with higher hypertension prevalence.
    - Patients with a family history exhibit higher prevalence
      than those without.
    """)

    st.warning(
        "These findings describe associations within the supplied "
        "dataset. They do not establish causation or determine "
        "individual patient risk."
    )


elif section == "Interactive Visualisation":

    st.header("Interactive Hypertension Exploration")

    st.write(
        "Explore hypertension prevalence and clinical "
        "characteristics across selected patient groups."
    )