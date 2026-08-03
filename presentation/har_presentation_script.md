# HAR Final Project Presentation Script

Estimated delivery time: 23-27 minutes at a natural pace, including brief pauses.

Replace the recording-link note on slide 1 after uploading the final recording.

## Slide 1: Human Activity Recognition

Target time: 1:15

I am presenting my AAI 501 final project on human activity recognition from smartphone sensor data. The central question is whether accelerometer and gyroscope features from a consumer phone can identify six common activities: walking, walking upstairs, walking downstairs, sitting, standing, and lying. I built a reproducible comparison that combines supervised classification, participant-grouped hyperparameter tuning, unsupervised clustering, and feature interpretation. The strongest model is a tuned linear support vector classifier with C equal to 0.1 and a macro F1 score of 0.9629 on the untouched official test participants. During the presentation I will explain the tuning design, why the gain is small but credible, where the model still fails, what clustering contributes, and why the benchmark should not be confused with clinical readiness. The complete code, sample data, figures, notebook, and written report are available in the GitHub repository shown on this slide.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 2: A phone can become a lightweight activity monitor

Target time: 1:35

Human activity recognition translates streams of sensor measurements into labels that describe what a person is doing. That sounds simple, but the organizational value comes from making repeated, low-cost observations possible. A phone already contains accelerometers and gyroscopes, so a successful model could become part of a fitness application, a rehabilitation workflow, a mobility study, or a wellness dashboard. The research question is intentionally narrower than those future applications: can the engineered sensor features recognize everyday activity accurately on participants who were not used for training? This distinction is important. The project tests technical feasibility on a controlled public benchmark. It does not collect live data, make medical recommendations, or claim that the current model is ready for deployment. The health-research literature is encouraging about smartphone activity recognition, but it also emphasizes phone placement, participant diversity, free-living conditions, and reproducibility as major challenges. I use those concerns later when critiquing the result.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- https://doi.org/10.1038/s41746-021-00514-4

## Slide 3: 10,299 windows create a high-dimensional benchmark

Target time: 1:40

The dataset is the UCI Human Activity Recognition Using Smartphones benchmark. Thirty volunteers between 19 and 48 years old performed six activities while wearing a Samsung Galaxy S II at the waist. The phone recorded three-axis acceleration and angular velocity at 50 hertz. The original signals were filtered, segmented into 2.56-second windows with 50 percent overlap, and summarized into 561 time- and frequency-domain variables. That feature engineering produces 10,299 labeled windows. The six target labels are walking, walking upstairs, walking downstairs, sitting, standing, and the dataset label spelled LAYING, which I describe as lying in prose. The data have no reported missing values. This is not a small, raw-signal exercise. It is a high-dimensional classification problem where the representation already includes gravity, body acceleration, jerk, energy, correlation, and angle features. That detail helps explain why linear classifiers perform so well later in the analysis.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones

## Slide 4: Every prediction starts with a 2.56-second sensor window

Target time: 1:35

This slide shows the data pipeline behind every prediction. First, the phone captures acceleration and angular velocity at 50 hertz. Second, the signals are divided into windows lasting 2.56 seconds with half of each window overlapping the next one. Third, the dataset creators transform each window into 561 engineered features. These include means, standard deviations, energy measures, frequency-domain summaries, jerk signals, gravity components, and orientation angles. Finally, a classifier maps that feature vector to one of the six activity labels. My project starts from the engineered vectors rather than reconstructing the raw signal-processing pipeline. That is an important scope decision and also an important limitation. The strong model results depend partly on the quality of the published preprocessing. In a real mobile system, the organization would also need to implement the windowing, filtering, and feature computation efficiently and consistently across devices before the classifier could produce comparable results.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones

## Slide 5: The official split tests unseen people, not recycled windows

Target time: 1:40

The official dataset split is one of the strongest parts of the experimental design. Twenty-one participants contribute 7,352 training windows, and nine different participants contribute 2,947 test windows. No person appears in both supervised splits. That matters because randomly splitting individual windows could place nearly adjacent windows from the same person into training and testing, allowing the model to benefit from subject-specific patterns. I preserve that separation during tuning with five-fold GroupKFold on the 21 training participants. Every window from a participant stays in one validation fold. The search compares C values of 0.001, 0.01, 0.1, and 1.0 for logistic regression and LinearSVC, selecting by macro F1. StandardScaler remains inside each pipeline, so it is refit within every fold rather than leaking validation statistics. The nine official test participants remain untouched until final evaluation.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 6: Four algorithms answer two different questions

Target time: 1:55

The assignment requires at least two types of artificial intelligence or machine learning algorithms. I use supervised classification and unsupervised clustering. Within supervised learning, logistic regression is the linear baseline. It is fast and can provide class probabilities, but a linear decision structure may underfit. Linear SVM also learns linear boundaries, but it maximizes the margin and is well suited to high-dimensional data. Random forest provides the nonlinear comparison and exposes impurity-based feature importance. For the unsupervised component, k-means tests whether the feature space naturally forms six groups, and PCA provides a two-dimensional visual projection. These are established published algorithms implemented through scikit-learn. I did not invent a new algorithm. My adaptation is the experimental design: subject-separated testing, participant-grouped tuning, model-specific scaling, common metrics, clustering validation, error analysis, and interpretation. This mirrors course topics in classification, trees, clustering, dimensionality reduction, model selection, and the machine learning lifecycle.

Sources:
- https://doi.org/10.1007/BF00994018
- https://doi.org/10.1023/A:1010933404324
- https://www.jmlr.org/papers/v12/pedregosa11a.html

## Slide 7: Class balance is modest enough for macro metrics

Target time: 1:25

Exploratory analysis shows that the six classes are not perfectly equal, but the imbalance is moderate. Across the complete dataset, lying has 1,944 windows, standing 1,906, sitting 1,777, walking 1,722, walking upstairs 1,544, and walking downstairs 1,406. The largest class is about 38 percent larger than the smallest. That is enough to justify class-aware reporting, but not so severe that accuracy becomes meaningless. The bar chart also shows that the training and test splits preserve similar broad activity proportions. I therefore report accuracy for an intuitive overall rate and macro precision, recall, and F1 for equal class weighting. This exploratory step also supports the decision not to resample the data. Synthetic oversampling would add complexity without a clear imbalance problem and could distort the official benchmark. The more important modeling concern is participant separation, which the official split already handles.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 8: PCA reveals broad structure, not clean six-way separation

Target time: 1:35

PCA gives a visual summary of the standardized 561-dimensional feature space. Each point is one observation window, and color represents the known activity. The main takeaway is not that six classes fall into six clean islands. Instead, broad structure is visible while related activities overlap. The stationary activities occupy a different region from much of the locomotion data, and walking-upstairs and walking-downstairs extend along similar directions. Sitting and standing overlap substantially, which foreshadows the confusion matrix. PCA is only a visualization here. The classifiers and k-means use all 561 standardized or normalized features, not only these two components. That distinction matters because a two-dimensional projection discards most of the variance and can make classes appear more mixed than they are in the full space. Still, the plot gives an intuitive explanation for two later results: supervised models can draw useful boundaries through overlapping regions, while k-means has difficulty forcing the data into six spherical groups.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones

## Slide 9: Grouped tuning confirms LinearSVC with C = 0.1

Target time: 1:50

This slide combines the baseline and tuned test results. Five-fold participant-grouped validation selected C equal to 0.1 for both linear methods. LinearSVC had the higher selected validation macro F1 at 0.9364, compared with 0.9339 for logistic regression, so LinearSVC was designated the final model before the official test was examined. On the test participants, tuned LinearSVC reached 0.9629 macro F1 and 0.9620 accuracy. The macro F1 gain over the C equal to 1 baseline is approximately four ten-thousandths, so tuning confirms rather than transforms the result. Tuned logistic regression reached 0.9500 macro F1, below its 0.9544 baseline on this particular test split despite the stronger grouped validation estimate for C equal to 0.1. I do not use that test difference to reverse the training-only choice. It illustrates sampling variation and the fact that tuning does not guarantee improvement.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 10: Sitting versus standing drives most remaining error

Target time: 1:55

The tuned confusion matrix shows where the overall score hides meaningful weakness. The largest off-diagonal cell is sitting predicted as standing: 61 of the 491 sitting windows receive the standing label. Sitting recall is therefore 0.8676, the lowest class recall. Standing recall is 0.9718, but standing precision falls to 0.8778 because many sitting examples enter the standing prediction column. The error remains asymmetric; the model expands the standing region into sitting more often than the reverse. This pattern is plausible because both activities involve limited movement and differ primarily through posture and gravity orientation. In contrast, walking has 494 correct predictions out of 496, and lying has 526 correct out of 537. Tuning improves several locomotion decisions while slightly shifting stationary-posture errors, leaving total accuracy unchanged.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 11: Locomotion is nearly solved; sitting remains the weak spot

Target time: 1:30

The tuned class-level F1 chart makes the pattern easier to compare. Walking downstairs is highest at approximately 0.9916, followed by lying at 0.9897 and walking at 0.9841. Walking upstairs is 0.9766. Standing is lower at 0.9224, and sitting is lowest at 0.9132. These are still strong values, but the spread matters because a single overall accuracy score could make the model appear uniformly reliable. Macro F1 protects against that interpretation by averaging the class F1 scores equally. A sensible future experiment would group labels into broader movement and posture categories or build a hierarchical classifier, but that extension would need its own participant-grouped validation rather than repeated adjustments against the official test set.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 12: K-means finds real structure, but labels add information

Target time: 1:50

The unsupervised result is deliberately more modest. K-means uses six clusters, 20 initial centroid seeds, and all standardized features. The adjusted Rand index is 0.4192 and normalized mutual information is 0.5592. Homogeneity is 0.5407, completeness is 0.5790, and V-measure is 0.5592. Those values indicate meaningful alignment, but not a one-to-one match between clusters and activity labels. The visualization colors points by cluster and uses marker shape for the true activity. Clusters divide the broad geometry, but related activities share regions and the data are elongated rather than spherical. This does not contradict the supervised result. Supervised models use labels to place boundaries through overlapping regions, while k-means only minimizes distance to centroids. The gap between 0.9629 macro F1 and 0.4192 ARI illustrates the value of labeled examples and the limitation of simple centroid geometry.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 13: Gravity and orientation dominate the interpretable signal

Target time: 1:45

Random forest is not the accuracy winner, but it contributes interpretation. The leading feature is the mean gravity acceleration on the X axis, followed by the minimum gravity acceleration on X, the angle between X and the mean gravity direction, the mean gravity acceleration on Y, and gravity-acceleration energy on X. The top of the ranking is therefore dominated by gravity, orientation, and posture signals. That is physically sensible. Phone orientation relative to gravity should help separate lying, sitting, and standing, while acceleration energy and jerk help distinguish movement. In a health or rehabilitation context, these results could guide feature reduction, sensor summaries, or posture-monitoring research. The caution is equally important: these are impurity-based random forest importances. Correlated engineered features can share or redistribute importance, and importance does not establish that a variable causes an activity or a health outcome. Permutation importance on held-out participants or grouped feature ablation would provide stronger evidence about which sensor families are truly necessary.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project
- https://doi.org/10.1023/A:1010933404324

## Slide 14: Strong benchmark results do not equal clinical readiness

Target time: 2:00

The model should be critiqued in proportion to the evidence. First, the dataset is controlled. Activities were scripted and the phone was fixed at the waist, unlike free-living use where phones move between hands, pockets, bags, and surfaces. Second, the participant pool is small and relatively young. Results may not transfer to older adults, people with mobility impairments, or different gait patterns. Third, the tuning is intentionally modest. It searches one regularization parameter and four values for two linear models with five grouped folds. It does not tune random forest, repeat the folds, or nest model-family selection in an outer validation loop. LinearSVC also lacks calibrated probabilities by default. Finally, deployment characteristics were not measured: latency, memory, battery use, privacy, fairness, device variation, and concept drift. The next-step plan is repeated or nested grouped validation, tree tuning, reduced feature experiments, calibration, and external free-living testing.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- https://doi.org/10.1038/s41746-021-00514-4
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 15: The submission is reproducible and the assistance is disclosed

Target time: 1:35

Reproducibility and academic integrity are part of the deliverable, not afterthoughts. The analysis can be rerun from the project root with one command. The loader downloads and caches the official UCI archive if it is missing. The large raw archive stays out of normal Git history, while a 60-row sample with all feature columns is tracked for inspection. The workflow saves baseline metrics, every grouped-CV candidate, selected settings, tuned test comparisons, figures, a clean executed notebook, and a written summary. The repository also includes builder scripts for the paper and presentation. This is an individual project, and my contribution includes selecting the topic and dataset, defining the experiment, directing the repository and submission requirements, reviewing outputs, and presenting the final work. OpenAI Codex helped scaffold the repository, draft portions of code and prose, format the APA paper, and structure the presentation. The code was rerun against the official data and metrics were checked; AI was not used to fabricate data, labels, citations, or results.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 16: Labels turn overlapping sensor structure into reliable activity decisions

Target time: 1:20

The final takeaway is that the engineered smartphone feature space is highly informative, but labels are doing essential work. Five-fold participant-grouped tuning selects LinearSVC with C equal to 0.1. It reaches 0.9629 macro F1 on unseen test participants, while k-means reaches a moderate 0.4192 adjusted Rand index. The tuning gain over the baseline is small, which confirms that the initial linear model was already strong. The remaining supervised weakness is sitting versus standing, and the most prominent random forest features involve gravity and orientation. The project therefore supports smartphone activity recognition as a promising technical foundation for wellness and rehabilitation analytics, not as a finished clinical product. The most valuable next steps are repeated or nested grouped validation, random forest tuning, reduced feature experiments, probability calibration, and external free-living validation. After I record this presentation, I will place the final YouTube or Vimeo link on the title slide before submission.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
