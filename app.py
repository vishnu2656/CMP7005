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
        "Select patient groups and explore how hypertension "
        "prevalence varies across population characteristics."
    )

    st.sidebar.divider()
    st.sidebar.subheader("Patient Filters")

    age_options = ['18-29', '30-44', '45-59', '60+']
    gender_options = sorted(df['Gender'].unique())
    bmi_options = ['Underweight', 'Normal', 'Overweight', 'Obese']

    selected_age = st.sidebar.multiselect(
        "Age Group",
        age_options,
        default=age_options
    )

    selected_gender = st.sidebar.multiselect(
        "Gender",
        gender_options,
        default=gender_options
    )

    selected_bmi = st.sidebar.multiselect(
        "BMI Category",
        bmi_options,
        default=bmi_options
    )

    filtered = df[
        df['Age_Group'].isin(selected_age) &
        df['Gender'].isin(selected_gender) &
        df['BMI_Category'].isin(selected_bmi)
    ].copy()

    if filtered.empty:
        st.warning(
            "No patients match the selected filters. "
            "Please adjust your selection."
        )
        st.stop()

    total = len(filtered)
    cases = filtered['Hypertension_Status'].sum()
    prevalence = filtered['Hypertension_Status'].mean() * 100

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Selected Patients", f"{total:,}")
    c2.metric("Hypertensive Patients", f"{cases:,}")
    c3.metric("Hypertension Prevalence", f"{prevalence:.1f}%")
    c4.metric("Average Age", f"{filtered['Age'].mean():.1f} years")

    st.caption(
        f"Displaying {total:,} of {len(df):,} patient records."
    )

    if total < 30:
        st.warning(
            "The selected population contains fewer than 30 patients. "
            "Interpret prevalence estimates cautiously."
        )

    st.divider()
    st.subheader("Explore Hypertension Prevalence")

    variables = {
        'Age Group': 'Age_Group',
        'Gender': 'Gender',
        'BMI Category': 'BMI_Category',
        'Salt Intake': 'Salt_Intake',
        'Physical Activity': 'Physical_Activity',
        'Stress Level': 'Stress_Level',
        'Alcohol Consumption': 'Alcohol_Consumption',
        'Smoking Status': 'Smoking_Status',
        'Family History': 'Family_History_HTN'
    }

    selected_variable = st.selectbox(
        "Select a characteristic to explore",
        list(variables.keys())
    )

    column = variables[selected_variable]

    summary = filtered.groupby(column, observed=True)[
        'Hypertension_Status'
    ].agg(['count', 'sum', 'mean']).reset_index()

    summary.columns = [
        'Group', 'Patients', 'Hypertensive Patients', 'Prevalence'
    ]

    summary['Prevalence'] = (
        summary['Prevalence'] * 100
    ).round(2)

    group_order = {
        'Age_Group': age_options,
        'BMI_Category': bmi_options,
        'Salt_Intake': ['Low', 'Normal', 'High', 'Very High', 'Unknown'],
        'Physical_Activity': ['Active', 'Moderate', 'Light', 'Sedentary'],
        'Stress_Level': ['Low', 'Moderate', 'High', 'Very High', 'Unknown'],
        'Alcohol_Consumption': ['Occasional', 'Moderate', 'Heavy', 'Unknown'],
        'Smoking_Status': ['Never', 'Former', 'Current']
    }

    if column in group_order:
        summary['Group'] = pd.Categorical(
            summary['Group'],
            categories=group_order[column],
            ordered=True
        )

        summary = summary.sort_values('Group')

    fig = px.bar(
        summary,
        x='Group',
        y='Prevalence',
        text='Prevalence',
        hover_data=['Patients', 'Hypertensive Patients'],
        title=f'Hypertension Prevalence by {selected_variable}',
        color_discrete_sequence=[colors[0]]
    )

    fig.update_traces(
        texttemplate='%{text:.1f}%',
        textposition='outside'
    )

    fig.add_hline(
        y=df['Hypertension_Status'].mean() * 100,
        line_dash='dash',
        line_color='#C58B52',
        annotation_text='Overall population prevalence'
    )

    fig.update_layout(
        xaxis_title=selected_variable,
        yaxis_title='Hypertension Prevalence (%)',
        yaxis_range=[0, 110],
        height=450
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Patient Group Summary")

    st.dataframe(
        summary,
        hide_index=True,
        use_container_width=True,
        column_config={
            'Prevalence': st.column_config.NumberColumn(
                'Prevalence (%)',
                format='%.2f'
            )
        }
    )

    if (summary['Patients'] < 30).any():
        st.warning(
            "Some groups contain fewer than 30 patients. "
            "Their prevalence estimates may be unstable."
        )

    st.caption(
        "The dashed line represents hypertension prevalence "
        "in the complete dataset before filtering."
    )

    st.info(
        "Differences between groups represent observed associations. "
        "They should not be interpreted as causal effects or "
        "individual patient risk estimates."
    )
    st.divider()
    st.subheader("Clinical Measurement Comparisons")

    st.write(
        "Compare numerical measurements between patients "
        "with and without hypertension."
    )

    measurements = {
        'Age (years)': 'Age',
        'BMI (kg/m²)': 'BMI',
        'Waist Circumference (cm)': 'Waist_Circumference_cm',
        'Sleep Duration (hours)': 'Sleep_Hours',
        'Creatinine (mg/dL)': 'Creatinine_mg_dL',
        'Fasting Glucose (mg/dL)': 'Fasting_Glucose_mg_dL',
        'Cholesterol (mg/dL)': 'Cholesterol_mg_dL'
    }

    measurement = st.selectbox(
        "Select a measurement",
        list(measurements.keys())
    )

    measure_col = measurements[measurement]

    fig_box = px.box(
        filtered,
        x='Hypertension',
        y=measure_col,
        color='Hypertension',
        color_discrete_map={
            'No': colors[0],
            'Yes': colors[1]
        },
        category_orders={'Hypertension': ['No', 'Yes']},
        title=f'{measurement} by Hypertension Status',
        labels={
            measure_col: measurement,
            'Hypertension': 'Hypertension Status'
        }
    )

    fig_box.update_layout(
        showlegend=False,
        height=450
    )

    st.plotly_chart(fig_box, width="stretch")

    measure_summary = filtered.groupby('Hypertension')[
        measure_col
    ].agg(['count', 'mean', 'median', 'std']).round(2)

    measure_summary.columns = [
        'Patients', 'Mean', 'Median', 'Standard Deviation'
    ]

    st.dataframe(measure_summary, width="stretch")

    st.caption(
        "Boxplots show the median, variability and extreme "
        "measurements within each patient group."
    )

    if filtered['Hypertension'].nunique() < 2:
        st.warning(
            "Only one hypertension status is represented "
            "in the selected population."
        )

    st.caption(
        "Some numerical measurements contain imputed values, "
        "which may influence their distributions."
    )
    st.divider()
    st.subheader("Combined Age and BMI Patterns")

    st.write(
        "Explore how hypertension prevalence varies across "
        "combinations of age and BMI categories."
    )

    age_bmi = filtered.pivot_table(
        index='Age_Group',
        columns='BMI_Category',
        values='Hypertension_Status',
        aggfunc='mean',
        observed=True
    ) * 100

    age_bmi = age_bmi.reindex(
        index=selected_age,
        columns=selected_bmi
    )

    age_bmi_counts = filtered.groupby(
        ['Age_Group', 'BMI_Category'],
        observed=True
    ).size().unstack()

    age_bmi_counts = age_bmi_counts.reindex(
        index=selected_age,
        columns=selected_bmi
    ).fillna(0).astype(int)

    fig_heat = px.imshow(
        age_bmi,
        text_auto='.1f',
        color_continuous_scale='YlGn',
        zmin=0,
        zmax=100,
        aspect='auto',
        labels={
            'x': 'BMI Category',
            'y': 'Age Group',
            'color': 'Prevalence (%)'
        },
        title='Hypertension Prevalence by Age and BMI'
    )

    fig_heat.update_traces(
        customdata=age_bmi_counts.to_numpy(),
        hovertemplate=(
            'Age Group: %{y}<br>'
            'BMI Category: %{x}<br>'
            'Prevalence: %{z:.1f}%<br>'
            'Patients: %{customdata}<extra></extra>'
        )
    )

    fig_heat.update_layout(height=450)

    st.plotly_chart(fig_heat, width="stretch")

    with st.expander("View Patient Counts by Age and BMI"):
        st.dataframe(age_bmi_counts, width="stretch")

    small_groups = (
        (age_bmi_counts > 0) & (age_bmi_counts < 30)
    )

    if small_groups.any().any():
        st.warning(
            "Some age and BMI combinations contain fewer "
            "than 30 patients. Interpret these estimates cautiously."
        )

    st.caption(
        "Blank cells represent combinations with no patients. "
        "Prevalence values describe the selected population "
        "and do not represent individual risk predictions."
    )

    st.divider()
    st.subheader("Clinical Interpretation and Limitations")

    st.write(
        "The dashboard supports clinical education by identifying "
        "population groups with higher observed hypertension prevalence. "
        "It may support discussions about population health priorities."
    )

    st.write(
        "The analysis is limited to the supplied dataset. "
        "Missing value imputation, small subgroup sizes and "
        "potential confounding factors may affect interpretation."
    )

    st.info(
        "This application is intended for educational and "
        "population-level exploration only. It must not replace "
        "clinical assessment or professional medical judgement."
    )