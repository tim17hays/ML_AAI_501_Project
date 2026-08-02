# ML AAI 501 Final Project

## Human Activity Recognition From Smartphone Sensor Data

This project studies whether smartphone accelerometer and gyroscope features can accurately classify daily activities from the UCI Human Activity Recognition Using Smartphones dataset. It combines supervised learning for multiclass prediction with an unsupervised clustering component so the final project addresses both classification and structure discovery.

## Current Scope

The project currently includes:

- cached download of the official UCI HAR dataset for local reruns
- a tracked sample dataset for lightweight inspection and smoke tests
- reproducible loading of the train/test splits and metadata
- exploratory outputs for class balance and a PCA projection
- supervised model comparison across logistic regression, linear SVM, and random forest
- unsupervised clustering with k-means and external validation metrics
- saved figures, metrics tables, and a written summary
- a final notebook report that explains the problem, methods, results, and interpretation

## Project Structure

```text
ML_AAI_501_Project/
├── data/
│   ├── raw/
│   └── sample/
├── notebooks/
│   └── har_final_report.ipynb
├── outputs/
│   └── figures/
├── scripts/
│   ├── build_final_notebook.py
│   ├── create_sample_dataset.py
│   └── run_initial_analysis.py
├── src/
│   └── har_project/
│       ├── analysis.py
│       ├── data.py
│       └── __init__.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Dataset

- Source: UCI Machine Learning Repository
- Dataset: Human Activity Recognition Using Smartphones
- Instances: 10,299
- Features: 561 engineered time- and frequency-domain features
- Activities: walking, walking upstairs, walking downstairs, sitting, standing, laying

The project uses two dataset layers:

- `data/raw/uci_har_outer.zip`: locally cached full dataset archive for reruns, ignored by Git
- `data/sample/har_sample.csv`: tracked sample subset with 60 rows and all feature columns

## How To Run

From the project root:

```bash
python3 scripts/run_initial_analysis.py
```

This will:

1. download and cache the official dataset under `data/raw/` if it is not already present
2. train the initial supervised models
3. run the unsupervised clustering analysis
4. save figures and metrics under `outputs/`

To rebuild the tracked sample dataset:

```bash
python3 scripts/create_sample_dataset.py
```

To rebuild the final notebook skeleton:

```bash
python3 scripts/build_final_notebook.py
```

## Outputs

The main generated artifacts are:

- `outputs/model_comparison.csv`
- `outputs/best_model_classification_report.csv`
- `outputs/kmeans_metrics.json`
- `outputs/summary.md`
- `notebooks/har_final_report.ipynb`
- `outputs/figures/class_distribution.png`
- `outputs/figures/pca_activity_projection.png`
- `outputs/figures/best_model_confusion_matrix.png`
- `outputs/figures/kmeans_pca_clusters.png`
- `outputs/figures/random_forest_feature_importance.png`

## AI Use Disclosure

AI assistance was used to help scaffold the repository structure, draft analysis code, and organize the initial workflow. All code and project direction should be reviewed and understood before submission.
