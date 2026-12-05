# Tribely

### Every customer belongs to a tribe.

Tribely is a machine learning-powered customer segmentation platform that identifies customer groups based on purchasing behaviour and provides actionable business insights.

## Features

- Customer segmentation using Agglomerative Clustering.
- PCA-based dimensionality reduction.
- KNN-based assignment of new customers to existing segments.
- Customer tribe profiling.
- Historical marketing campaign response analysis.
- Interactive Streamlit dashboard.
- Business recommendations for each customer segment.

## Tech Stack

- Python
- Pandas
- NumPy
- Scikit-learn
- Streamlit
- Joblib
- Matplotlib
- Seaborn

## Machine Learning Architecture

1. Data preprocessing and feature engineering.
2. Categorical feature encoding.
3. Feature scaling.
4. PCA dimensionality reduction.
5. Agglomerative Clustering.
6. KNN surrogate classification.
7. Customer insights and business recommendations.

## Running Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```