
import streamlit as st
import pandas as pd
import os
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Canadian Hospital Readmission Analysis",
    page_icon="🏥",
    layout="wide"
)

# ==========================================
# 2. LOAD DATASET
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    BASE_DIR,
    "..",
    "DATA",
    "raw",
    "canadian_readmissions_employment_merged.csv"
)

df = pd.read_csv(file_path)

# ==========================================
# 3. DASHBOARD HEADER
# ==========================================

st.title("Canadian Hospital Readmission Analysis")

st.markdown("""
### Predicting Hospital Readmission Trends Across Canadian Provinces

Explore historical hospital readmission patterns and examine
the relationship between healthcare outcomes and socioeconomic
indicators across Canada.
""")

st.divider()

# ==========================================
# 4. DATASET OVERVIEW
# ==========================================

st.header("Dataset Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Observations", len(df))
col2.metric("Number of Provinces", df["Province/Territory"].nunique())
col3.metric("Number of Variables", len(df.columns))

with st.expander("Preview Dataset"):
    st.dataframe(df.head(10), use_container_width=True)

# ==========================================
# 5. INTERACTIVE FILTERS
# ==========================================

st.divider()

st.header("Explore Canadian Healthcare Indicators")

province_options = sorted(
    df["Province/Territory"].dropna().unique().tolist()
)

col1, col2 = st.columns(2)

with col1:
    selected_provinces = st.multiselect(
        "Select Province(s)",
        options=province_options,
        default=province_options,
        placeholder="Choose one or more provinces"
    )

with col2:
    selected_analysis = st.selectbox(
        "Select Analysis",
        [
            "Hospital Readmission Rate",
            "Employment Rate",
            "Employment vs. Readmission Rate"
        ]
    )

filtered_df = df[
    df["Province/Territory"].isin(selected_provinces)
].copy()

if len(selected_provinces) == 0:
    st.warning("Please select at least one province.")
    st.stop()

# ==========================================
# 6. OVERALL SUMMARY METRICS
# ==========================================

st.divider()

st.subheader("Overall Selected Provinces Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Combined Average Readmission Rate",
    f"{filtered_df['Risk-adjusted rate'].mean():.2f}%"
)

col2.metric(
    "Combined Average Employment Rate",
    f"{filtered_df['Employment rate'].mean():.2f}%"
)

col3.metric(
    "Provinces Selected",
    len(selected_provinces)
)

st.caption(
    "Combined averages represent all available province-year "
    "observations in the current selection."
)

# ==========================================
# 7. PROVINCE-SPECIFIC AVERAGES
# ==========================================

st.divider()

st.header("Provincial Performance Comparison")

province_comparison = (
    filtered_df.groupby("Province/Territory")
    .agg(
        Average_Readmission_Rate=("Risk-adjusted rate", "mean"),
        Average_Employment_Rate=("Employment rate", "mean")
    )
    .reset_index()
    .sort_values("Average_Readmission_Rate", ascending=False)
)

province_comparison = province_comparison.rename(
    columns={
        "Province/Territory": "Province",
        "Average_Readmission_Rate": "Average Readmission Rate (%)",
        "Average_Employment_Rate": "Average Employment Rate (%)"
    }
)

province_comparison[
    ["Average Readmission Rate (%)", "Average Employment Rate (%)"]
] = province_comparison[
    ["Average Readmission Rate (%)", "Average Employment Rate (%)"]
].round(2)

st.subheader("Average Rates by Province")

st.dataframe(
    province_comparison,
    use_container_width=True,
    hide_index=True
)




# ==========================================
# 8. PROVINCIAL BAR CHARTS
# ==========================================

st.subheader("Visual Provincial Comparison")

# Assign each province a consistent colour
province_colors = px.colors.qualitative.Plotly

province_color_map = {
    province: province_colors[i % len(province_colors)]
    for i, province in enumerate(province_options)
}

# Alphabetical province order
alphabetical_provinces = sorted(
    province_comparison["Province"].tolist()
)

chart_col1, chart_col2 = st.columns(2)

with chart_col1:

    st.markdown("**Average Hospital Readmission Rate**")

    readmission_plot = province_comparison.copy()

    fig_readmission = px.bar(
        readmission_plot,
        x="Average Readmission Rate (%)",
        y="Province",
        orientation="h",
        color="Province",
        color_discrete_map=province_color_map,
        category_orders={
            "Province": alphabetical_provinces
        }
    )

    fig_readmission.update_layout(
        showlegend=False,
        height=450,
        xaxis_title="Average Readmission Rate (%)",
        yaxis_title="",
        margin=dict(l=10, r=10, t=20, b=40)
    )

    fig_readmission.update_yaxes(
        categoryorder="array",
        categoryarray=alphabetical_provinces,
        autorange="reversed"
    )

    st.plotly_chart(
        fig_readmission,
        use_container_width=True
    )

with chart_col2:

    st.markdown("**Average Employment Rate**")

    employment_plot = province_comparison.copy()

    fig_employment = px.bar(
        employment_plot,
        x="Average Employment Rate (%)",
        y="Province",
        orientation="h",
        color="Province",
        color_discrete_map=province_color_map,
        category_orders={
            "Province": alphabetical_provinces
        }
    )

    fig_employment.update_layout(
        showlegend=False,
        height=450,
        xaxis_title="Average Employment Rate (%)",
        yaxis_title="",
        margin=dict(l=10, r=10, t=20, b=40)
    )

    fig_employment.update_yaxes(
        categoryorder="array",
        categoryarray=alphabetical_provinces,
        autorange="reversed"
    )

    st.plotly_chart(
        fig_employment,
        use_container_width=True
    )





# ==========================================
# 9. HOSPITAL READMISSION RATE TREND
# ==========================================

if selected_analysis == "Hospital Readmission Rate":

    st.divider()

    st.header("Hospital Readmission Rate Over Time")

    trend_data = (
        filtered_df.groupby(
            ["Time frame", "Province/Territory"]
        )["Risk-adjusted rate"]
        .mean()
        .reset_index()
        .sort_values("Time frame")
    )

    if len(selected_provinces) > 1:

        chart_data = trend_data.pivot(
            index="Time frame",
            columns="Province/Territory",
            values="Risk-adjusted rate"
        )

        st.line_chart(chart_data)

    else:

        st.line_chart(
            trend_data,
            x="Time frame",
            y="Risk-adjusted rate"
        )

# ==========================================
# 10. EMPLOYMENT RATE TREND
# ==========================================

elif selected_analysis == "Employment Rate":

    st.divider()

    st.header("Employment Rate Over Time")

    trend_data = (
        filtered_df.groupby(
            ["Time frame", "Province/Territory"]
        )["Employment rate"]
        .mean()
        .reset_index()
        .sort_values("Time frame")
    )

    if len(selected_provinces) > 1:

        chart_data = trend_data.pivot(
            index="Time frame",
            columns="Province/Territory",
            values="Employment rate"
        )

        st.line_chart(chart_data)

    else:

        st.line_chart(
            trend_data,
            x="Time frame",
            y="Employment rate"
        )

# ==========================================
# 11. EMPLOYMENT VS. READMISSION RATE
# ==========================================

else:

    st.divider()

    st.header("Employment Rate vs. Hospital Readmission Rate")

    st.scatter_chart(
        filtered_df,
        x="Employment rate",
        y="Risk-adjusted rate",
        color="Province/Territory"
    )

    st.caption(
        "Each point represents a province-year observation. "
        "Employment rates represent prior calendar-year values "
        "mapped to the corresponding fiscal year."
    )

# ==========================================
# 12. PREDICTIVE MODELLING RESULTS
# ==========================================

st.divider()

st.header("Predictive Modelling Results")

st.markdown("""
The models were evaluated using a chronological train-test split.
The training data covered 2016–2017 to 2022–2023, while the
test data covered 2023–2024 to 2025–2026.
""")

# Selected model performance
st.subheader("Best Performing Model: Random Forest")

col1, col2, col3 = st.columns(3)

col1.metric("Mean Absolute Error (MAE)", "0.2267")
col2.metric("Root Mean Squared Error (RMSE)", "0.2899")
col3.metric("R-squared (R²)", "0.7202")

# Model comparison
st.subheader("Model Performance Comparison")

model_results = pd.DataFrame({
    "Model": [
        "Persistence Baseline",
        "Linear Regression",
        "Random Forest"
    ],
    "MAE": [0.237931, 0.253609, 0.226657],
    "RMSE": [0.295367, 0.304833, 0.289872],
    "R-squared": [0.709518, 0.690599, 0.720224]
})

st.dataframe(
    model_results.round(4),
    use_container_width=True,
    hide_index=True
)

fig_model = px.bar(
    model_results,
    x="MAE",
    y="Model",
    orientation="h",
    color="Model",
    title="Model Comparison Based on Mean Absolute Error",
    text="MAE"
)

fig_model.update_layout(
    showlegend=False,
    height=350,
    xaxis_title="Mean Absolute Error (Lower is Better)",
    yaxis_title=""
)

fig_model.update_traces(
    texttemplate="%{text:.4f}",
    textposition="outside"
)

st.plotly_chart(
    fig_model,
    use_container_width=True
)

# Feature importance
st.subheader("Random Forest Feature Importance")

feature_importance = pd.DataFrame({
    "Predictor": [
        "Previous Readmission Rate",
        "Employment Rate"
    ],
    "Importance (%)": [85.56, 14.44]
})

fig_importance = px.bar(
    feature_importance,
    x="Importance (%)",
    y="Predictor",
    orientation="h",
    color="Predictor",
    title="Relative Importance of Predictors"
)

fig_importance.update_layout(
    showlegend=False,
    height=300,
    xaxis_title="Feature Importance (%)",
    yaxis_title=""
)

st.plotly_chart(
    fig_importance,
    use_container_width=True
)

st.caption(
    "Feature importance represents the Random Forest model's "
    "relative reliance on each predictor. It does not establish "
    "causation."
)

st.info(
    "Random Forest achieved the lowest MAE and RMSE and the "
    "highest R-squared among the three evaluated models."
)

# ==========================================
# ACTUAL VS PREDICTED READMISSION RATES
# ==========================================

st.divider()

st.subheader("Actual vs. Predicted Readmission Rates")

# Load prediction results
prediction_file_path = os.path.join(
    BASE_DIR,
    "..",
    "DATA",
    "raw",
    "random_forest_predictions.csv"
)

predictions_df = pd.read_csv(prediction_file_path)

# Apply the selected province filter
filtered_predictions = predictions_df[
    predictions_df["Province/Territory"].isin(selected_provinces)
].copy()

# Create scatter plot
fig_predictions = px.scatter(
    filtered_predictions,
    x="Actual Readmission Rate",
    y="Predicted Readmission Rate",
    color="Province/Territory",
    hover_data=["Time frame"],
    title="Random Forest: Actual vs. Predicted Values"
)

# Add perfect prediction reference line
min_rate = min(
    filtered_predictions["Actual Readmission Rate"].min(),
    filtered_predictions["Predicted Readmission Rate"].min()
)

max_rate = max(
    filtered_predictions["Actual Readmission Rate"].max(),
    filtered_predictions["Predicted Readmission Rate"].max()
)

fig_predictions.add_shape(
    type="line",
    x0=min_rate,
    y0=min_rate,
    x1=max_rate,
    y1=max_rate,
    line=dict(
        color="black",
        dash="dash",
        width=2
    )
)

fig_predictions.update_layout(
    height=550,
    xaxis_title="Actual Readmission Rate (%)",
    yaxis_title="Predicted Readmission Rate (%)"
)

st.plotly_chart(
    fig_predictions,
    use_container_width=True
)

st.caption(
    "Points closer to the diagonal reference line indicate "
    "more accurate predictions. Each point represents one "
    "province-year observation in the test dataset."
)




# ==========================================
# 13. PROJECT CONCLUSION AND LIMITATIONS
# ==========================================

st.divider()

st.header("Project Conclusion")

st.markdown("""
This project examined whether historical hospital readmission
patterns and socioeconomic indicators could help predict future
hospital readmission rates across Canadian provinces.

The Random Forest model achieved the best performance among the
three evaluated models, with:

- **MAE:** 0.2267
- **RMSE:** 0.2899
- **R-squared:** 0.7202

The previous year's hospital readmission rate was the most
important predictor, accounting for 85.56% of the model's
feature importance. Employment rate accounted for 14.44%.

Overall, the findings suggest that historical readmission
patterns provide useful information for predicting subsequent
provincial readmission rates. However, the improvement over
the persistence baseline was modest.
""")

st.subheader("Project Limitations")

st.markdown("""
1. **Limited observations:** The modelling dataset contained
   only 99 province-year observations.

2. **Short testing period:** Model evaluation was based on
   three fiscal years, limiting the assessment of long-term
   predictive performance.

3. **Limited socioeconomic indicators:** Employment rate was
   the only socioeconomic predictor included.

4. **Aggregated data:** The analysis used provincial-level
   information rather than individual patient records.
   Therefore, predictions do not represent individual patient
   readmission risks.

5. **Missing data:** Quebec did not have a reported observation
   for the 2025–2026 fiscal year.
""")

st.subheader("Recommendations for Future Research")

st.markdown("""
Future research could improve this analysis by:

- Incorporating additional socioeconomic and healthcare
  indicators.
- Including more years of historical data.
- Exploring additional forecasting and machine learning models.
- Investigating provincial differences in healthcare access,
  resources and population characteristics.
- Conducting further model validation using longer testing periods.
""")

st.info(
    "The results demonstrate the potential of combining "
    "healthcare and socioeconomic data for provincial-level "
    "readmission forecasting, while highlighting the need "
    "for further research and validation."
)

# ==========================================
# 14. FILTERED DATA
# ==========================================

with st.expander("View Filtered Data"):

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

st.divider()

st.caption(
    "Data sources: Canadian Institute for Health Information "
    "(CIHI) and Statistics Canada."
)

st.caption(
    "Developed as an implementation-based data analytics project."
)
