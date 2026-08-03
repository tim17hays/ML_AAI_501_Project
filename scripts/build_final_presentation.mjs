import fs from "node:fs/promises";
import path from "node:path";
import process from "node:process";

import { Presentation, PresentationFile } from "@oai/artifact-tool";


const projectRoot = path.resolve(process.argv[2] ?? process.cwd());
const presentationDir = path.join(projectRoot, "presentation");
const renderDir = path.join(projectRoot, "tmp", "presentation_build", "rendered");
const figureDir = path.join(projectRoot, "outputs", "figures");
const finalPptx = path.join(presentationDir, "har_final_project_presentation.pptx");
const scriptPath = path.join(presentationDir, "har_presentation_script.md");

const W = 1280;
const H = 720;
const INK = "#111111";
const MUTED = "#5C6670";
const PANEL = "#EEF2F3";
const RULE = "#B8C0C7";
const BLUE = "#146C94";
const TEAL = "#1F9D8A";
const ORANGE = "#E8874A";
const WHITE = "#FFFFFF";
const FONT = "Helvetica Neue";

const UCI_URL = "https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones";
const REPO_URL = "https://github.com/tim17hays/ML_AAI_501_Project";
const REVIEW_URL = "https://doi.org/10.1038/s41746-021-00514-4";
const SVM_URL = "https://doi.org/10.1007/BF00994018";
const RF_URL = "https://doi.org/10.1023/A:1010933404324";
const SKLEARN_URL = "https://www.jmlr.org/papers/v12/pedregosa11a.html";


async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}


function addShape(slide, name, position, fill = "none", line = "none", geometry = "rect") {
  return slide.shapes.add({
    geometry,
    name,
    position,
    fill,
    line: line === "none"
      ? { style: "solid", fill: "none", width: 0 }
      : { style: "solid", fill: line, width: 1 },
  });
}


function addText(slide, name, text, position, options = {}) {
  const shape = addShape(slide, name, position, options.fill ?? "none", options.line ?? "none", options.geometry ?? "rect");
  shape.text = text;
  shape.text.style = {
    typeface: FONT,
    fontSize: options.fontSize ?? 24,
    bold: options.bold ?? false,
    italic: options.italic ?? false,
    color: options.color ?? INK,
    alignment: options.alignment ?? "left",
    verticalAlignment: options.verticalAlignment ?? "top",
    autoFit: options.autoFit ?? "shrinkText",
    wrap: "square",
    insets: options.insets ?? { top: 0, right: 0, bottom: 0, left: 0 },
  };
  return shape;
}


function addSlideTitle(slide, title, number) {
  addShape(slide, `accent-${number}`, { left: 42, top: 38, width: 10, height: 58 }, BLUE);
  addText(
    slide,
    `title-${number}`,
    title,
    { left: 72, top: 32, width: 1120, height: 84 },
    { fontSize: 48, bold: true, verticalAlignment: "middle" },
  );
  addText(
    slide,
    `footer-${number}`,
    String(number),
    { left: 1190, top: 674, width: 48, height: 20 },
    { fontSize: 14, color: MUTED, alignment: "right" },
  );
}


function addBullets(slide, name, items, position, fontSize = 25) {
  const shape = addShape(slide, name, position);
  shape.text.set(items.map((item) => ({
    bulletCharacter: "•",
    marginLeft: 25,
    indent: -14,
    spaceAfter: 12,
    runs: [item],
  })));
  shape.text.style = {
    typeface: FONT,
    fontSize,
    color: INK,
    autoFit: "shrinkText",
    insets: { top: 4, right: 4, bottom: 4, left: 4 },
  };
  return shape;
}


function setNotes(slide, timing, script, sources) {
  const sourceBlock = sources.length ? `\n\n[Sources]\n${sources.join("\n")}` : "";
  slide.speakerNotes.textFrame.setText(`[Timing: ${timing}]\n\n${script}${sourceBlock}`);
  slide.speakerNotes.setVisible(true);
}


async function addImage(slide, name, fileName, position, alt, fit = "contain") {
  const bytes = await fs.readFile(path.join(figureDir, fileName));
  addShape(slide, `${name}-backing`, position, WHITE, RULE, "roundRect");
  return slide.images.add({
    blob: bytes,
    contentType: "image/png",
    alt,
    fit,
    geometry: "roundRect",
    borderRadius: 10,
    position,
  });
}


function addInsightRail(slide, heading, body, position, stat = null) {
  addShape(slide, `${heading}-panel`, position, PANEL, "none", "roundRect");
  if (stat) {
    addText(slide, `${heading}-stat`, stat, { left: position.left + 28, top: position.top + 24, width: position.width - 56, height: 90 }, { fontSize: 56, bold: true, color: BLUE });
  }
  addText(slide, `${heading}-heading`, heading, { left: position.left + 28, top: position.top + (stat ? 120 : 28), width: position.width - 56, height: 62 }, { fontSize: 27, bold: true });
  addText(slide, `${heading}-body`, body, { left: position.left + 28, top: position.top + (stat ? 184 : 96), width: position.width - 56, height: position.height - (stat ? 210 : 122) }, { fontSize: 22, color: MUTED });
}


const scriptEntries = [];
function trackScript(number, title, timing, script, sources) {
  scriptEntries.push({ number, title, timing, script, sources });
}


async function buildDeck() {
  await fs.mkdir(presentationDir, { recursive: true });
  await fs.mkdir(renderDir, { recursive: true });

  const deck = Presentation.create({ slideSize: { width: W, height: H } });

  // Slide 1: sparse Codex Grid-style cover.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addText(slide, "cover-kicker", "AAI 501 FINAL PROJECT", { left: 48, top: 42, width: 470, height: 38 }, { fontSize: 20, bold: true, color: BLUE });
    addText(slide, "cover-title", "Human Activity\nRecognition", { left: 48, top: 150, width: 820, height: 250 }, { fontSize: 82, bold: true, verticalAlignment: "bottom" });
    addText(slide, "cover-subtitle", "From smartphone sensor signals to six daily activities", { left: 50, top: 432, width: 790, height: 72 }, { fontSize: 30, color: MUTED });
    addShape(slide, "cover-accent", { left: 930, top: 0, width: 350, height: 720 }, BLUE);
    addText(slide, "cover-result", "0.9629", { left: 972, top: 210, width: 260, height: 90 }, { fontSize: 64, bold: true, color: WHITE, alignment: "center" });
    addText(slide, "cover-result-label", "best macro F1\nTuned LinearSVC", { left: 972, top: 310, width: 260, height: 90 }, { fontSize: 24, color: WHITE, alignment: "center" });
    addText(slide, "cover-author", "Tim Hays | University of San Diego", { left: 50, top: 566, width: 700, height: 34 }, { fontSize: 20 });
    addText(slide, "cover-repo", REPO_URL, { left: 50, top: 612, width: 710, height: 28 }, { fontSize: 16, color: BLUE });
    const script = "I am presenting my AAI 501 final project on human activity recognition from smartphone sensor data. The central question is whether features created from a phone's accelerometer and gyroscope can identify six common activities: walking, walking upstairs, walking downstairs, sitting, standing, and lying. I compared supervised models, which learn from known activity labels, with clustering, which looks for groups without using those labels. The strongest model is a tuned linear support vector classifier, called LinearSVC in the code. It achieved a macro F1 score of 0.9629 on people who were not used to train the model. Macro F1 gives each activity equal importance and combines two ideas: how many examples the model finds and how often its positive predictions are correct. I will explain how the data were collected, how the model was tuned, what the score means in everyday language, where the model still makes mistakes, and why this controlled benchmark is not the same as clinical readiness. The complete code, sample data, figures, notebook, and written report are available in the GitHub repository shown on this slide.";
    const sources = [REPO_URL];
    setNotes(slide, "1:15", script, sources);
    trackScript(1, "Human Activity Recognition", "1:15", script, sources);
  }

  // Slide 2: context and stakes.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "A phone can become a lightweight activity monitor", 2);
    addText(slide, "question-label", "RESEARCH QUESTION", { left: 72, top: 154, width: 360, height: 34 }, { fontSize: 18, bold: true, color: BLUE });
    addText(slide, "question", "Can sensor-derived features recognize everyday activity accurately on people the model has never seen?", { left: 72, top: 200, width: 690, height: 170 }, { fontSize: 38, bold: true });
    addInsightRail(slide, "Why it matters", "A reliable signal could support fitness feedback, rehabilitation monitoring, mobility assessment, and population health research without specialized hardware.", { left: 820, top: 154, width: 380, height: 430 }, "6 activities");
    addText(slide, "scope", "Scope: processed UCI benchmark data, not a live mobile app or clinical validation.", { left: 72, top: 548, width: 690, height: 56 }, { fontSize: 22, color: MUTED });
    const script = "Human activity recognition translates streams of sensor measurements into labels that describe what a person is doing. That sounds simple, but the organizational value comes from making repeated, low-cost observations possible. A phone already contains accelerometers and gyroscopes, so a successful model could become part of a fitness application, a rehabilitation workflow, a mobility study, or a wellness dashboard. The research question is intentionally narrower than those future applications: can the engineered sensor features recognize everyday activity accurately on participants who were not used for training? This distinction is important. The project tests technical feasibility on a controlled public benchmark. It does not collect live data, make medical recommendations, or claim that the current model is ready for deployment. The health-research literature is encouraging about smartphone activity recognition, but it also emphasizes phone placement, participant diversity, free-living conditions, and reproducibility as major challenges. I use those concerns later when critiquing the result.";
    const sources = [UCI_URL, REVIEW_URL];
    setNotes(slide, "1:35", script, sources);
    trackScript(2, "A phone can become a lightweight activity monitor", "1:35", script, sources);
  }

  // Slide 3: three-stat layout inspired by Codex Grid slide 19.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "10,299 windows create a high-dimensional benchmark", 3);
    addText(slide, "dataset-summary", "The UCI HAR dataset was recorded from a waist-mounted Samsung Galaxy S II at 50 Hz and transformed into fixed-width observation windows.", { left: 72, top: 130, width: 1120, height: 88 }, { fontSize: 24, color: MUTED });
    const stats = [
      ["10,299", "labeled windows"],
      ["30", "volunteers"],
      ["561", "engineered features"],
    ];
    stats.forEach(([value, label], index) => {
      const left = 72 + index * 382;
      addShape(slide, `stat-panel-${index}`, { left, top: 260, width: 340, height: 250 }, PANEL, "none", "roundRect");
      addText(slide, `stat-value-${index}`, value, { left: left + 26, top: 300, width: 288, height: 90 }, { fontSize: 64, bold: true, color: index === 1 ? TEAL : BLUE });
      addText(slide, `stat-label-${index}`, label, { left: left + 26, top: 410, width: 288, height: 48 }, { fontSize: 24, color: MUTED });
    });
    addText(slide, "activities", "Walking | Upstairs | Downstairs | Sitting | Standing | Lying", { left: 72, top: 560, width: 1120, height: 48 }, { fontSize: 27, bold: true, alignment: "center" });
    const script = "The dataset is the Human Activity Recognition Using Smartphones benchmark from the University of California, Irvine, commonly shortened to UCI. This was a controlled experiment, not passive tracking of normal daily life. Thirty volunteers between 19 and 48 years old were asked to perform six specific activities while a Samsung Galaxy S II was fixed at the waist. The sessions were video-recorded so researchers could label the sensor data manually. The phone measured acceleration and rotation in three directions at 50 hertz, meaning 50 readings each second. The researchers filtered and summarized the signals into 10,299 short labeled windows and 561 numerical features. The labels are walking, walking upstairs, walking downstairs, sitting, standing, and lying. The dataset has no reported missing values. Because the phone location, activities, and setting were controlled, the results are best understood as a strong benchmark result rather than proof that the same accuracy would occur during unscripted daily life.";
    const sources = [UCI_URL];
    setNotes(slide, "1:40", script, sources);
    trackScript(3, "10,299 windows create a high-dimensional benchmark", "1:40", script, sources);
  }

  // Slide 4: process diagram, connectors added before nodes.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Every prediction starts with a 2.56-second sensor window", 4);
    const y = 330;
    const xs = [62, 346, 630, 914];
    for (let i = 0; i < 3; i += 1) {
      addShape(slide, `connector-${i}`, { left: xs[i] + 235, top: y + 67, width: 55, height: 1 }, "none", BLUE, "straightConnector1");
    }
    const nodes = [
      ["1", "Sense", "Accelerometer and gyroscope at 50 Hz"],
      ["2", "Window", "2.56 seconds with 50% overlap"],
      ["3", "Engineer", "561 time- and frequency-domain features"],
      ["4", "Classify", "One of six activity labels"],
    ];
    nodes.forEach(([num, title, body], index) => {
      addShape(slide, `node-${index}`, { left: xs[index], top: y, width: 235, height: 210 }, index === 3 ? BLUE : PANEL, "none", "roundRect");
      addText(slide, `node-num-${index}`, num, { left: xs[index] + 18, top: y + 16, width: 42, height: 42 }, { fontSize: 22, bold: true, color: index === 3 ? WHITE : BLUE, alignment: "center" });
      addText(slide, `node-title-${index}`, title, { left: xs[index] + 22, top: y + 74, width: 190, height: 42 }, { fontSize: 28, bold: true, color: index === 3 ? WHITE : INK });
      addText(slide, `node-body-${index}`, body, { left: xs[index] + 22, top: y + 128, width: 190, height: 64 }, { fontSize: 18, color: index === 3 ? WHITE : MUTED });
    });
    addText(slide, "process-note", "The models use engineered feature vectors, not the raw 128-sample windows.", { left: 72, top: 188, width: 1120, height: 60 }, { fontSize: 26, color: MUTED, alignment: "center" });
    const script = "This slide shows the preprocessing behind each prediction. First, the phone recorded acceleration and rotation 50 times per second. The study creators used median and low-pass Butterworth filters to reduce sensor noise. A Butterworth filter is a smooth filter that keeps the slower movement pattern while reducing rapid unwanted fluctuations. They also used a separate low-pass filter to split total acceleration into gravity and body-motion components. Next, they divided the signals into 2.56-second windows containing 128 readings. Consecutive windows overlapped by 50 percent, so half of one window was reused in the next. They calculated motion change, called jerk, three-dimensional magnitudes, averages, variation, energy, correlations, and orientation angles. They also used a Fast Fourier Transform, or FFT, to describe repeating frequency patterns. These calculations produced 561 features, which the dataset creators normalized to a range from negative one to positive one. My project begins with those published features rather than rebuilding the raw signal processing. That means the strong model results depend partly on the quality of this preprocessing.";
    const sources = [UCI_URL];
    setNotes(slide, "1:35", script, sources);
    trackScript(4, "Every prediction starts with a 2.56-second sensor window", "1:35", script, sources);
  }

  // Slide 5: split and evaluation.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "The official split tests unseen people, not recycled windows", 5);
    addShape(slide, "split-line", { left: 118, top: 360, width: 820, height: 2 }, BLUE);
    addShape(slide, "train-dot", { left: 210, top: 340, width: 42, height: 42 }, TEAL, "none", "ellipse");
    addShape(slide, "test-dot", { left: 790, top: 340, width: 42, height: 42 }, ORANGE, "none", "ellipse");
    addText(slide, "train-value", "21 participants", { left: 110, top: 216, width: 320, height: 62 }, { fontSize: 42, bold: true, color: TEAL, alignment: "center" });
    addText(slide, "train-body", "7,352 training windows", { left: 110, top: 286, width: 320, height: 40 }, { fontSize: 24, alignment: "center" });
    addText(slide, "test-value", "9 participants", { left: 686, top: 216, width: 320, height: 62 }, { fontSize: 42, bold: true, color: ORANGE, alignment: "center" });
    addText(slide, "test-body", "2,947 test windows", { left: 686, top: 286, width: 320, height: 40 }, { fontSize: 24, alignment: "center" });
    addInsightRail(slide, "Evaluation", "Use five-fold GroupKFold on training participants. Test four C values. Select by macro F1. Evaluate the refitted winner once on the untouched test participants.", { left: 986, top: 168, width: 245, height: 410 });
    addText(slide, "split-takeaway", "No participant appears in both supervised splits.", { left: 118, top: 438, width: 820, height: 58 }, { fontSize: 30, bold: true, alignment: "center" });
    const script = "The official split tests whether the model works on new people. Twenty-one participants contribute 7,352 training windows, and nine different participants contribute 2,947 test windows. No person appears in both groups. This is important because nearby windows from one person can look very similar; placing that person's windows in both training and testing could make the score look better than it really is. During tuning, I use five-fold grouped cross-validation, called GroupKFold in scikit-learn. This means the training participants are divided into five groups, and every window from one person always stays in the same group. The search tests four values of C for logistic regression and LinearSVC. C controls the tradeoff between fitting the training examples closely and keeping a simpler boundary; smaller C values apply stronger regularization. StandardScaler is kept inside each model pipeline. It recenters and rescales each feature using only the current training fold, which prevents information from the validation fold from leaking into training. The nine official test participants remain untouched until the final evaluation.";
    const sources = [UCI_URL, REPO_URL];
    setNotes(slide, "1:40", script, sources);
    trackScript(5, "The official split tests unseen people, not recycled windows", "1:40", script, sources);
  }

  // Slide 6: four-point grid inspired by Codex Grid slide 13.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Four algorithms answer two different questions", 6);
    const items = [
      ["Logistic regression", "Linear probabilistic baseline", BLUE],
      ["Linear SVM", "Maximum-margin classifier", TEAL],
      ["Random forest", "Nonlinear tree ensemble and importance", ORANGE],
      ["K-means + PCA", "Unsupervised structure and visualization", "#6D6AA5"],
    ];
    items.forEach(([title, body, color], index) => {
      const left = index % 2 === 0 ? 72 : 660;
      const top = index < 2 ? 170 : 420;
      addShape(slide, `method-rule-${index}`, { left, top, width: 12, height: 150 }, color);
      addText(slide, `method-title-${index}`, title, { left: left + 34, top, width: 510, height: 52 }, { fontSize: 31, bold: true });
      addText(slide, `method-body-${index}`, body, { left: left + 34, top: top + 70, width: 510, height: 82 }, { fontSize: 23, color: MUTED });
    });
    addText(slide, "method-note", "Established algorithms were adapted through a consistent experiment; no new algorithm was invented.", { left: 72, top: 620, width: 1110, height: 46 }, { fontSize: 20, color: MUTED, italic: true });
    const script = "The project uses two broad kinds of machine learning. Supervised classification learns from activity labels. Unsupervised clustering looks for patterns without seeing the labels. Logistic regression is the first supervised baseline. It learns linear class boundaries and can provide estimated probabilities. The linear support vector machine, or linear SVM, also learns linear boundaries, but it tries to create the widest possible separation between classes. LinearSVC is scikit-learn's implementation of that idea. Random forest combines many decision trees and can capture nonlinear patterns. For the unsupervised part, k-means places observations into groups based on distance. Principal component analysis, or PCA, compresses the 561 features into a two-dimensional view for visualization. These are established published algorithms; I did not invent a new method. My contribution is the experimental design: testing on different people, tuning without participant leakage, applying model-appropriate scaling, comparing common metrics, and explaining errors and feature importance.";
    const sources = [SVM_URL, RF_URL, SKLEARN_URL];
    setNotes(slide, "1:55", script, sources);
    trackScript(6, "Four algorithms answer two different questions", "1:55", script, sources);
  }

  // Slide 7: class balance image split inspired by Codex Grid slide 8.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Class balance is modest enough for macro metrics", 7);
    await addImage(slide, "class-balance", "class_distribution.png", { left: 56, top: 136, width: 780, height: 500 }, "Bar chart of activity counts in the UCI training and test splits");
    addInsightRail(slide, "Modeling consideration", "The full class totals range from 1,406 walking-downstairs windows to 1,944 lying windows. Accuracy is still useful, but macro F1 keeps each activity equally important.", { left: 870, top: 150, width: 340, height: 430 }, "38%");
    const script = "The six activities do not have exactly the same number of examples, but the imbalance is moderate. Lying has 1,944 windows, while walking downstairs, the smallest class, has 1,406. The largest class is about 38 percent larger than the smallest. Accuracy is still useful because it reports the overall percentage of correct predictions. I also report macro precision, macro recall, and macro F1. Precision asks: when the model predicts an activity, how often is it correct? Recall asks: of all the real examples of that activity, how many did the model find? F1 combines precision and recall. The word macro means I calculate the score for each activity and then average the six scores equally, so a larger class cannot dominate the result. Because the imbalance is modest, I keep the official data rather than creating synthetic examples. Separating participants is a more important concern than resampling classes in this dataset.";
    const sources = [UCI_URL, REPO_URL];
    setNotes(slide, "1:25", script, sources);
    trackScript(7, "Class balance is modest enough for macro metrics", "1:25", script, sources);
  }

  // Slide 8: PCA labels.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "PCA reveals broad structure, not clean six-way separation", 8);
    await addImage(slide, "pca-labels", "pca_activity_projection.png", { left: 50, top: 126, width: 830, height: 520 }, "PCA projection colored by known activity labels");
    addInsightRail(slide, "Visual reading", "Stationary and locomotion regions differ broadly, but related classes overlap. Two principal components are a diagnostic view, not the classifier input.", { left: 910, top: 152, width: 310, height: 420 });
    const script = "Principal component analysis, or PCA, gives a simplified picture of the 561-feature dataset. The horizontal axis, labeled PC1 or sometimes PCA1, is the first principal component. It is a weighted combination of all 561 features chosen to capture the largest amount of variation in the data. The vertical axis, PC2 or PCA2, is a second weighted combination that captures the next-largest amount of variation while pointing in a different direction from PC1. These axes are not individual sensors and they are not activity labels; they are summary coordinates created by PCA. Each point is one 2.56-second observation window, and its color shows the known activity. Sitting and standing overlap strongly, while stationary and moving activities show broader separation. This two-dimensional picture throws away information, so it cannot show everything the models use. The classifiers and k-means still use all 561 features. The plot is helpful because it previews why a supervised model can separate overlapping classes better than simple distance-based clustering.";
    const sources = [REPO_URL, UCI_URL];
    setNotes(slide, "1:35", script, sources);
    trackScript(8, "PCA reveals broad structure, not clean six-way separation", "1:35", script, sources);
  }

  // Slide 9: native chart with interpretation rail.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Grouped tuning confirms LinearSVC with C = 0.1", 9);
    await addImage(slide, "tuned-comparison", "tuned_model_comparison_macro_f1.png", { left: 50, top: 144, width: 750, height: 490 }, "Baseline and tuned macro F1 comparison on the official test set");
    addInsightRail(slide, "Selected model", "Five-fold grouped CV:\nC = 0.1\nCV macro F1: 0.9364\n\nOfficial test:\nAccuracy: 0.9620\nMacro F1: 0.9629\n\nBaseline SVM: 0.9626", { left: 830, top: 158, width: 380, height: 440 }, "0.9629");
    const script = "This slide compares the original models with the tuned versions. Five-fold participant-grouped cross-validation selected C equal to 0.1 for both linear models. Cross-validation means repeatedly training on part of the training participants and checking performance on a different held-out group. LinearSVC had the better average validation macro F1 score, 0.9364 compared with 0.9339 for logistic regression, so I selected LinearSVC before looking at the official test results. On the nine test participants, tuned LinearSVC achieved 96.20 percent accuracy and a macro F1 of 0.9629. In practical terms, the model was correct on about 96 out of every 100 windows, while also performing consistently across the six activities. Its macro F1 improved by only 0.0004 over the original LinearSVC. That is a tiny change, so tuning mainly confirms that the original model was already strong. Tuned logistic regression scored slightly below its original version on this one test set. That can happen because tuning improves the average validation estimate, not a guaranteed outcome on every future sample.";
    const sources = [REPO_URL];
    setNotes(slide, "1:50", script, sources);
    trackScript(9, "Grouped tuning confirms LinearSVC with C = 0.1", "1:50", script, sources);
  }

  // Slide 10: confusion matrix.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Sitting versus standing drives most remaining error", 10);
    await addImage(slide, "confusion", "best_model_confusion_matrix.png", { left: 54, top: 126, width: 760, height: 540 }, "Tuned LinearSVC confusion matrix for six activity classes");
    addInsightRail(slide, "Largest error", "61 of 491 sitting windows were predicted as standing. Sitting recall falls to 0.8676, while standing precision is 0.8778.", { left: 850, top: 154, width: 360, height: 410 }, "61");
    const script = "A confusion matrix shows which activities the model gets right and which ones it mixes up. Each row is the true activity, each column is the predicted activity, and the diagonal cells are correct predictions. The largest mistake is sitting predicted as standing: 61 of the 491 sitting windows receive the standing label. Sitting recall is 0.8676, which means the model finds about 87 percent of the true sitting windows. Standing recall is much higher at about 97 percent, but standing precision is about 88 percent because many sitting windows are incorrectly added to the standing predictions. This one-way pattern makes sense because both activities involve little movement and differ mainly in posture and phone orientation relative to gravity. By comparison, the model correctly identifies 494 of 496 walking windows and 526 of 537 lying windows. The overall score is strong, but the matrix shows that performance is not equally strong for every activity.";
    const sources = [REPO_URL];
    setNotes(slide, "1:55", script, sources);
    trackScript(10, "Sitting versus standing drives most remaining error", "1:55", script, sources);
  }

  // Slide 11: class F1.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Locomotion is nearly solved; sitting remains the weak spot", 11);
    await addImage(slide, "class-f1", "best_model_class_f1.png", { left: 56, top: 142, width: 790, height: 470 }, "Bar chart of Linear SVM F1 score by activity");
    addInsightRail(slide, "Class pattern", "Downstairs, lying, and walking exceed 0.98 F1. Sitting is lowest at 0.9132. Macro F1 makes that weakness visible even with strong headline accuracy.", { left: 880, top: 160, width: 330, height: 410 });
    const script = "This chart shows the F1 score for each activity. F1 combines precision and recall, so a high value means the model both finds most examples of an activity and avoids assigning that label incorrectly. Walking downstairs is highest at about 0.992, followed by lying at 0.990, walking at 0.984, and walking upstairs at 0.977. Standing is lower at 0.922, and sitting is lowest at 0.913. All six scores are strong, but the gap is important. Overall accuracy alone might suggest the model is equally reliable for every activity, while this chart makes the sitting and standing weakness visible. Macro F1 averages these six class-level scores equally. A future experiment could first separate movement from stationary posture and then classify within those broader categories, but that new design would need its own participant-grouped validation.";
    const sources = [REPO_URL];
    setNotes(slide, "1:30", script, sources);
    trackScript(11, "Locomotion is nearly solved; sitting remains the weak spot", "1:30", script, sources);
  }

  // Slide 12: k-means.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "K-means finds real structure, but labels add information", 12);
    await addImage(slide, "clusters", "kmeans_pca_clusters.png", { left: 52, top: 128, width: 820, height: 525 }, "K-means cluster assignments projected into PCA space");
    addInsightRail(slide, "Cluster agreement", "Adjusted Rand index: 0.4192\nNormalized mutual information: 0.5592\nHomogeneity: 0.5407\nCompleteness: 0.5790", { left: 900, top: 150, width: 320, height: 430 }, "0.5592");
    const script = "The clustering result is more modest than the supervised result. K-means uses all standardized features and tries to place similar windows into six groups without seeing the activity labels. The adjusted Rand index, or ARI, is 0.4192. ARI measures how closely the clusters match the known labels after correcting for agreement that could happen by chance; one is a perfect match and a value near zero is close to chance. Normalized mutual information, or NMI, is 0.5592. NMI measures how much information the cluster assignments and activity labels share on a scale from zero to one. These middle-range values mean the clusters contain real activity structure, but they do not match the six labels one-for-one. In the chart, color shows the k-means cluster and marker shape shows the true activity. Supervised models perform better because they use labeled examples to learn boundaries, while k-means only groups points by distance from a center.";
    const sources = [REPO_URL];
    setNotes(slide, "1:50", script, sources);
    trackScript(12, "K-means finds real structure, but labels add information", "1:50", script, sources);
  }

  // Slide 13: feature importance.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Gravity and orientation dominate the interpretable signal", 13);
    await addImage(slide, "importance", "random_forest_feature_importance.png", { left: 48, top: 132, width: 820, height: 520 }, "Top random forest feature importances");
    addInsightRail(slide, "Top signals", "tGravityAcc mean and minimum on X and Y, orientation angles, and gravity-acceleration energy lead the ranking.", { left: 900, top: 154, width: 320, height: 400 });
    addText(slide, "importance-caution", "Importance is descriptive, not causal.", { left: 900, top: 580, width: 320, height: 52 }, { fontSize: 22, bold: true, color: ORANGE, alignment: "center" });
    const script = "Random forest is not the most accurate model, but it helps describe which features were useful to its decision trees. The leading features measure average and minimum gravity acceleration, phone angle, and gravity-related energy. In plain language, the model relies heavily on how the phone is oriented relative to gravity and how much it moves. That is physically reasonable: gravity and orientation help separate lying, sitting, and standing, while acceleration energy and jerk, meaning rapid change in motion, help separate moving activities. The importance values are based on how much each feature reduces mixed activity labels when a tree splits the data. They are descriptive, not causal. Related features can divide the credit among themselves, and a high importance value does not mean that a sensor measurement causes an activity or health outcome. Testing shuffled features on held-out participants would provide stronger evidence about which sensor families are truly necessary.";
    const sources = [REPO_URL, RF_URL];
    setNotes(slide, "1:45", script, sources);
    trackScript(13, "Gravity and orientation dominate the interpretable signal", "1:45", script, sources);
  }

  // Slide 14: limitations.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Strong benchmark results do not equal clinical readiness", 14);
    const limits = [
      ["Controlled collection", "Scripted activities and a waist-mounted phone differ from free-living use."],
      ["Limited population", "Thirty adults ages 19-48 do not represent older or mobility-impaired populations."],
      ["Modest tuning scope", "One parameter and four values for two models; no repeated or nested validation."],
      ["Deployment unknowns", "Latency, battery, privacy, fairness, drift, and device variation were not measured."],
    ];
    limits.forEach(([title, body], index) => {
      const left = index % 2 === 0 ? 72 : 660;
      const top = index < 2 ? 170 : 410;
      addText(slide, `limit-number-${index}`, `0${index + 1}`, { left, top, width: 72, height: 60 }, { fontSize: 36, bold: true, color: ORANGE });
      addText(slide, `limit-title-${index}`, title, { left: left + 82, top, width: 470, height: 48 }, { fontSize: 29, bold: true });
      addText(slide, `limit-body-${index}`, body, { left: left + 82, top: top + 64, width: 470, height: 92 }, { fontSize: 21, color: MUTED });
    });
    const script = "The model should be judged in proportion to the evidence. First, this was a controlled study. Participants performed scripted activities while the phone stayed at the waist. That is different from free-living use, where a phone may be in a hand, pocket, bag, or on a table. Second, the study included only 30 adults between 19 and 48 years old. Results may not transfer to older adults, people with mobility limitations, or different movement patterns. Third, the tuning was intentionally modest: one setting called C, four possible values, two linear models, and five participant groups. The study did not tune the random forest or repeat the grouped validation many times. LinearSVC also produces decision scores rather than reliable probabilities unless an extra calibration step is added. Finally, I did not measure speed, memory, battery use, privacy, fairness, differences between phone models, or changes in behavior over time. The strongest next step is testing the full pipeline with more diverse people under unscripted daily-life conditions.";
    const sources = [UCI_URL, REVIEW_URL, REPO_URL];
    setNotes(slide, "2:00", script, sources);
    trackScript(14, "Strong benchmark results do not equal clinical readiness", "2:00", script, sources);
  }

  // Slide 15: transparency and reproducibility.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "The submission is reproducible and the assistance is disclosed", 15);
    addText(slide, "repo-heading", "ONE-COMMAND ANALYSIS", { left: 72, top: 174, width: 440, height: 42 }, { fontSize: 20, bold: true, color: BLUE });
    addText(slide, "repo-command", "python3 scripts/run_initial_analysis.py", { left: 72, top: 230, width: 560, height: 68 }, { fontSize: 28, bold: true, fill: PANEL, insets: { top: 16, right: 18, bottom: 12, left: 18 }, geometry: "roundRect" });
    addBullets(slide, "repo-items", ["Official archive cached locally", "Tracked 60-row sample in Git", "Grouped-CV tables and figures checked", "Executed notebook and public GitHub repository"], { left: 72, top: 330, width: 520, height: 240 }, 23);
    addText(slide, "ai-heading", "AI ASSISTANCE DISCLOSURE", { left: 700, top: 174, width: 470, height: 42 }, { fontSize: 20, bold: true, color: ORANGE });
    addText(slide, "ai-body", "OpenAI Codex assisted with repository scaffolding, portions of code and prose, APA formatting, and slide structure. The analysis was rerun against the official archive, outputs were checked, and responsibility for understanding and presenting the work remains with me.", { left: 700, top: 232, width: 470, height: 258 }, { fontSize: 24 });
    addText(slide, "contrib", "Individual project: Tim Hays", { left: 700, top: 526, width: 470, height: 42 }, { fontSize: 23, bold: true });
    addText(slide, "repo-url", REPO_URL, { left: 72, top: 620, width: 1080, height: 30 }, { fontSize: 18, color: BLUE, alignment: "center" });
    const script = "Reproducibility and academic integrity are part of the deliverable. The analysis can be rerun from the project root with one command. If needed, the loader downloads and saves a local copy of the official UCI archive. The large raw archive stays out of normal Git history, while a 60-row sample with all feature columns is included for quick inspection. The workflow saves the original model scores, every tuning candidate, the selected settings, final comparisons, figures, an executed notebook, and a written summary. The repository also includes builder scripts for the paper and presentation. This is an individual project. My contribution includes selecting the topic and dataset, defining the experiment, directing the repository and submission requirements, reviewing the outputs, and presenting the final work. OpenAI Codex, an artificial-intelligence coding assistant, helped scaffold the repository, draft portions of code and prose, format the paper, and structure the presentation. I reran the analysis against the official data and checked the reported metrics. Artificial intelligence was not used to fabricate data, labels, citations, or results.";
    const sources = [REPO_URL];
    setNotes(slide, "1:35", script, sources);
    trackScript(15, "The submission is reproducible and the assistance is disclosed", "1:35", script, sources);
  }

  // Slide 16: close in the sparse Codex Grid ending style.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addText(slide, "close-kicker", "FINAL TAKEAWAY", { left: 48, top: 42, width: 360, height: 36 }, { fontSize: 20, bold: true, color: BLUE });
    addText(slide, "close-title", "Labels turn overlapping\nsensor structure into\nreliable activity decisions.", { left: 48, top: 150, width: 940, height: 300 }, { fontSize: 66, bold: true, verticalAlignment: "bottom" });
    addText(slide, "close-metrics", "0.9629 macro F1  |  C = 0.1  |  0.4192 clustering ARI  |  sitting vs. standing remains hardest", { left: 50, top: 522, width: 1130, height: 60 }, { fontSize: 24, color: MUTED });
    addText(slide, "close-next", "Next: repeated grouped CV, tree tuning, calibration, and free-living validation", { left: 50, top: 610, width: 1100, height: 42 }, { fontSize: 23, bold: true, color: BLUE });
    addText(slide, "close-number", "16", { left: 1190, top: 674, width: 48, height: 20 }, { fontSize: 14, color: MUTED, alignment: "right" });
    const script = "The final takeaway is that the 561 engineered smartphone features contain strong activity information, but the known labels are essential. Participant-grouped tuning selected LinearSVC with C equal to 0.1. On people the model had never seen, it was correct on about 96 percent of windows and achieved a macro F1 of 0.9629, meaning performance remained strong when all six activities were weighted equally. K-means clustering, which did not use labels, had an adjusted Rand index of 0.4192, showing only moderate agreement with the real activities. Tuning improved LinearSVC by a very small amount, so the main conclusion is that the original linear model was already strong. Sitting versus standing remains the clearest weakness, and gravity and phone orientation are the most important random forest signals. This supports smartphone activity recognition as a promising technical foundation, not a finished medical product. The next step is testing with more diverse people, natural phone locations, and unscripted daily behavior. After I record this presentation, I will place the final YouTube or Vimeo link on the title slide before submission.";
    const sources = [REPO_URL, UCI_URL];
    setNotes(slide, "1:20", script, sources);
    trackScript(16, "Labels turn overlapping sensor structure into reliable activity decisions", "1:20", script, sources);
  }

  for (const [index, slide] of deck.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const png = await deck.export({ slide, format: "png", scale: 1 });
    await writeBlob(path.join(renderDir, `${stem}.png`), png);
    const layout = await slide.export({ format: "layout" });
    await fs.writeFile(path.join(renderDir, `${stem}.layout.json`), await layout.text());
  }

  const montage = await deck.export({ format: "webp", montage: true, scale: 1 });
  await writeBlob(path.join(renderDir, "deck-montage.webp"), montage);

  const pptx = await PresentationFile.exportPptx(deck);
  await pptx.save(finalPptx);

  const scriptMarkdown = [
    "# HAR Final Project Presentation Script",
    "",
    "Estimated delivery time: 23-27 minutes at a natural pace, including brief pauses.",
    "",
    "Add the final recording URL to slide 1 after uploading the final recording.",
    "",
    ...scriptEntries.flatMap((entry) => [
      `## Slide ${entry.number}: ${entry.title}`,
      "",
      `Target time: ${entry.timing}`,
      "",
      entry.script,
      "",
      "Sources:",
      ...entry.sources.map((source) => `- ${source}`),
      "",
    ]),
  ].join("\n");
  await fs.writeFile(scriptPath, scriptMarkdown, "utf8");

  console.log(`Created ${finalPptx}`);
  console.log(`Created ${scriptPath}`);
}


buildDeck().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
