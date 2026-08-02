from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    adjusted_rand_score,
    classification_report,
    completeness_score,
    confusion_matrix,
    f1_score,
    homogeneity_score,
    normalized_mutual_info_score,
    precision_score,
    recall_score,
    v_measure_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC


RANDOM_STATE = 42


@dataclass
class SupervisedRun:
    name: str
    estimator: object
    predictions: pd.Series
    metrics: dict[str, float]
    report: pd.DataFrame


def configure_plotting() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["figure.figsize"] = (10, 6)


def label_series(y: pd.Series, activity_labels: dict[int, str]) -> pd.Series:
    return y.map(activity_labels)


def save_class_distribution(y_train: pd.Series, y_test: pd.Series, activity_labels: dict[int, str], output_path: Path) -> None:
    combined = pd.concat(
        [
            pd.DataFrame({"split": "train", "activity": label_series(y_train, activity_labels)}),
            pd.DataFrame({"split": "test", "activity": label_series(y_test, activity_labels)}),
        ],
        ignore_index=True,
    )

    plt.figure(figsize=(12, 6))
    ax = sns.countplot(
        data=combined,
        x="activity",
        hue="split",
        order=list(activity_labels.values()),
        palette="Set2",
    )
    ax.set_title("Activity Distribution Across Train and Test Splits")
    ax.set_xlabel("Activity")
    ax.set_ylabel("Window Count")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def save_pca_projection(X: pd.DataFrame, y: pd.Series, activity_labels: dict[int, str], output_path: Path) -> None:
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coords = pca.fit_transform(X_scaled)

    plot_df = pd.DataFrame(
        {
            "PC1": coords[:, 0],
            "PC2": coords[:, 1],
            "activity": label_series(y, activity_labels),
        }
    )

    plt.figure(figsize=(11, 7))
    sns.scatterplot(
        data=plot_df,
        x="PC1",
        y="PC2",
        hue="activity",
        alpha=0.5,
        s=20,
        linewidth=0,
    )
    plt.title("PCA Projection of the HAR Feature Space")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def _evaluate_model(name: str, estimator: object, X_test: pd.DataFrame, y_test: pd.Series) -> SupervisedRun:
    predictions = estimator.predict(X_test)
    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "macro_precision": precision_score(y_test, predictions, average="macro"),
        "macro_recall": recall_score(y_test, predictions, average="macro"),
        "macro_f1": f1_score(y_test, predictions, average="macro"),
    }
    report = pd.DataFrame(classification_report(y_test, predictions, output_dict=True)).transpose()

    return SupervisedRun(
        name=name,
        estimator=estimator,
        predictions=pd.Series(predictions, name="prediction"),
        metrics=metrics,
        report=report,
    )


def train_supervised_models(X_train: pd.DataFrame, y_train: pd.Series, X_test: pd.DataFrame, y_test: pd.Series) -> list[SupervisedRun]:
    models = {
        "Logistic Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    LogisticRegression(
                        max_iter=1500,
                        solver="lbfgs",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "Linear SVM": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", LinearSVC(dual="auto", random_state=RANDOM_STATE)),
            ]
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=300,
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),
    }

    runs: list[SupervisedRun] = []
    for name, model in models.items():
        model.fit(X_train, y_train)
        runs.append(_evaluate_model(name, model, X_test, y_test))

    return runs


def build_model_comparison(runs: list[SupervisedRun]) -> pd.DataFrame:
    rows = []
    for run in runs:
        row = {"model": run.name}
        row.update(run.metrics)
        rows.append(row)
    return pd.DataFrame(rows).sort_values("macro_f1", ascending=False).reset_index(drop=True)


def save_model_comparison(
    comparison: pd.DataFrame,
    output_path: Path,
) -> None:
    plot_df = comparison.sort_values("macro_f1", ascending=True)
    plt.figure(figsize=(10, 5.5))
    ax = sns.barplot(
        data=plot_df,
        x="macro_f1",
        y="model",
        hue="model",
        palette="crest",
        legend=False,
    )
    ax.set_title("Supervised Model Comparison")
    ax.set_xlabel("Macro F1")
    ax.set_ylabel("")
    ax.set_xlim(0.88, 0.98)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.4f", padding=4)
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def save_confusion_matrix(
    y_true: pd.Series,
    y_pred: pd.Series,
    activity_labels: dict[int, str],
    title: str,
    output_path: Path,
) -> pd.DataFrame:
    labels = list(activity_labels.keys())
    display_labels = [activity_labels[label] for label in labels]

    fig, ax = plt.subplots(figsize=(10, 8))
    ConfusionMatrixDisplay.from_predictions(
        y_true,
        y_pred,
        labels=labels,
        display_labels=display_labels,
        cmap="Blues",
        xticks_rotation=20,
        ax=ax,
        colorbar=False,
    )
    ax.set_title(title)
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()

    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    return pd.DataFrame(matrix, index=display_labels, columns=display_labels)


def save_class_f1_scores(
    report: pd.DataFrame,
    activity_labels: dict[int, str],
    output_path: Path,
) -> pd.DataFrame:
    class_rows = [str(label) for label in activity_labels]
    class_f1 = report.loc[class_rows, ["f1-score"]].copy()
    class_f1["activity"] = [activity_labels[int(label)] for label in class_f1.index]
    class_f1 = class_f1.sort_values("f1-score", ascending=True)

    plt.figure(figsize=(10, 5.5))
    ax = sns.barplot(
        data=class_f1,
        x="f1-score",
        y="activity",
        hue="activity",
        palette="flare",
        legend=False,
    )
    ax.set_title("Linear SVM F1 Score by Activity")
    ax.set_xlabel("F1 Score")
    ax.set_ylabel("")
    ax.set_xlim(0.88, 1.01)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.4f", padding=4)
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()

    return class_f1.sort_values("f1-score", ascending=False).reset_index(drop=True)


def save_random_forest_importance(
    runs: list[SupervisedRun],
    feature_names: list[str],
    output_path: Path,
    top_n: int = 15,
) -> pd.DataFrame:
    forest_run = next(run for run in runs if run.name == "Random Forest")
    importance_df = (
        pd.DataFrame(
            {
                "feature": feature_names,
                "importance": forest_run.estimator.feature_importances_,
            }
        )
        .sort_values("importance", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    plt.figure(figsize=(10, 7))
    sns.barplot(
        data=importance_df,
        x="importance",
        y="feature",
        hue="feature",
        palette="viridis",
        legend=False,
    )
    plt.title("Top Random Forest Feature Importances")
    plt.xlabel("Importance")
    plt.ylabel("Feature")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()

    return importance_df


def run_kmeans_analysis(X: pd.DataFrame, y: pd.Series, activity_labels: dict[int, str], output_path: Path) -> dict[str, float]:
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=len(activity_labels), n_init=20, random_state=RANDOM_STATE)
    cluster_labels = kmeans.fit_predict(X_scaled)

    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coords = pca.fit_transform(X_scaled)
    plot_df = pd.DataFrame(
        {
            "PC1": coords[:, 0],
            "PC2": coords[:, 1],
            "cluster": cluster_labels.astype(str),
            "activity": label_series(y, activity_labels),
        }
    )

    plt.figure(figsize=(11, 7))
    sns.scatterplot(
        data=plot_df,
        x="PC1",
        y="PC2",
        hue="cluster",
        style="activity",
        alpha=0.45,
        s=20,
        linewidth=0,
    )
    plt.title("K-Means Clusters Projected Into PCA Space")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()

    return {
        "adjusted_rand_index": adjusted_rand_score(y, cluster_labels),
        "normalized_mutual_info": normalized_mutual_info_score(y, cluster_labels),
        "homogeneity": homogeneity_score(y, cluster_labels),
        "completeness": completeness_score(y, cluster_labels),
        "v_measure": v_measure_score(y, cluster_labels),
    }
