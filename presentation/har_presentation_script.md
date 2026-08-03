# HAR Final Project Presentation Script

Estimated delivery time: 23-27 minutes at a natural pace, including brief pauses.

Add the final recording URL to slide 1 after uploading the final recording.

## Slide 1: Human Activity Recognition

Target time: 1:15

I am presenting my AAI 501 final project on human activity recognition from smartphone sensor data. The central question is whether features created from a phone's accelerometer and gyroscope can identify six common activities: walking, walking upstairs, walking downstairs, sitting, standing, and lying. I compared supervised models, which learn from known activity labels, with clustering, which looks for groups without using those labels. The strongest model is a tuned linear support vector classifier, called LinearSVC in the code. It achieved a macro F1 score of 0.9629 on people who were not used to train the model. Macro F1 gives each activity equal importance and combines two ideas: how many examples the model finds and how often its positive predictions are correct. I will explain how the data were collected, how the model was tuned, what the score means in everyday language, where the model still makes mistakes, and why this controlled benchmark is not the same as clinical readiness. The complete code, sample data, figures, notebook, and written report are available in the GitHub repository shown on this slide.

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

The dataset is the Human Activity Recognition Using Smartphones benchmark from the University of California, Irvine, commonly shortened to UCI. This was a controlled experiment, not passive tracking of normal daily life. Thirty volunteers between 19 and 48 years old were asked to perform six specific activities while a Samsung Galaxy S II was fixed at the waist. The sessions were video-recorded so researchers could label the sensor data manually. The phone measured acceleration and rotation in three directions at 50 hertz, meaning 50 readings each second. The researchers filtered and summarized the signals into 10,299 short labeled windows and 561 numerical features. The labels are walking, walking upstairs, walking downstairs, sitting, standing, and lying. The dataset has no reported missing values. Because the phone location, activities, and setting were controlled, the results are best understood as a strong benchmark result rather than proof that the same accuracy would occur during unscripted daily life.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones

## Slide 4: Every prediction starts with a 2.56-second sensor window

Target time: 1:35

This slide shows the preprocessing behind each prediction. First, the phone recorded acceleration and rotation 50 times per second. The study creators used median and low-pass Butterworth filters to reduce sensor noise. A Butterworth filter is a smooth filter that keeps the slower movement pattern while reducing rapid unwanted fluctuations. They also used a separate low-pass filter to split total acceleration into gravity and body-motion components. Next, they divided the signals into 2.56-second windows containing 128 readings. Consecutive windows overlapped by 50 percent, so half of one window was reused in the next. They calculated motion change, called jerk, three-dimensional magnitudes, averages, variation, energy, correlations, and orientation angles. They also used a Fast Fourier Transform, or FFT, to describe repeating frequency patterns. These calculations produced 561 features, which the dataset creators normalized to a range from negative one to positive one. My project begins with those published features rather than rebuilding the raw signal processing. That means the strong model results depend partly on the quality of this preprocessing.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones

## Slide 5: The official split tests unseen people, not recycled windows

Target time: 1:40

The official split tests whether the model works on new people. Twenty-one participants contribute 7,352 training windows, and nine different participants contribute 2,947 test windows. No person appears in both groups. This is important because nearby windows from one person can look very similar; placing that person's windows in both training and testing could make the score look better than it really is. During tuning, I use five-fold grouped cross-validation, called GroupKFold in scikit-learn. This means the training participants are divided into five groups, and every window from one person always stays in the same group. The search tests four values of C for logistic regression and LinearSVC. C controls the tradeoff between fitting the training examples closely and keeping a simpler boundary; smaller C values apply stronger regularization. StandardScaler is kept inside each model pipeline. It recenters and rescales each feature using only the current training fold, which prevents information from the validation fold from leaking into training. The nine official test participants remain untouched until the final evaluation.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 6: Four algorithms answer two different questions

Target time: 1:55

The project uses two broad kinds of machine learning. Supervised classification learns from activity labels. Unsupervised clustering looks for patterns without seeing the labels. Logistic regression is the first supervised baseline. It learns linear class boundaries and can provide estimated probabilities. The linear support vector machine, or linear SVM, also learns linear boundaries, but it tries to create the widest possible separation between classes. LinearSVC is scikit-learn's implementation of that idea. Random forest combines many decision trees and can capture nonlinear patterns. For the unsupervised part, k-means places observations into groups based on distance. Principal component analysis, or PCA, compresses the 561 features into a two-dimensional view for visualization. These are established published algorithms; I did not invent a new method. My contribution is the experimental design: testing on different people, tuning without participant leakage, applying model-appropriate scaling, comparing common metrics, and explaining errors and feature importance.

Sources:
- https://doi.org/10.1007/BF00994018
- https://doi.org/10.1023/A:1010933404324
- https://www.jmlr.org/papers/v12/pedregosa11a.html

## Slide 7: Class balance is modest enough for macro metrics

Target time: 1:25

The six activities do not have exactly the same number of examples, but the imbalance is moderate. Lying has 1,944 windows, while walking downstairs, the smallest class, has 1,406. The largest class is about 38 percent larger than the smallest. Accuracy is still useful because it reports the overall percentage of correct predictions. I also report macro precision, macro recall, and macro F1. Precision asks: when the model predicts an activity, how often is it correct? Recall asks: of all the real examples of that activity, how many did the model find? F1 combines precision and recall. The word macro means I calculate the score for each activity and then average the six scores equally, so a larger class cannot dominate the result. Because the imbalance is modest, I keep the official data rather than creating synthetic examples. Separating participants is a more important concern than resampling classes in this dataset.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 8: PCA reveals broad structure, not clean six-way separation

Target time: 1:35

Principal component analysis, or PCA, gives a simplified picture of the 561-feature dataset. The horizontal axis, labeled PC1 or sometimes PCA1, is the first principal component. It is a weighted combination of all 561 features chosen to capture the largest amount of variation in the data. The vertical axis, PC2 or PCA2, is a second weighted combination that captures the next-largest amount of variation while pointing in a different direction from PC1. These axes are not individual sensors and they are not activity labels; they are summary coordinates created by PCA. Each point is one 2.56-second observation window, and its color shows the known activity. Sitting and standing overlap strongly, while stationary and moving activities show broader separation. This two-dimensional picture throws away information, so it cannot show everything the models use. The classifiers and k-means still use all 561 features. The plot is helpful because it previews why a supervised model can separate overlapping classes better than simple distance-based clustering.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones

## Slide 9: Grouped tuning confirms LinearSVC with C = 0.1

Target time: 1:50

This slide compares the original models with the tuned versions. Five-fold participant-grouped cross-validation selected C equal to 0.1 for both linear models. Cross-validation means repeatedly training on part of the training participants and checking performance on a different held-out group. LinearSVC had the better average validation macro F1 score, 0.9364 compared with 0.9339 for logistic regression, so I selected LinearSVC before looking at the official test results. On the nine test participants, tuned LinearSVC achieved 96.20 percent accuracy and a macro F1 of 0.9629. In practical terms, the model was correct on about 96 out of every 100 windows, while also performing consistently across the six activities. Its macro F1 improved by only 0.0004 over the original LinearSVC. That is a tiny change, so tuning mainly confirms that the original model was already strong. Tuned logistic regression scored slightly below its original version on this one test set. That can happen because tuning improves the average validation estimate, not a guaranteed outcome on every future sample.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 10: Sitting versus standing drives most remaining error

Target time: 1:55

A confusion matrix shows which activities the model gets right and which ones it mixes up. Each row is the true activity, each column is the predicted activity, and the diagonal cells are correct predictions. The largest mistake is sitting predicted as standing: 61 of the 491 sitting windows receive the standing label. Sitting recall is 0.8676, which means the model finds about 87 percent of the true sitting windows. Standing recall is much higher at about 97 percent, but standing precision is about 88 percent because many sitting windows are incorrectly added to the standing predictions. This one-way pattern makes sense because both activities involve little movement and differ mainly in posture and phone orientation relative to gravity. By comparison, the model correctly identifies 494 of 496 walking windows and 526 of 537 lying windows. The overall score is strong, but the matrix shows that performance is not equally strong for every activity.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 11: Locomotion is nearly solved; sitting remains the weak spot

Target time: 1:30

This chart shows the F1 score for each activity. F1 combines precision and recall, so a high value means the model both finds most examples of an activity and avoids assigning that label incorrectly. Walking downstairs is highest at about 0.992, followed by lying at 0.990, walking at 0.984, and walking upstairs at 0.977. Standing is lower at 0.922, and sitting is lowest at 0.913. All six scores are strong, but the gap is important. Overall accuracy alone might suggest the model is equally reliable for every activity, while this chart makes the sitting and standing weakness visible. Macro F1 averages these six class-level scores equally. A future experiment could first separate movement from stationary posture and then classify within those broader categories, but that new design would need its own participant-grouped validation.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 12: K-means finds real structure, but labels add information

Target time: 1:50

The clustering result is more modest than the supervised result. K-means uses all standardized features and tries to place similar windows into six groups without seeing the activity labels. The adjusted Rand index, or ARI, is 0.4192. ARI measures how closely the clusters match the known labels after correcting for agreement that could happen by chance; one is a perfect match and a value near zero is close to chance. Normalized mutual information, or NMI, is 0.5592. NMI measures how much information the cluster assignments and activity labels share on a scale from zero to one. These middle-range values mean the clusters contain real activity structure, but they do not match the six labels one-for-one. In the chart, color shows the k-means cluster and marker shape shows the true activity. Supervised models perform better because they use labeled examples to learn boundaries, while k-means only groups points by distance from a center.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 13: Gravity and orientation dominate the interpretable signal

Target time: 1:45

Random forest is not the most accurate model, but it helps describe which features were useful to its decision trees. The leading features measure average and minimum gravity acceleration, phone angle, and gravity-related energy. In plain language, the model relies heavily on how the phone is oriented relative to gravity and how much it moves. That is physically reasonable: gravity and orientation help separate lying, sitting, and standing, while acceleration energy and jerk, meaning rapid change in motion, help separate moving activities. The importance values are based on how much each feature reduces mixed activity labels when a tree splits the data. They are descriptive, not causal. Related features can divide the credit among themselves, and a high importance value does not mean that a sensor measurement causes an activity or health outcome. Testing shuffled features on held-out participants would provide stronger evidence about which sensor families are truly necessary.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project
- https://doi.org/10.1023/A:1010933404324

## Slide 14: Strong benchmark results do not equal clinical readiness

Target time: 2:00

The model should be judged in proportion to the evidence. First, this was a controlled study. Participants performed scripted activities while the phone stayed at the waist. That is different from free-living use, where a phone may be in a hand, pocket, bag, or on a table. Second, the study included only 30 adults between 19 and 48 years old. Results may not transfer to older adults, people with mobility limitations, or different movement patterns. Third, the tuning was intentionally modest: one setting called C, four possible values, two linear models, and five participant groups. The study did not tune the random forest or repeat the grouped validation many times. LinearSVC also produces decision scores rather than reliable probabilities unless an extra calibration step is added. Finally, I did not measure speed, memory, battery use, privacy, fairness, differences between phone models, or changes in behavior over time. The strongest next step is testing the full pipeline with more diverse people under unscripted daily-life conditions.

Sources:
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- https://doi.org/10.1038/s41746-021-00514-4
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 15: The submission is reproducible and the assistance is disclosed

Target time: 1:35

Reproducibility and academic integrity are part of the deliverable. The analysis can be rerun from the project root with one command. If needed, the loader downloads and saves a local copy of the official UCI archive. The large raw archive stays out of normal Git history, while a 60-row sample with all feature columns is included for quick inspection. The workflow saves the original model scores, every tuning candidate, the selected settings, final comparisons, figures, an executed notebook, and a written summary. The repository also includes builder scripts for the paper and presentation. This is an individual project. My contribution includes selecting the topic and dataset, defining the experiment, directing the repository and submission requirements, reviewing the outputs, and presenting the final work. OpenAI Codex, an artificial-intelligence coding assistant, helped scaffold the repository, draft portions of code and prose, format the paper, and structure the presentation. I reran the analysis against the official data and checked the reported metrics. Artificial intelligence was not used to fabricate data, labels, citations, or results.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project

## Slide 16: Labels turn overlapping sensor structure into reliable activity decisions

Target time: 1:20

The final takeaway is that the 561 engineered smartphone features contain strong activity information, but the known labels are essential. Participant-grouped tuning selected LinearSVC with C equal to 0.1. On people the model had never seen, it was correct on about 96 percent of windows and achieved a macro F1 of 0.9629, meaning performance remained strong when all six activities were weighted equally. K-means clustering, which did not use labels, had an adjusted Rand index of 0.4192, showing only moderate agreement with the real activities. Tuning improved LinearSVC by a very small amount, so the main conclusion is that the original linear model was already strong. Sitting versus standing remains the clearest weakness, and gravity and phone orientation are the most important random forest signals. This supports smartphone activity recognition as a promising technical foundation, not a finished medical product. The next step is testing with more diverse people, natural phone locations, and unscripted daily behavior. After I record this presentation, I will place the final YouTube or Vimeo link on the title slide before submission.

Sources:
- https://github.com/tim17hays/ML_AAI_501_Project
- https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
