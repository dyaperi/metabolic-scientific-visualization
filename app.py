
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Metabolic Syndrome Dashboard",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent / "data"

@st.cache_data
def load_dataset(dataset_name):

    if dataset_name == "Original (481 respondents)":
        filename = "mets_dashboard_original_481.csv"
    else:
        filename = "mets_dashboard_augmented_500.csv"

    df = pd.read_csv(DATA_DIR / filename)

    required = [
        "sr_no",
        "data_source",
        "mets_harmonized",
        "mets_status",
        "ethnicity_label",
        "gender_label",
        "age_group_label",
        "education_label",
        "activity_label",
        "eating_speed_label"
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    return df

# --------------------------------------------------
# SIDEBAR: DATASET SELECTION
# --------------------------------------------------

st.sidebar.title("Dashboard Controls")

dataset_choice = st.sidebar.radio(
    "Select Dataset",
    [
        "Original (481 respondents)",
        "Augmented (500 records)"
    ],
    index=0
)

df = load_dataset(dataset_choice)

# --------------------------------------------------
# SOURCE TRANSPARENCY
# --------------------------------------------------

if dataset_choice == "Original (481 respondents)":

    st.sidebar.success(
        "Original study data: 481 observed respondents."
    )

else:

    st.sidebar.warning(
        "Augmented data contains 481 original "
        "respondents and 19 synthetic records."
    )

# --------------------------------------------------
# INTERACTIVE FILTERS
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.subheader("Participant Filters")

filter_settings = [
    ("Ethnicity", "ethnicity_label"),
    ("Gender", "gender_label"),
    ("Age Group", "age_group_label"),
    ("Education Level", "education_label"),
    ("Physical Activity", "activity_label"),
    ("Eating Speed", "eating_speed_label")
]

filtered_df = df.copy()

for filter_name, column_name in filter_settings:

    options = sorted(
        df[column_name].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        filter_name,
        options=options,
        default=options,
        key=f"filter_{column_name}"
    )

    filtered_df = filtered_df[
        filtered_df[column_name].isin(selected)
    ]

# Retain demographic/lifestyle-filtered respondents
# before the separate MetS Status filter is applied.
# This preserves the correct prevalence denominator.
prevalence_df = filtered_df.copy()

# MetS status filter
st.sidebar.divider()

mets_filter = st.sidebar.selectbox(
    "MetS Status",
    [
        "All Respondents",
        "With MetS",
        "Without MetS"
    ]
)

if mets_filter != "All Respondents":

    filtered_df = filtered_df[
        filtered_df["mets_status"] == mets_filter
    ]

# --------------------------------------------------
# MAIN DASHBOARD HEADER
# --------------------------------------------------

st.title("Metabolic Syndrome Dashboard")

st.caption(
    "Scientific Visualization of Sociodemographic, "
    "Lifestyle, Dietary and Clinical Indicators "
    "Among Adults in Johor, Malaysia"
)

# --------------------------------------------------
# DATA SOURCE NOTICE
# --------------------------------------------------

if dataset_choice == "Original (481 respondents)":

    st.info(
        "Primary scientific analysis uses the 481 "
        "original observed respondents from "
        "Iqbal et al. (2020)."
    )

else:

    st.warning(
        "SYNTHETIC DATA NOTICE: This dashboard "
        "currently includes 19 synthetic records "
        "generated for demonstration and robustness "
        "exploration. They are not independent "
        "observed study participants. "
        "Use the original dataset for primary "
        "scientific conclusions."
    )

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

total_respondents = len(filtered_df)

mets_cases = int(
    filtered_df["mets_harmonized"].sum()
)

mets_prevalence = (
    mets_cases / total_respondents * 100
    if total_respondents > 0
    else 0
)

original_count = int(
    filtered_df["data_source"].eq("Original").sum()
)

synthetic_count = int(
    filtered_df["data_source"].eq("Synthetic").sum()
)

st.subheader("Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Filtered Records",
        f"{total_respondents:,}"
    )

with col2:
    st.metric(
        "MetS Cases",
        f"{mets_cases:,}"
    )

with col3:
    st.metric(
        "MetS Prevalence",
        f"{mets_prevalence:.2f}%"
        if total_respondents > 0 else "N/A"
    )

st.caption(
    f"Current selection: {original_count} original "
    f"and {synthetic_count} synthetic records."
)

if mets_filter != "All Respondents":

    st.caption(
        "Note: MetS Status filtering changes the "
        "denominator. The displayed prevalence "
        "is within the selected subset."
    )

# --------------------------------------------------
# FILTERED DATA PREVIEW
# --------------------------------------------------

st.divider()

st.subheader("Filtered Dataset Preview")

if filtered_df.empty:

    st.warning(
        "No respondents match the selected filters. "
        "Please adjust the sidebar selections."
    )

else:

    preview_columns = [
        "sr_no",
        "data_source",
        "ethnicity_label",
        "gender_label",
        "age_group_label",
        "education_label",
        "activity_label",
        "eating_speed_label",
        "mets_status"
    ]

    st.dataframe(
        filtered_df[preview_columns].rename(columns={
            "sr_no": "Respondent ID",
            "data_source": "Data Source",
            "ethnicity_label": "Ethnicity",
            "gender_label": "Gender",
            "age_group_label": "Age Group",
            "education_label": "Education Level",
            "activity_label": "Physical Activity",
            "eating_speed_label": "Eating Speed",
            "mets_status": "MetS Status"
        }),
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# INTERACTIVE ETHNICITY VISUALIZATION
# --------------------------------------------------

st.divider()
st.subheader("MetS Prevalence by Ethnicity")

# Use demographics/lifestyle filters, but not
# the separate MetS Status filter.
ethnicity_data = prevalence_df.copy()

if ethnicity_data.empty:

    st.info(
        "No respondents match the selected demographic "
        "or lifestyle filters."
    )

else:

    ethnicity_summary = (
        ethnicity_data
        .groupby("ethnicity_label")["mets_harmonized"]
        .agg(total="count", cases="sum")
        .reset_index()
    )

    ethnicity_summary["prevalence"] = (
        ethnicity_summary["cases"]
        / ethnicity_summary["total"] * 100
    )

    # Consistent ethnicity order
    ethnicity_order = ["Malay", "Chinese", "Indian"]

    ethnicity_summary["ethnicity_label"] = (
        pd.Categorical(
            ethnicity_summary["ethnicity_label"],
            categories=ethnicity_order,
            ordered=True
        )
    )

    ethnicity_summary = (
        ethnicity_summary
        .sort_values("ethnicity_label")
    )

    fig = px.bar(
        ethnicity_summary,
        x="ethnicity_label",
        y="prevalence",
        text="prevalence",
        custom_data=["total", "cases"],
        color_discrete_sequence=["#0D9488"],
        labels={
            "ethnicity_label": "Ethnicity",
            "prevalence": "MetS Prevalence (%)"
        },
        title="Metabolic Syndrome Prevalence by Ethnicity",
        category_orders={
            "ethnicity_label": ethnicity_order
        }
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "MetS prevalence: %{y:.2f}%<br>"
            "Respondents: %{customdata[0]}<br>"
            "MetS cases: %{customdata[1]}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        yaxis_range=[0, 100],
        showlegend=False,
        template="plotly_white",
        height=460,
        margin=dict(t=65, b=50)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Prevalence is calculated within each ethnicity "
        "after demographic and lifestyle filtering. "
        "The MetS Status filter does not change these "
        "prevalence denominators."
    )

# --------------------------------------------------

# --------------------------------------------------
# INTERACTIVE DEMOGRAPHIC VISUALIZATIONS
# --------------------------------------------------

st.divider()
st.subheader("Demographic MetS Prevalence")

st.caption(
    "Charts respond to demographic and lifestyle "
    "filters. MetS Status selection does not change "
    "the prevalence denominators."
)

# Chart configuration:
# (Chart title, dataset column, category order)

demographic_charts = [
    (
        "MetS Prevalence by Age Group",
        "age_group_label",
        ["<40", "40–49", "50–59", "60+"]
    ),
    (
        "MetS Prevalence by Gender",
        "gender_label",
        ["Male", "Female"]
    ),
    (
        "MetS Prevalence by Education Level",
        "education_label",
        ["Primary or Lower", "Secondary", "Tertiary"]
    )
]

# Display charts in separate tabs
tab_age, tab_gender, tab_education = st.tabs(
    ["Age Group", "Gender", "Education"]
)

tabs = [tab_age, tab_gender, tab_education]

for tab, (chart_title, group_col, group_order) in zip(
    tabs, demographic_charts
):

    with tab:

        # Use shared demographic/lifestyle-filtered data.
        # Exclude the separate MetS Status filter.
        chart_df = prevalence_df.copy()

        if chart_df.empty:

            st.info(
                "No respondents match the selected filters."
            )

        else:

            summary = (
                chart_df.groupby(group_col)["mets_harmonized"]
                .agg(
                    total="count",
                    cases="sum"
                )
                .reset_index()
            )

            # Within-group prevalence
            summary["prevalence"] = (
                summary["cases"]
                / summary["total"] * 100
            )

            # Preserve meaningful category order
            summary[group_col] = pd.Categorical(
                summary[group_col],
                categories=group_order,
                ordered=True
            )

            summary = (
                summary.sort_values(group_col)
                .reset_index(drop=True)
            )

            # Interactive Plotly chart
            fig = px.bar(
                summary,
                x=group_col,
                y="prevalence",
                text="prevalence",
                custom_data=["total", "cases"],
                color_discrete_sequence=["#0D9488"],
                category_orders={
                    group_col: group_order
                },
                labels={
                    group_col: chart_title.replace(
                        "MetS Prevalence by ", ""
                    ),
                    "prevalence": "MetS Prevalence (%)"
                },
                title=chart_title
            )

            # Percentage labels and hover details
            fig.update_traces(
                texttemplate="%{text:.2f}%",
                textposition="outside",
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "MetS prevalence: %{y:.2f}%<br>"
                    "Respondents: %{customdata[0]}<br>"
                    "MetS cases: %{customdata[1]}"
                    "<extra></extra>"
                )
            )

            fig.update_layout(
                template="plotly_white",
                showlegend=False,
                height=450,
                yaxis_range=[0, 100],
                margin=dict(
                    t=65,
                    b=50,
                    l=50,
                    r=35
                )
            )

            # Display interactive chart
            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Show values behind the visualization
            with st.expander("View summary data"):

                st.dataframe(
                   summary[
                        [group_col, "total", "cases", "prevalence"]
                    ]
                    .rename(columns={
                        group_col: chart_title.replace(
                            "MetS Prevalence by ", ""
                        ),
                        "total": "Total Respondents",
                        "cases": "MetS Cases",
                        "prevalence": "MetS Prevalence (%)"
                    })
                    .round(2),
                    use_container_width=True,
                    hide_index=True
                )

# --------------------------------------------------

# --------------------------------------------------
# INTERACTIVE LIFESTYLE AND DIETARY VISUALIZATIONS
# --------------------------------------------------

st.divider()
st.subheader("Lifestyle and Dietary Analysis")

st.caption(
    "Each bar shows MetS and non-MetS proportions "
    "within an activity or eating-speed category. "
    "Demographic/lifestyle filters are applied, "
    "but the MetS Status filter is excluded."
)

# Create reusable 100% stacked chart function
def plot_100_stacked(data, group_col, group_order, title):

    if data.empty:
        st.info("No respondents match the selected filters.")
        return

    # Calculate group counts from the full
    # demographic/lifestyle-filtered subset
    summary = (
        data.groupby(group_col)["mets_harmonized"]
        .agg(
            total="count",
            mets_cases="sum"
        )
        .reset_index()
    )

    # Count respondents without MetS
    summary["non_mets"] = (
        summary["total"] - summary["mets_cases"]
    )

    # Percentages use the total within each category
    summary["mets_pct"] = (
        summary["mets_cases"] / summary["total"] * 100
    )

    summary["non_mets_pct"] = (
        summary["non_mets"] / summary["total"] * 100
    )

    # Validation: each category totals 100%
    assert (
        (summary["mets_pct"] + summary["non_mets_pct"] - 100)
        .abs()
        .lt(1e-8)
        .all()
    )

    # Preserve category order
    summary[group_col] = pd.Categorical(
        summary[group_col],
        categories=group_order,
        ordered=True
    )

    summary = (
        summary.sort_values(group_col)
        .reset_index(drop=True)
    )

    categories = summary[group_col].astype(str).tolist()

    fig = go.Figure()

    # With MetS (orange)
    fig.add_trace(
        go.Bar(
            name="With MetS",
            y=categories,
            x=summary["mets_pct"],
            orientation="h",
            marker_color="#C2410C",
            text=[
                f"{p:.1f}%"
                for p in summary["mets_pct"]
            ],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(color="white"),
            customdata=[
                [int(c), int(n)]
                for c, n in zip(
                    summary["mets_cases"],
                    summary["total"]
                )
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Status: With MetS<br>"
                "Percentage: %{x:.2f}%<br>"
                "Cases: %{customdata[0]}<br>"
                "Group size: %{customdata[1]}"
                "<extra></extra>"
            )
        )
    )

    # Without MetS (teal)
    fig.add_trace(
        go.Bar(
            name="Without MetS",
            y=categories,
            x=summary["non_mets_pct"],
            orientation="h",
            marker_color="#0D9488",
            text=[
                f"{p:.1f}%"
                for p in summary["non_mets_pct"]
            ],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(color="white"),
            customdata=[
                [int(c), int(n)]
                for c, n in zip(
                    summary["non_mets"],
                    summary["total"]
                )
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Status: Without MetS<br>"
                "Percentage: %{x:.2f}%<br>"
                "Respondents: %{customdata[0]}<br>"
                "Group size: %{customdata[1]}"
                "<extra></extra>"
            )
        )
    )

    # Plot styling
    fig.update_layout(
        title=title,
        barmode="stack",
        template="plotly_white",
        height=430,
        xaxis=dict(
            title="Proportion of Respondents (%)",
            range=[0, 100],
            ticksuffix="%"
        ),
        yaxis=dict(
            title="",
            categoryorder="array",
            categoryarray=group_order[::-1]
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.2,
            xanchor="center",
            x=0.5
        ),
        margin=dict(
            l=60,
            r=30,
            t=70,
            b=90
        ),
        uniformtext=dict(
            minsize=10,
            mode="hide"
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Display sample sizes for each category
    count_details = " | ".join(
        f"{row[group_col]}: n={int(row['total'])}"
        for _, row in summary.iterrows()
    )

    st.caption(
        f"Group sample sizes — {count_details}. "
        "Percentages are calculated within each category."
    )

    # Group sample sizes and proportions
    with st.expander("View counts and percentages"):
        st.dataframe(
            summary[
                [
                    group_col,
                    "total",
                    "mets_cases",
                    "non_mets",
                    "mets_pct",
                    "non_mets_pct"
                ]
            ].rename(columns={
                group_col: (
                    "Physical Activity"
                    if group_col == "activity_label"
                    else "Eating Speed"
                ),
                "total": "Total Respondents",
                "mets_cases": "With MetS (n)",
                "non_mets": "Without MetS (n)",
                "mets_pct": "With MetS (%)",
                "non_mets_pct": "Without MetS (%)"
            }).round(2),
            use_container_width=True,
            hide_index=True
        )

# Two dashboard tabs
tab_activity, tab_eating = st.tabs(
    ["Physical Activity", "Eating Speed"]
)

with tab_activity:

    plot_100_stacked(
        data=prevalence_df,
        group_col="activity_label",
        group_order=["Low", "Moderate", "High"],
        title="MetS Status by Physical Activity Level"
    )

with tab_eating:

    plot_100_stacked(
        data=prevalence_df,
        group_col="eating_speed_label",
        group_order=["Not Fast", "Fast"],
        title="MetS Status by Eating Speed"
    )

st.caption(
    "Data source: Iqbal et al. (2020). "
    "All percentages are normalized within each "
    "category. Augmented mode contains synthetic "
    "records and is intended for demonstration."
)

# --------------------------------------------------

# --------------------------------------------------
# INTERACTIVE BMI CLINICAL VISUALIZATIONS
# --------------------------------------------------

import numpy as np

st.divider()
st.subheader("BMI Distribution by MetS Status")

st.caption(
    "Interactive clinical analysis using recorded BMI. "
    "Demographic/lifestyle filters apply, but the "
    "MetS Status filter is excluded to preserve "
    "both groups for comparison."
)

# Use the correct filtered dataset
bmi_data = prevalence_df.copy()

# Validate required measurements
required_bmi = [
    "f6bmi", "f4ht", "f5wt", "mets_status"
]

assert all(
    col in bmi_data.columns for col in required_bmi
)

# Convert BMI, height and weight to numeric
for col in ["f6bmi", "f4ht", "f5wt"]:
    bmi_data[col] = pd.to_numeric(
        bmi_data[col], errors="coerce"
    )

# Exclude missing/invalid measurements from plotting
valid_bmi = (
    bmi_data["f6bmi"].notna()
    & bmi_data["f4ht"].gt(0)
    & bmi_data["f5wt"].gt(0)
)

excluded_count = int((~valid_bmi).sum())

bmi_data = bmi_data.loc[valid_bmi].copy()

if excluded_count:
    st.warning(
        f"{excluded_count} records have missing or "
        "invalid BMI, height or weight measurements "
        "and were excluded from these charts."
    )

if bmi_data.empty:

    st.info(
        "No valid BMI observations match "
        "the selected filters."
    )

else:

    # Calculate BMI consistency flags
    # Detect unit using the original dataset convention
    height_is_cm = pd.to_numeric(
        df["f4ht"], errors="coerce"
    ).median() > 3

    if height_is_cm:
        bmi_data["height_m"] = bmi_data["f4ht"] / 100
    else:
        bmi_data["height_m"] = bmi_data["f4ht"]

    bmi_data["bmi_calculated"] = (
        bmi_data["f5wt"] /
        bmi_data["height_m"].pow(2)
    )

    bmi_data["bmi_difference"] = (
        bmi_data["f6bmi"] -
        bmi_data["bmi_calculated"]
    ).abs()

    bmi_data["bmi_flag"] = (
        bmi_data["bmi_difference"] > 0.20
    )

    flagged_count = int(bmi_data["bmi_flag"].sum())

    # BMI audit warning
    st.warning(
        f"BMI Data Quality: {flagged_count} of "
        f"{len(bmi_data)} selected records have "
        "recorded-versus-calculated BMI discrepancies "
        "greater than 0.20 kg/m². Flagged records "
        "are retained, not automatically corrected."
    )

    # Separate MetS groups
    bmi_order = ["Without MetS", "With MetS"]

    bmi_colors = {
        "Without MetS": "#0D9488",
        "With MetS": "#C2410C"
    }

    # Summary statistics
    bmi_summary = (
        bmi_data.groupby("mets_status")["f6bmi"]
        .agg(
            n="count",
            mean="mean",
            median="median",
            std="std"
        )
        .reindex(bmi_order)
    )

    bmi_summary["q1"] = (
        bmi_data.groupby("mets_status")["f6bmi"]
        .quantile(0.25)
    )

    bmi_summary["q3"] = (
        bmi_data.groupby("mets_status")["f6bmi"]
        .quantile(0.75)
    )

    bmi_summary["iqr"] = (
        bmi_summary["q3"] - bmi_summary["q1"]
    )

    # Display medians
    col_a, col_b = st.columns(2)

    with col_a:
        value = bmi_summary.loc[
            "Without MetS", "median"
        ]

        st.metric(
            "Median BMI — Without MetS",
            f"{value:.2f} kg/m²"
            if pd.notna(value) else "N/A"
        )

    with col_b:
        value = bmi_summary.loc[
            "With MetS", "median"
        ]

        st.metric(
            "Median BMI — With MetS",
            f"{value:.2f} kg/m²"
            if pd.notna(value) else "N/A"
        )

    # Interactive chart tabs
    bmi_hist_tab, bmi_box_tab = st.tabs(
        ["BMI Histogram", "BMI Box Plot"]
    )

    # ----------------------------------------------
    # TAB 1: DENSITY HISTOGRAM
    # ----------------------------------------------

    with bmi_hist_tab:

        fig_hist = go.Figure()

        # Identical 2 kg/m² bins across groups
        bin_start = float(
            np.floor(bmi_data["f6bmi"].min() / 2) * 2
        )

        bin_end = float(
            np.ceil(bmi_data["f6bmi"].max() / 2) * 2
            + 2
        )

        for group in bmi_order:

            subset = bmi_data.loc[
                bmi_data["mets_status"] == group,
                "f6bmi"
            ]

            if subset.empty:
                continue

            fig_hist.add_trace(
                go.Histogram(
                    x=subset,
                    name=f"{group} (n={len(subset)})",
                    xbins=dict(
                        start=bin_start,
                        end=bin_end,
                        size=2
                    ),
                    histnorm="probability density",
                    marker_color=bmi_colors[group],
                    opacity=0.58,
                    hovertemplate=(
                        "BMI bin: %{x}<br>"
                        "Density: %{y:.3f}"
                        "<extra>%{fullData.name}</extra>"
                    )
                )
            )

            group_median = subset.median()

            fig_hist.add_vline(
                x=float(group_median),
                line_color=bmi_colors[group],
                line_dash="dash",
                line_width=2
            )

        fig_hist.update_layout(
            title="Recorded BMI Density by MetS Status",
            xaxis_title="BMI (kg/m²)",
            yaxis_title="Probability Density",
            barmode="overlay",
            template="plotly_white",
            height=480,
            legend=dict(orientation="h", y=-0.3),
            margin=dict(t=65, b=105)
        )

        st.plotly_chart(
            fig_hist,
            use_container_width=True
        )

        st.caption(
            "Dashed lines indicate group medians. "
            "Each group is density-normalized to "
            "support comparisons of unequal sample sizes."
        )

    # ----------------------------------------------
    # TAB 2: BMI BOX PLOT
    # ----------------------------------------------

    with bmi_box_tab:

        fig_box = go.Figure()

        for group in bmi_order:

            subset = bmi_data.loc[
                bmi_data["mets_status"] == group,
                "f6bmi"
            ]

            if subset.empty:
                continue

            fig_box.add_trace(
                go.Box(
                    y=subset,
                    name=f"{group} (n={len(subset)})",
                    marker_color=bmi_colors[group],
                    fillcolor=bmi_colors[group],
                    opacity=0.70,
                    boxpoints="outliers",
                    quartilemethod="linear",
                    line=dict(color="#374151"),
                    hovertemplate=(
                        "BMI: %{y:.2f} kg/m²"
                        "<extra>%{fullData.name}</extra>"
                    )
                )
            )

        fig_box.update_layout(
            title="Recorded BMI Box Plot by MetS Status",
            yaxis_title="BMI (kg/m²)",
            xaxis_title="MetS Status",
            template="plotly_white",
            height=480,
            showlegend=False,
            margin=dict(t=65, b=65)
        )

        st.plotly_chart(
            fig_box,
            use_container_width=True
        )

        st.caption(
            "Boxes summarize quartiles and medians. "
            "Points beyond the 1.5×IQR whiskers are "
            "potential statistical outliers, not "
            "necessarily BMI audit discrepancies."
        )

    # Summary table for both visualizations
    with st.expander("View BMI Summary Statistics"):
        st.dataframe(
            bmi_summary.reset_index().rename(columns={
                "mets_status": "MetS Status",
                "n": "Respondents",
                "mean": "Mean BMI",
                "median": "Median BMI",
                "std": "Standard Deviation",
                "q1": "Q1",
                "q3": "Q3",
                "iqr": "Interquartile Range"
            }).round(2),
            use_container_width=True,
            hide_index=True
        )

# --------------------------------------------------

# --------------------------------------------------
# INTERACTIVE CLINICAL SCATTER AND CORRELATION HEATMAP
# --------------------------------------------------

st.divider()
st.subheader("Clinical Relationships")

st.caption(
    "Clinical relationships are exploratory. "
    "Demographic/lifestyle filters apply; the separate "
    "MetS Status filter is excluded to preserve "
    "both comparison groups."
)

clinical_plot_df = prevalence_df.copy()

# Eight continuous variables
clinical_vars = {
    "age": "Age",
    "f6bmi": "BMI",
    "f7wstcir": "Waist Circ.",
    "f1sbp": "Systolic BP",
    "f2dbp": "Diastolic BP",
    "g1fbs": "Glucose",
    "g4tg": "Triglycerides",
    "g5hdl": "HDL"
}

required_clinical = (
    list(clinical_vars.keys()) + ["mets_status"]
)

assert all(
    col in clinical_plot_df.columns
    for col in required_clinical
)

# Convert clinical measurements to numerical values
for col in clinical_vars:
    clinical_plot_df[col] = pd.to_numeric(
        clinical_plot_df[col],
        errors="coerce"
    )

tab_scatter, tab_heatmap = st.tabs(
    ["Glucose vs Triglycerides", "Correlation Heatmap"]
)

# ----------------------------------------------
# TAB 1: GLUCOSE VS TRIGLYCERIDES SCATTER
# ----------------------------------------------

with tab_scatter:


    scatter_data = clinical_plot_df.dropna(
        subset=["g1fbs", "g4tg", "mets_status"]
    ).copy()

    if scatter_data.empty:

        st.info(
            "No valid clinical observations match "
            "the selected filters."
        )

    else:

        fig_scatter = go.Figure()

        group_styles = [
            ("Without MetS", "#0D9488", "circle"),
            ("With MetS", "#C2410C", "diamond")
        ]

        for group, color, marker in group_styles:

            subset = scatter_data.loc[
                scatter_data["mets_status"] == group
            ]

            if subset.empty:
                continue

            fig_scatter.add_trace(
                go.Scatter(
                    x=subset["g1fbs"],
                    y=subset["g4tg"],
                    mode="markers",
                    name=f"{group} (n={len(subset)})",
                    marker=dict(
                        color=color,
                        symbol=marker,
                        size=9,
                        opacity=0.65,
                        line=dict(
                            color="white",
                            width=0.5
                        )
                    ),
                    hovertemplate=(
                        f"<b>{group}</b><br>"
                        "Glucose: %{x:.2f} mmol/L<br>"
                        "Triglycerides: %{y:.2f} mmol/L"
                        "<extra></extra>"
                    )
                )
            )

        fig_scatter.update_layout(
            title=(
                "Fasting Blood Glucose vs Triglycerides"
            ),
            xaxis_title=(
                "Fasting Blood Glucose (mmol/L)"
            ),
            yaxis_title="Triglycerides (mmol/L)",
            template="plotly_white",
            height=510,
            legend=dict(
                orientation="h",
                y=-0.28,
                x=0.5,
                xanchor="center"
            ),
            margin=dict(
                t=65,
                b=100,
                l=65,
                r=35
            )
        )

        fig_scatter.update_xaxes(rangemode="tozero")
        fig_scatter.update_yaxes(rangemode="tozero")

        st.plotly_chart(
            fig_scatter,
            use_container_width=True
        )

        st.caption(
            f"Observations displayed: {len(scatter_data)}. "
            "Each point represents one record. "
            "Correlations do not establish causality."
        )

# ----------------------------------------------
# TAB 2: SPEARMAN CORRELATION HEATMAP
# ----------------------------------------------

with tab_heatmap:


    corr_data = clinical_plot_df[
        list(clinical_vars.keys())
    ].copy()

    # Require complete observations for this matrix,
    # ensuring all coefficients use the same respondents.
    corr_data = corr_data.dropna()

    n_corr = len(corr_data)

    if n_corr < 3:

        st.info(
            "At least 3 complete observations are "
            "required for correlation analysis."
        )

    elif (corr_data.nunique() < 2).any():

        st.info(
            "At least one clinical variable is "
            "constant within this selection, "
            "so a complete correlation matrix "
            "cannot be calculated."
        )

    else:

        # Spearman rank correlation
        corr_matrix = corr_data.corr(
            method="spearman"
        )

        corr_matrix = corr_matrix.rename(
            index=clinical_vars,
            columns=clinical_vars
        )

        fig_heatmap = go.Figure(
            data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns.tolist(),
                y=corr_matrix.index.tolist(),
                zmin=-1,
                zmax=1,
                zmid=0,
                colorscale="RdBu",
                reversescale=True,
                colorbar=dict(
                    title="Spearman ρ"
                ),
                text=corr_matrix.round(2).values,
                texttemplate="%{text:.2f}",
                textfont=dict(size=11),
                hovertemplate=(
                    "<b>%{y}</b> vs <b>%{x}</b><br>"
                    "Spearman ρ: %{z:.3f}"
                    "<extra></extra>"
                )
            )
        )

        fig_heatmap.update_layout(
            title=(
                "Spearman Correlation Among "
                "Clinical Indicators"
            ),
            template="plotly_white",
            height=650,
            xaxis=dict(
                tickangle=-35,
                side="bottom"
            ),
            yaxis=dict(
                autorange="reversed"
            ),
            margin=dict(
                t=75,
                b=110,
                l=110,
                r=50
            )
        )

        st.plotly_chart(
            fig_heatmap,
            use_container_width=True
        )

        st.caption(
            f"Complete observations: n = {n_corr}. "
            "Spearman correlation measures monotonic "
            "association, not causality. "
            "Recorded BMI values are retained."
        )

        with st.expander(
            "View Spearman Correlation Matrix"
        ):

            st.dataframe(
                corr_matrix.round(3),
                use_container_width=True
            )

            st.caption(
                "Values range from -1 to +1. "
                "Statistical significance was not "
                "tested in this visualization."
            )

# --------------------------------------------------
# CLINICAL DATA SOURCE NOTE
# --------------------------------------------------

st.caption(
    "Source: Iqbal et al. (2020), PLOS ONE. "
    "Original dataset: 481 observed respondents. "
    "Augmented mode: 481 original + 19 synthetic records."
)

# --------------------------------------------------
# DATA SOURCE CITATION
# --------------------------------------------------

st.divider()

st.caption(
    "Data source: Iqbal et al. (2020), "
    "PLOS ONE. DOI: 10.1371/journal.pone.0224054"
)
