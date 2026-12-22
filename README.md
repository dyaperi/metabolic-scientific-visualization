# Metabolic Syndrome Scientific Visualization Dashboard

## JIE42403 Scientific Visualization

An interactive Streamlit dashboard exploring
sociodemographic, lifestyle, dietary and clinical
indicators associated with metabolic syndrome
among adults in Johor, Malaysia.

## Data

- Original dataset: 481 observed respondents
- Augmented dataset: 500 records
- Synthetic records: 19

The 19 synthetic records are generated for
demonstration and robustness exploration.
They are not independent observed participants.

Primary scientific findings should use the
original 481 respondents.

## Features

- Interactive demographic prevalence charts
- Physical activity and eating speed analysis
- BMI histogram and box plot
- Glucose versus triglycerides scatter plot
- Spearman clinical correlation heatmap
- Sidebar filters and source transparency

## Data source

Iqbal et al. (2020), PLOS ONE.

https://doi.org/10.1371/journal.pone.0224054

## Run locally

Install dependencies:

    pip install -r requirements.txt

Launch the dashboard:

    streamlit run app.py
