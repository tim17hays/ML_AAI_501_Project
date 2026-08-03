# ML AAI 501 Final Project

## Human Activity Recognition From Smartphone Sensor Data

This individual project studies whether smartphone accelerometer and gyroscope features can classify six daily activities in the UCI Human Activity Recognition Using Smartphones dataset. It combines supervised classification, participant-grouped hyperparameter tuning, unsupervised clustering, dimensionality reduction, error analysis, and feature interpretation in one reproducible workflow.

## Submission Package

- `reports/har_final_project_paper.docx`: APA 7-style final paper
- `reports/har_final_project_paper.pdf`: PDF version of the final paper
- `presentation/har_final_project_presentation.pptx`: 16-slide presentation deck with speaker notes
- `presentation/har_presentation_script.md`: timed 23-27 minute narration script and source list
- `notebooks/har_final_report.ipynb`: executed analysis notebook with code, visuals, results, references, contributions, and AI disclosure
- `data/sample/har_sample.csv`: deterministic tracked sample with 60 rows and all feature columns

The remaining submission step is personal: record the 20-30 minute presentation, upload it to YouTube or Vimeo, and replace the recording-link note on slide 1 with the final URL.

## Project Structure

```text
ML_AAI_501_Project/
├── data/
│   ├── raw/                 # ignored local cache of the official archive
│   └── sample/              # tracked sample for inspection
├── notebooks/
│   └── har_final_report.ipynb
├── outputs/
│   ├── figures/
│   └── model and clustering metrics
├── presentation/
│   ├── har_final_project_presentation.pptx
│   └── har_presentation_script.md
├── reports/
│   ├── har_final_project_paper.docx
│   └── har_final_project_paper.pdf
├── scripts/
│   ├── build_final_notebook.py
│   ├── build_final_paper.py
│   ├── build_final_presentation.mjs
│   ├── create_sample_dataset.py
│   └── run_initial_analysis.py
├── src/har_project/
├── README.md
└── requirements.txt
```

## Dataset

The UCI dataset contains 10,299 labeled observation windows, 561 engineered time- and frequency-domain features, and six activities: walking, walking upstairs, walking downstairs, sitting, standing, and laying. The official train/test split separates participants so the supervised evaluation measures generalization to unseen people.

- `data/raw/uci_har_outer.zip`: local full-dataset cache, intentionally ignored by Git
- `data/sample/har_sample.csv`: tracked sample from both official splits

Source: [UCI Human Activity Recognition Using Smartphones](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones)

## Setup And Reproduction

Create and activate a Python environment, install the declared dependencies, and run from the repository root:

```bash
python3 -m pip install -r requirements.txt
python3 scripts/run_initial_analysis.py
jupyter nbconvert --to notebook --execute --inplace notebooks/har_final_report.ipynb
```

The first command-line analysis run downloads the official archive only when the ignored local cache is absent. It trains logistic regression, LinearSVC, and random forest baselines; tunes `C` for the two linear models with five-fold participant-grouped cross-validation; evaluates the selected configurations on the untouched official test split; runs k-means and PCA; and regenerates the CSV, JSON, Markdown, and PNG outputs.

Optional source-artifact rebuilds:

```bash
python3 scripts/create_sample_dataset.py
python3 scripts/build_final_notebook.py
python3 scripts/build_final_paper.py
```

The committed notebook is already executed, and the committed Word, PDF, and PowerPoint files are the submission-ready rendered artifacts. The presentation source builder uses the OpenAI artifact-tool runtime; graders do not need that runtime to open or evaluate the included `.pptx`.

## Results

Five-fold `GroupKFold` on the 21 training participants selected `C=0.1` for both LinearSVC and logistic regression. LinearSVC had the stronger selected CV macro F1 (`0.9364`) and was designated the final model before official test evaluation. Tuned LinearSVC reached `0.9620` accuracy and `0.9629` macro F1 on the nine untouched test participants, compared with `0.9626` baseline macro F1. Tuned logistic regression reached `0.9500` test macro F1, demonstrating that training-only tuning does not guarantee improvement on one test split. Sitting predicted as standing remains the main supervised error, and k-means has an adjusted Rand index of `0.4192`.

Primary generated outputs include:

- `outputs/model_comparison.csv`
- `outputs/hyperparameter_tuning_results.csv`
- `outputs/tuned_model_comparison.csv`
- `outputs/best_model_classification_report.csv`
- `outputs/best_model_confusion_matrix.csv`
- `outputs/best_model_class_f1.csv`
- `outputs/kmeans_metrics.json`
- `outputs/random_forest_feature_importance.csv`
- `outputs/summary.md`
- `outputs/figures/hyperparameter_tuning.png`
- `outputs/figures/tuned_model_comparison_macro_f1.png`
- all charts under `outputs/figures/`

## AI Use Disclosure

OpenAI Codex assisted with repository scaffolding, drafting and revising portions of the Python analysis code and explanatory prose, APA document formatting, and presentation layout and speaker-note organization. The official UCI archive and labels were not generated or altered by AI, and all reported metrics and figures were produced by executing the repository code against that dataset. The analysis was rerun, outputs were cross-checked across the notebook, paper, and slides, citations were checked against their source pages, and the project author remains responsible for understanding, validating, presenting, and submitting the work.
