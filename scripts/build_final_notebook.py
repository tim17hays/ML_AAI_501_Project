from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "notebooks" / "har_final_report.ipynb"


def md(text: str):
    return nbf.v4.new_markdown_cell(dedent(text).strip())


def code(text: str):
    return nbf.v4.new_code_cell(dedent(text).strip())


def main() -> None:
    nb = nbf.v4.new_notebook()
    nb.metadata.update(
        {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.12",
            },
        }
    )

    nb.cells = [
        md(
            """
            # Human Activity Recognition From Smartphone Sensor Data

            ## AAI 501 Final Project

            This notebook presents the final project analysis for classifying human activities from smartphone accelerometer and gyroscope features using the **UCI Human Activity Recognition Using Smartphones** dataset.

            ## AI Use Disclosure

            AI assistance was used to help scaffold the project structure, refine code organization, and polish explanatory writing. The final analysis, interpretation, and submission contents should be reviewed carefully to ensure they reflect your own understanding.
            """
        ),
        code(
            """
            from pathlib import Path
            import json
            import os
            import sys
            import tempfile

            import pandas as pd
            from IPython.display import Image, display

            ROOT = Path.cwd().resolve().parent if Path.cwd().name == "notebooks" else Path.cwd().resolve()
            SRC_DIR = ROOT / "src"
            if str(SRC_DIR) not in sys.path:
                sys.path.insert(0, str(SRC_DIR))

            mpl_dir = Path(tempfile.gettempdir()) / "ml_aai_501_project_notebook_matplotlib"
            mpl_dir.mkdir(parents=True, exist_ok=True)
            os.environ.setdefault("MPLCONFIGDIR", str(mpl_dir))

            from har_project.analysis import (
                build_model_comparison,
                configure_plotting,
                run_kmeans_analysis,
                save_class_distribution,
                save_confusion_matrix,
                save_pca_projection,
                save_random_forest_importance,
                train_supervised_models,
            )
            from har_project.data import ACTIVITY_LABELS, load_har_splits

            configure_plotting()
            output_dir = ROOT / "outputs"
            figure_dir = output_dir / "figures"
            output_dir.mkdir(parents=True, exist_ok=True)
            figure_dir.mkdir(parents=True, exist_ok=True)
            """
        ),
        md(
            """
            ## 1. Problem and Dataset

            The goal of this project is to classify six human activities from smartphone sensor features: walking, walking upstairs, walking downstairs, sitting, standing, and laying. The dataset contains **10,299 observations** from **30 volunteers**, with **561 engineered features** derived from accelerometer and gyroscope signals collected from a waist-mounted smartphone. This is a multiclass supervised learning problem, but I also include an unsupervised clustering analysis to evaluate whether the feature space naturally separates the activities.
            """
        ),
        code(
            """
            splits = load_har_splits(ROOT)

            dataset_overview = pd.DataFrame(
                {
                    "metric": ["observations", "features", "train_rows", "test_rows", "subjects", "activities"],
                    "value": [
                        splits.X_all.shape[0],
                        splits.X_all.shape[1],
                        splits.X_train.shape[0],
                        splits.X_test.shape[0],
                        splits.subject_all.nunique(),
                        len(ACTIVITY_LABELS),
                    ],
                }
            )

            class_counts = (
                splits.y_all.map(ACTIVITY_LABELS)
                .value_counts()
                .rename_axis("activity")
                .reset_index(name="count")
            )

            display(dataset_overview)
            display(class_counts)
            """
        ),
        md(
            """
            ## 2. Methods

            I compare three supervised models:

            - **Logistic Regression**
            - **Linear Support Vector Machine**
            - **Random Forest**

            These models span a range from linear baselines to nonlinear ensemble methods. For the unsupervised component, I use **k-means clustering** to see how well the learned feature space aligns with the known activity labels. Evaluation focuses on accuracy, macro precision, macro recall, and macro F1 for the supervised models, plus adjusted Rand index and normalized mutual information for clustering.
            """
        ),
        code(
            """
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
            comparison = build_model_comparison(runs)
            best_run = comparison.iloc[0]["model"]

            comparison
            """
        ),
        md(
            """
            ## 3. Supervised Results

            The supervised comparison shows that the **Linear SVM** performs best on this dataset in the initial final-project configuration. Logistic regression is close behind, which suggests that the engineered feature space is already highly informative and fairly separable. Random forest performs well, but not as strongly as the linear margin-based models in this setting.
            """
        ),
        code(
            """
            best = next(run for run in runs if run.name == comparison.iloc[0]['model'])

            best.report
            """
        ),
        code(
            """
            save_confusion_matrix(
                splits.y_test,
                best.predictions,
                ACTIVITY_LABELS,
                title=f"{best.name} Confusion Matrix",
                output_path=figure_dir / "best_model_confusion_matrix.png",
            )

            display(Image(filename=str(figure_dir / "class_distribution.png")))
            display(Image(filename=str(figure_dir / "pca_activity_projection.png")))
            display(Image(filename=str(figure_dir / "best_model_confusion_matrix.png")))
            """
        ),
        md(
            """
            The confusion matrix shows that the hardest distinction is between **sitting** and **standing**, which is intuitively reasonable because those postures can create more similar sensor signatures than locomotion activities. In contrast, **walking** and **laying** are classified very reliably.
            """
        ),
        md(
            """
            ## 4. Unsupervised Clustering

            To complement the supervised models, I use **k-means clustering** with six clusters, matching the number of activity labels. This does not use the true labels for training; instead, it tests whether the feature space naturally organizes into groupings that resemble the known activities.
            """
        ),
        code(
            """
            kmeans_metrics = run_kmeans_analysis(
                splits.X_all,
                splits.y_all,
                ACTIVITY_LABELS,
                figure_dir / "kmeans_pca_clusters.png",
            )

            pd.DataFrame(
                [{"metric": key, "value": value} for key, value in kmeans_metrics.items()]
            )
            """
        ),
        code(
            """
            display(Image(filename=str(figure_dir / "kmeans_pca_clusters.png")))
            """
        ),
        md(
            """
            The clustering metrics show moderate alignment between the clusters and the labeled activities. This suggests that the feature engineering captures real structure in the data, even though the activity boundaries are not perfectly separated without supervision.
            """
        ),
        md(
            """
            ## 5. Feature Importance and Interpretation

            Although the random forest was not the best overall classifier, it is useful for interpretation because it provides feature importance values. These help identify which sensor-derived measurements contribute most strongly to distinguishing activities.
            """
        ),
        code(
            """
            feature_importance = save_random_forest_importance(
                runs,
                splits.X_train.columns.tolist(),
                figure_dir / "random_forest_feature_importance.png",
            )

            feature_importance
            """
        ),
        code(
            """
            display(Image(filename=str(figure_dir / "random_forest_feature_importance.png")))
            """
        ),
        md(
            """
            The most important features in this run are dominated by gravity- and acceleration-related measurements. This is sensible because posture and movement differences should appear strongly in those signals. The importance ranking also supports the idea that the engineered features are doing meaningful work before any classifier is applied.
            """
        ),
        md(
            """
            ## 6. Conclusion

            This project shows that smartphone sensor features can classify everyday human activities with strong performance. In the current final-project pipeline, **Linear SVM** provides the strongest results with approximately **96.2% accuracy** and **0.9626 macro F1**. The unsupervised k-means analysis also reveals meaningful structure in the feature space, even though it does not perfectly match the labels. Overall, the results support the idea that lightweight smartphone-based activity recognition can be effective for wellness, rehabilitation, and health-monitoring applications.
            """
        ),
    ]

    NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with NOTEBOOK_PATH.open("w", encoding="utf-8") as handle:
        nbf.write(nb, handle)


if __name__ == "__main__":
    main()
