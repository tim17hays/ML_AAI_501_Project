# HAR Project Summary

## Dataset

- Combined observations: 10299
- Engineered features: 561
- Activity classes: 6

## Supervised Model Comparison

Final tuned model: **Tuned Linear SVM**

| model | accuracy | macro_precision | macro_recall | macro_f1 |
| --- | --- | --- | --- | --- |
| Tuned Linear SVM | 0.9620 | 0.9654 | 0.9621 | 0.9629 |
| Linear SVM | 0.9620 | 0.9649 | 0.9616 | 0.9626 |
| Logistic Regression | 0.9545 | 0.9575 | 0.9532 | 0.9544 |
| Tuned Logistic Regression | 0.9498 | 0.9531 | 0.9488 | 0.9500 |
| Random Forest | 0.9281 | 0.9294 | 0.9251 | 0.9263 |

## Subject-Grouped Hyperparameter Tuning

Five-fold GroupKFold kept each training participant within one validation fold. The official test participants were not used to select hyperparameters.

- Linear SVM: C=0.1, grouped CV macro F1=0.9364
- Logistic Regression: C=0.1, grouped CV macro F1=0.9339

## Unsupervised K-Means Metrics

- Adjusted Rand Index: 0.4192
- Normalized Mutual Info: 0.5592
- Homogeneity: 0.5407
- Completeness: 0.5790
- V Measure: 0.5592

## Early Interpretation Notes

- The final tuned model was **Tuned Linear SVM**.
- The clustering results provide an additional check on whether the feature space naturally separates the labeled activities.
- The most influential random forest features in this run included: tGravityAcc-mean()-X, tGravityAcc-min()-X, angle(X,gravityMean), tGravityAcc-mean()-Y, tGravityAcc-energy()-X.
- The tuning experiment was intentionally modest; broader nested tuning and external validation remain future work.
