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

            OpenAI Codex was used to assist with repository scaffolding, portions of the Python implementation, explanatory prose, and preparation of the final paper and presentation. The analysis was executed from the project root, and the reported values were checked against the saved CSV/JSON outputs and rendered figures; AI was not used to fabricate observations, labels, citations, or model results. I remain responsible for understanding the workflow, reviewing the final submission, and presenting the work in my own words.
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
                save_class_f1_scores,
                save_confusion_matrix,
                save_model_comparison,
                save_pca_projection,
                save_random_forest_importance,
                save_tuning_curve,
                train_supervised_models,
                tune_linear_models,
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

            These models span a range from linear baselines to nonlinear ensemble methods. I then conduct a modest hyperparameter search for the two strongest linear models. Four values of the inverse regularization parameter `C` (`0.001`, `0.01`, `0.1`, and `1.0`) are compared with five-fold `GroupKFold`, using participant ID as the group and macro F1 as the selection metric. The official test participants are excluded from tuning and used only after each search refits its selected configuration on the full training split.

            For the unsupervised component, I use **k-means clustering** to see how well the learned feature space aligns with the known activity labels. Evaluation focuses on accuracy, macro precision, macro recall, and macro F1 for the supervised models, plus adjusted Rand index and normalized mutual information for clustering.

            The implementation uses standard published algorithms through scikit-learn rather than proposing a new learning algorithm. My adaptation consists of applying consistent preprocessing, retaining the official subject-separated train/test split, comparing multiple algorithm families, and adding clustering and feature-importance analyses to interpret the feature space.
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
            comparison.to_csv(output_dir / "model_comparison.csv", index=False)

            save_model_comparison(
                comparison,
                figure_dir / "model_comparison_macro_f1.png",
            )

            display(comparison)
            display(Image(filename=str(figure_dir / "model_comparison_macro_f1.png")))
            """
        ),
        md(
            """
            ## 3. Baseline Supervised Results

            The baseline comparison shows that the **Linear SVM** performs best at 0.9626 macro F1. Logistic regression is close behind at 0.9544, which suggests that the engineered feature space is already highly informative and fairly separable. Random forest performs well at 0.9263, but not as strongly as the linear margin-based models in this setting.
            """
        ),
        md(
            """
            ## 4. Subject-Grouped Hyperparameter Tuning

            Because multiple windows come from each participant, ordinary row-level cross-validation could place windows from the same person in both the fitting and validation portions. `GroupKFold` avoids this leakage by assigning every window from a participant to one fold. The search tests four `C` values for logistic regression and LinearSVC; smaller `C` values impose stronger regularization.
            """
        ),
        code(
            """
            tuning = tune_linear_models(
                splits.X_train,
                splits.y_train,
                splits.subject_train,
                splits.X_test,
                splits.y_test,
            )
            tuning.cv_results.to_csv(
                output_dir / "hyperparameter_tuning_results.csv",
                index=False,
            )
            save_tuning_curve(
                tuning.cv_results,
                figure_dir / "hyperparameter_tuning.png",
            )

            selected_settings = tuning.cv_results[tuning.cv_results["selected"]]
            display(tuning.cv_results)
            display(selected_settings)
            display(Image(filename=str(figure_dir / "hyperparameter_tuning.png")))
            """
        ),
        code(
            """
            tuned_comparison = build_model_comparison([*runs, *tuning.runs])
            tuned_comparison.to_csv(
                output_dir / "tuned_model_comparison.csv",
                index=False,
            )
            save_model_comparison(
                tuned_comparison,
                figure_dir / "tuned_model_comparison_macro_f1.png",
            )

            selected_family = selected_settings.sort_values(
                "mean_cv_macro_f1",
                ascending=False,
            ).iloc[0]["model"]
            best = next(
                run for run in tuning.runs if run.name == f"Tuned {selected_family}"
            )

            display(tuned_comparison)
            display(Image(filename=str(figure_dir / "tuned_model_comparison_macro_f1.png")))
            display(best.report)
            """
        ),
        md(
            """
            Five-fold grouped CV selected **`C=0.1` for both models**. LinearSVC had the higher selected CV macro F1 (`0.9364` versus `0.9339`) and was therefore designated the final model before examining the official test result. On the untouched test participants, tuned LinearSVC reached **0.9620 accuracy and 0.9629 macro F1**, a small improvement of `0.0004` macro F1 over the baseline SVM. Tuned logistic regression reached 0.9500 macro F1, below its `C=1.0` baseline on this particular test split; this illustrates why tuning should be evaluated honestly rather than assumed to guarantee a gain.
            """
        ),
        code(
            """
            confusion_matrix_df = save_confusion_matrix(
                splits.y_test,
                best.predictions,
                ACTIVITY_LABELS,
                title=f"{best.name} Confusion Matrix",
                output_path=figure_dir / "best_model_confusion_matrix.png",
            )

            class_f1 = save_class_f1_scores(
                best.report,
                ACTIVITY_LABELS,
                figure_dir / "best_model_class_f1.png",
            )
            confusion_matrix_df.to_csv(
                output_dir / "best_model_confusion_matrix.csv"
            )
            class_f1.to_csv(
                output_dir / "best_model_class_f1.csv",
                index=False,
            )

            display(Image(filename=str(figure_dir / "class_distribution.png")))
            display(Image(filename=str(figure_dir / "pca_activity_projection.png")))
            display(Image(filename=str(figure_dir / "best_model_confusion_matrix.png")))
            display(Image(filename=str(figure_dir / "best_model_class_f1.png")))
            """
        ),
        md(
            """
            The tuned confusion matrix shows that the hardest distinction remains **sitting** versus **standing**: 61 of the 491 sitting windows are predicted as standing, and sitting has the lowest class recall at 0.8676. Tuning improved several locomotion classifications while slightly shifting the stationary-posture errors, leaving total accuracy unchanged. Macro F1 is emphasized because it gives each activity equal weight despite modest differences in class frequency.
            """
        ),
        md(
            """
            ## 5. Unsupervised Clustering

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
            ## 6. Feature Importance and Interpretation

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
            ## 7. Algorithm Provenance and Course Alignment

            This project adapts established algorithms rather than devising a new one. Linear support vector classification follows the maximum-margin learning tradition of Cortes and Vapnik (1995), random forest follows Breiman's (2001) ensemble approach, and k-means follows the centroid-based clustering method described by MacQueen (1967); the implementations are provided by scikit-learn (Pedregosa et al., 2011). The workflow directly applies course topics in supervised classification, tree ensembles, unsupervised clustering, dimensionality reduction, model evaluation, feature importance, and the machine learning lifecycle.
            """
        ),
        md(
            """
            ## 8. Critique and Limitations

            The official split separates volunteers between training and test data, and grouped cross-validation further prevents participant leakage during tuning. However, the dataset was collected from only 30 adults in a controlled setting with a waist-mounted Samsung Galaxy S II, so the results should not be assumed to transfer directly to free-living use, other phone locations, older populations, or clinical settings. The tuning experiment is deliberately modest: it searches one regularization parameter for two linear models, uses five grouped folds, and does not constitute exhaustive or nested model selection. LinearSVC also does not produce calibrated probabilities by default. K-means is limited by its spherical-cluster assumption and by choosing six clusters with knowledge of the number of labeled activities; its results are exploratory rather than evidence of a deployable unsupervised system. Finally, impurity-based random forest importance is descriptive, not causal, and correlated engineered features can divide importance across related measurements.
            """
        ),
        md(
            """
            ## 9. Conclusion

            This project shows that smartphone sensor features can classify everyday human activities with strong performance. Subject-grouped tuning selected **LinearSVC with `C=0.1`**, which achieved approximately **96.2% accuracy** and **0.9629 macro F1** on the untouched official test participants. The small gain over the baseline demonstrates that the initial linear model was already strong, while the grouped workflow provides more defensible hyperparameter selection. The unsupervised k-means analysis also reveals meaningful structure in the feature space, even though it does not perfectly match the labels.
            """
        ),
        md(
            """
            ## 10. References

            Anguita, D., Ghio, A., Oneto, L., Parra, X., & Reyes-Ortiz, J. L. (2013). A public domain dataset for human activity recognition using smartphones. *Proceedings of the 21st European Symposium on Artificial Neural Networks, Computational Intelligence and Machine Learning*, 437-442.

            Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5-32. https://doi.org/10.1023/A:1010933404324

            Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning, 20*, 273-297. https://doi.org/10.1007/BF00994018

            MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. In *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability* (Vol. 1, pp. 281-297). University of California Press.

            Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825-2830.

            Reyes-Ortiz, J., Anguita, D., Ghio, A., Oneto, L., & Parra, X. (2013). *Human Activity Recognition Using Smartphones* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C54S4K

            Straczkiewicz, M., James, P., & Onnela, J.-P. (2021). A systematic review of smartphone-based human activity recognition methods for health research. *npj Digital Medicine, 4*, Article 148. https://doi.org/10.1038/s41746-021-00514-4
            """
        ),
        md(
            """
            ## Appendix A. Participant Contributions

            **Tim Hays (individual project):** Selected the project topic and UCI HAR dataset; defined the research question, scope, and comparison plan; prepared the proposal and status update; directed the repository organization and deliverable requirements; reviewed the analysis outputs; and is responsible for the final submission and presentation. No additional team members participated.
            """
        ),
        md(
            """
            ## Appendix B. Detailed AI Assistance Disclosure

            OpenAI Codex assisted with repository organization, drafting and revising portions of the Python code, producing initial explanatory prose, formatting APA-style deliverables, and generating the PowerPoint structure and speaker notes. I supplied the project topic, assignment requirements, repository destination, and decisions about dataset storage and submission scope. The code was executed against the official UCI archive, and the notebook, tabular outputs, and figures were rerun and checked for consistency. AI suggestions were treated as drafts and implementation support; responsibility for understanding the algorithms, verifying the final files, disclosing the assistance, and presenting the work remains with me.
            """
        ),
    ]

    NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with NOTEBOOK_PATH.open("w", encoding="utf-8") as handle:
        nbf.write(nb, handle)


if __name__ == "__main__":
    main()
