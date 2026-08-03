from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import tempfile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MPL_DIR = Path(tempfile.gettempdir()) / "ml_aai_501_project_matplotlib"
MPL_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_DIR))

SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from har_project.analysis import (  # noqa: E402
    build_model_comparison,
    configure_plotting,
    run_kmeans_analysis,
    save_class_distribution,
    save_class_f1_scores,
    save_confusion_matrix,
    save_model_comparison,
    save_pca_projection,
    save_random_forest_importance,
    save_tuning_curve,
    train_supervised_models,
    tune_linear_models,
)
from har_project.data import ACTIVITY_LABELS, load_har_splits  # noqa: E402


def ensure_output_dirs() -> tuple[Path, Path]:
    output_dir = ROOT / "outputs"
    figure_dir = output_dir / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)
    return output_dir, figure_dir


def write_summary(
    output_path: Path,
    tuned_comparison: pd.DataFrame,
    tuning_results: pd.DataFrame,
    final_model_name: str,
    kmeans_metrics: dict[str, float],
    feature_importance: pd.DataFrame,
    dataset_shape: tuple[int, int],
) -> None:
    rounded = tuned_comparison.copy()
    for column in ["accuracy", "macro_precision", "macro_recall", "macro_f1"]:
        rounded[column] = rounded[column].map(lambda value: f"{value:.4f}")
    header = "| " + " | ".join(rounded.columns) + " |"
    separator = "| " + " | ".join(["---"] * len(rounded.columns)) + " |"
    rows = [
        "| " + " | ".join(str(row[column]) for column in rounded.columns) + " |"
        for _, row in rounded.iterrows()
    ]
    metrics_md = "\n".join([header, separator, *rows])
    top_features = ", ".join(feature_importance["feature"].head(5).tolist())
    kmeans_lines = "\n".join(
        f"- {name.replace('_', ' ').title()}: {value:.4f}" for name, value in kmeans_metrics.items()
    )
    selected_settings = tuning_results[tuning_results["selected"]].sort_values(
        "mean_cv_macro_f1",
        ascending=False,
    )
    tuning_lines = "\n".join(
        f"- {row.model}: C={row.C:g}, grouped CV macro F1={row.mean_cv_macro_f1:.4f}"
        for row in selected_settings.itertuples()
    )

    summary = f"""# HAR Project Summary

## Dataset

- Combined observations: {dataset_shape[0]}
- Engineered features: {dataset_shape[1]}
- Activity classes: {len(ACTIVITY_LABELS)}

## Supervised Model Comparison

Final tuned model: **{final_model_name}**

{metrics_md}

## Subject-Grouped Hyperparameter Tuning

Five-fold GroupKFold kept each training participant within one validation fold. The official test participants were not used to select hyperparameters.

{tuning_lines}

## Unsupervised K-Means Metrics

{kmeans_lines}

## Early Interpretation Notes

- The final tuned model was **{final_model_name}**.
- The clustering results provide an additional check on whether the feature space naturally separates the labeled activities.
- The most influential random forest features in this run included: {top_features}.
- The tuning experiment was intentionally modest; broader nested tuning and external validation remain future work.
"""

    output_path.write_text(summary, encoding="utf-8")


def main() -> None:
    configure_plotting()
    output_dir, figure_dir = ensure_output_dirs()

    splits = load_har_splits(ROOT)
    feature_names = splits.X_train.columns.tolist()

    save_class_distribution(
        splits.y_train,
        splits.y_test,
        ACTIVITY_LABELS,
        figure_dir / "class_distribution.png",
    )
    save_pca_projection(
        splits.X_all,
        splits.y_all,
        ACTIVITY_LABELS,
        figure_dir / "pca_activity_projection.png",
    )

    runs = train_supervised_models(splits.X_train, splits.y_train, splits.X_test, splits.y_test)
    model_comparison = build_model_comparison(runs)
    model_comparison.to_csv(output_dir / "model_comparison.csv", index=False)
    save_model_comparison(
        model_comparison,
        figure_dir / "model_comparison_macro_f1.png",
    )

    tuning = tune_linear_models(
        splits.X_train,
        splits.y_train,
        splits.subject_train,
        splits.X_test,
        splits.y_test,
    )
    tuning.cv_results.to_csv(output_dir / "hyperparameter_tuning_results.csv", index=False)
    save_tuning_curve(
        tuning.cv_results,
        figure_dir / "hyperparameter_tuning.png",
    )

    tuned_comparison = build_model_comparison([*runs, *tuning.runs])
    tuned_comparison.to_csv(output_dir / "tuned_model_comparison.csv", index=False)
    save_model_comparison(
        tuned_comparison,
        figure_dir / "tuned_model_comparison_macro_f1.png",
    )

    selected_settings = tuning.cv_results[tuning.cv_results["selected"]]
    selected_family = selected_settings.sort_values(
        "mean_cv_macro_f1",
        ascending=False,
    ).iloc[0]["model"]
    best_run = next(
        run for run in tuning.runs if run.name == f"Tuned {selected_family}"
    )

    best_run.report.to_csv(output_dir / "best_model_classification_report.csv")
    confusion_matrix_df = save_confusion_matrix(
        splits.y_test,
        best_run.predictions,
        ACTIVITY_LABELS,
        title=f"{best_run.name} Confusion Matrix",
        output_path=figure_dir / "best_model_confusion_matrix.png",
    )
    confusion_matrix_df.to_csv(output_dir / "best_model_confusion_matrix.csv")
    class_f1 = save_class_f1_scores(
        best_run.report,
        ACTIVITY_LABELS,
        figure_dir / "best_model_class_f1.png",
    )
    class_f1.to_csv(output_dir / "best_model_class_f1.csv", index=False)

    feature_importance = save_random_forest_importance(
        runs,
        feature_names,
        figure_dir / "random_forest_feature_importance.png",
    )
    feature_importance.to_csv(output_dir / "random_forest_feature_importance.csv", index=False)

    kmeans_metrics = run_kmeans_analysis(
        splits.X_all,
        splits.y_all,
        ACTIVITY_LABELS,
        figure_dir / "kmeans_pca_clusters.png",
    )
    (output_dir / "kmeans_metrics.json").write_text(
        json.dumps(kmeans_metrics, indent=2),
        encoding="utf-8",
    )

    write_summary(
        output_path=output_dir / "summary.md",
        tuned_comparison=tuned_comparison,
        tuning_results=tuning.cv_results,
        final_model_name=best_run.name,
        kmeans_metrics=kmeans_metrics,
        feature_importance=feature_importance,
        dataset_shape=splits.X_all.shape,
    )

    print("HAR analysis and grouped tuning complete.")
    print(tuned_comparison.to_string(index=False))
    print("\nSelected hyperparameters:")
    print(selected_settings.to_string(index=False))
    print(f"Final model: {best_run.name}")
    print(json.dumps(kmeans_metrics, indent=2))


if __name__ == "__main__":
    main()
