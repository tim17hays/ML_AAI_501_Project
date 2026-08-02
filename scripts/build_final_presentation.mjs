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
    addText(slide, "cover-result", "0.9626", { left: 972, top: 210, width: 260, height: 90 }, { fontSize: 64, bold: true, color: WHITE, alignment: "center" });
    addText(slide, "cover-result-label", "best macro F1\nLinear SVM", { left: 972, top: 310, width: 260, height: 90 }, { fontSize: 24, color: WHITE, alignment: "center" });
    addText(slide, "cover-author", "Tim Hays | University of San Diego", { left: 50, top: 566, width: 700, height: 34 }, { fontSize: 20 });
    addText(slide, "cover-repo", REPO_URL, { left: 50, top: 612, width: 710, height: 28 }, { fontSize: 16, color: BLUE });
    addText(slide, "cover-recording", "Recording link: add final YouTube or Vimeo URL after recording", { left: 50, top: 652, width: 820, height: 24 }, { fontSize: 14, color: MUTED });
    const script = "I am presenting my AAI 501 final project on human activity recognition from smartphone sensor data. The central question is whether accelerometer and gyroscope features from a consumer phone can identify six common activities: walking, walking upstairs, walking downstairs, sitting, standing, and lying. I built a reproducible comparison that combines supervised classification with unsupervised clustering and feature interpretation. The strongest model in the tested configuration is a linear support vector machine with a macro F1 score of 0.9626. During the presentation I will explain why that result is strong, where the model still fails, what the clustering analysis contributes, and why the benchmark should not be confused with clinical readiness. The complete code, sample data, figures, notebook, and written report are available in the GitHub repository shown on this slide.";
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
    const script = "The dataset is the UCI Human Activity Recognition Using Smartphones benchmark. Thirty volunteers between 19 and 48 years old performed six activities while wearing a Samsung Galaxy S II at the waist. The phone recorded three-axis acceleration and angular velocity at 50 hertz. The original signals were filtered, segmented into 2.56-second windows with 50 percent overlap, and summarized into 561 time- and frequency-domain variables. That feature engineering produces 10,299 labeled windows. The six target labels are walking, walking upstairs, walking downstairs, sitting, standing, and the dataset label spelled LAYING, which I describe as lying in prose. The data have no reported missing values. This is not a small, raw-signal exercise. It is a high-dimensional classification problem where the representation already includes gravity, body acceleration, jerk, energy, correlation, and angle features. That detail helps explain why linear classifiers perform so well later in the analysis.";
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
    const script = "This slide shows the data pipeline behind every prediction. First, the phone captures acceleration and angular velocity at 50 hertz. Second, the signals are divided into windows lasting 2.56 seconds with half of each window overlapping the next one. Third, the dataset creators transform each window into 561 engineered features. These include means, standard deviations, energy measures, frequency-domain summaries, jerk signals, gravity components, and orientation angles. Finally, a classifier maps that feature vector to one of the six activity labels. My project starts from the engineered vectors rather than reconstructing the raw signal-processing pipeline. That is an important scope decision and also an important limitation. The strong model results depend partly on the quality of the published preprocessing. In a real mobile system, the organization would also need to implement the windowing, filtering, and feature computation efficiently and consistently across devices before the classifier could produce comparable results.";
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
    addInsightRail(slide, "Evaluation", "Standardize linear and distance-based models. Fix random state at 42. Compare accuracy and macro precision, recall, and F1. Select by macro F1.", { left: 986, top: 168, width: 245, height: 410 });
    addText(slide, "split-takeaway", "No participant appears in both supervised splits.", { left: 118, top: 438, width: 820, height: 58 }, { fontSize: 30, bold: true, alignment: "center" });
    const script = "The official dataset split is one of the strongest parts of the experimental design. Twenty-one participants contribute 7,352 training windows, and nine different participants contribute 2,947 test windows. No person appears in both supervised splits. That matters because randomly splitting individual windows could place nearly adjacent windows from the same person into training and testing, allowing the model to benefit from subject-specific patterns. Preserving the published split makes the evaluation closer to the real question: can the model generalize to unseen people? For preprocessing, I place StandardScaler inside the logistic regression and linear SVM pipelines. I also standardize before k-means and PCA because those methods use Euclidean geometry. Random forest uses the normalized features without additional scaling. I report accuracy plus macro precision, recall, and F1. Macro F1 is the primary comparison metric because it gives each activity equal weight and balances false positives with false negatives.";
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
    const script = "The assignment requires at least two types of artificial intelligence or machine learning algorithms. I use supervised classification and unsupervised clustering. Within supervised learning, logistic regression is the linear baseline. It is fast and can provide class probabilities, but a single linear boundary may underfit. Linear SVM also learns linear boundaries, but it maximizes the margin around those boundaries and is well suited to high-dimensional data. Random forest provides the nonlinear comparison and exposes impurity-based feature importance. For the unsupervised component, k-means tests whether the feature space naturally forms six groups, and PCA provides a two-dimensional visual projection. These are established published algorithms implemented through scikit-learn. I did not invent a new algorithm. My adaptation is the experimental design: consistent subject-separated data, model-specific scaling, common metrics, clustering validation, error analysis, and interpretation. This also mirrors course topics in classification, trees, clustering, dimensionality reduction, and the machine learning lifecycle.";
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
    const script = "Exploratory analysis shows that the six classes are not perfectly equal, but the imbalance is moderate. Across the complete dataset, lying has 1,944 windows, standing 1,906, sitting 1,777, walking 1,722, walking upstairs 1,544, and walking downstairs 1,406. The largest class is about 38 percent larger than the smallest. That is enough to justify class-aware reporting, but not so severe that accuracy becomes meaningless. The bar chart also shows that the training and test splits preserve similar broad activity proportions. I therefore report accuracy for an intuitive overall rate and macro precision, recall, and F1 for equal class weighting. This exploratory step also supports the decision not to resample the data. Synthetic oversampling would add complexity without a clear imbalance problem and could distort the official benchmark. The more important modeling concern is participant separation, which the official split already handles.";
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
    const script = "PCA gives a visual summary of the standardized 561-dimensional feature space. Each point is one observation window, and color represents the known activity. The main takeaway is not that six classes fall into six clean islands. Instead, broad structure is visible while related activities overlap. The stationary activities occupy a different region from much of the locomotion data, and walking-upstairs and walking-downstairs extend along similar directions. Sitting and standing overlap substantially, which foreshadows the confusion matrix. PCA is only a visualization here. The classifiers and k-means use all 561 standardized or normalized features, not only these two components. That distinction matters because a two-dimensional projection discards most of the variance and can make classes appear more mixed than they are in the full space. Still, the plot gives an intuitive explanation for two later results: supervised models can draw useful boundaries through overlapping regions, while k-means has difficulty forcing the data into six spherical groups.";
    const sources = [REPO_URL, UCI_URL];
    setNotes(slide, "1:35", script, sources);
    trackScript(8, "PCA reveals broad structure, not clean six-way separation", "1:35", script, sources);
  }

  // Slide 9: native chart with interpretation rail.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Linear SVM wins, but logistic regression is close", 9);
    slide.charts.add("bar", {
      position: { left: 62, top: 152, width: 710, height: 470 },
      categories: ["Random Forest", "Logistic Regression", "Linear SVM"],
      series: [{ name: "Macro F1", values: [0.9263, 0.9544, 0.9626], fill: BLUE }],
      barOptions: { direction: "bar", grouping: "clustered", gapWidth: 48 },
      hasLegend: false,
      dataLabels: { showValue: true, position: "outEnd", textStyle: { fill: INK, fontSize: 16, bold: true } },
      xAxis: { min: 0.88, max: 0.98, majorUnit: 0.02, numberFormatCode: "0.00", majorGridlines: { style: "solid", fill: "#DCE2E6", width: 1 }, textStyle: { fill: MUTED, fontSize: 14 } },
      yAxis: { line: { style: "solid", fill: RULE, width: 1 }, textStyle: { fill: INK, fontSize: 16 } },
      chartFill: WHITE,
      chartLine: { style: "solid", fill: WHITE, width: 0 },
      plotAreaFill: WHITE,
      plotAreaLine: { style: "solid", fill: WHITE, width: 0 },
    });
    addInsightRail(slide, "Best model", "Accuracy: 0.9620\nMacro precision: 0.9649\nMacro recall: 0.9616\n\nThe linear feature space is already highly informative; extra nonlinear complexity did not improve this test.", { left: 830, top: 158, width: 380, height: 440 }, "0.9626");
    const script = "This is the central supervised comparison. Linear SVM produces the highest macro F1 at 0.9626 and accuracy at 0.9620. Logistic regression is close behind with macro F1 of 0.9544 and accuracy of 0.9545. Random forest remains strong at 0.9263 macro F1 and 0.9281 accuracy, but it trails both linear methods. The difference between linear SVM and logistic regression is about eight-tenths of one percentage point in macro F1, while the difference between linear SVM and random forest is about 3.6 points. The ordering suggests that the published feature engineering has already transformed the sensor signals into a space where linear boundaries work very well. More algorithmic complexity did not improve the official test set. In practice, logistic regression might still be selected when calibrated probabilities or coefficient inspection matter. Linear SVM is the better choice here when the primary objective is predictive performance and decision scores are sufficient.";
    const sources = [REPO_URL];
    setNotes(slide, "1:50", script, sources);
    trackScript(9, "Linear SVM wins, but logistic regression is close", "1:50", script, sources);
  }

  // Slide 10: confusion matrix.
  {
    const slide = deck.slides.add();
    slide.background.fill = WHITE;
    addSlideTitle(slide, "Sitting versus standing drives most remaining error", 10);
    await addImage(slide, "confusion", "best_model_confusion_matrix.png", { left: 54, top: 126, width: 760, height: 540 }, "Linear SVM confusion matrix for six activity classes");
    addInsightRail(slide, "Largest error", "56 of 491 sitting windows were predicted as standing. Sitting recall falls to 0.8717, while standing precision is 0.8870.", { left: 850, top: 154, width: 360, height: 410 }, "56");
    const script = "The confusion matrix shows where the overall score hides meaningful weakness. The largest off-diagonal cell is sitting predicted as standing: 56 of the 491 sitting windows receive the standing label. Sitting recall is therefore 0.8717, the lowest class recall. Standing recall is much higher at 0.9737, but standing precision falls to 0.8870 because many sitting examples enter the standing prediction column. The error is asymmetric; the model expands the standing region into sitting more often than the reverse. This pattern is plausible because both activities involve limited movement and differ primarily through posture and gravity orientation. In contrast, walking has 493 correct predictions out of 496, and lying has 530 correct out of 537. The operational interpretation is that a broad mobility system may be more dependable than a system that must distinguish fine-grained sedentary postures. A rehabilitation application would need to decide whether that specific error is acceptable before using the model.";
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
    addInsightRail(slide, "Class pattern", "Walking, downstairs, and lying exceed 0.98 F1. Sitting is lowest at 0.9126. Macro F1 makes that weakness visible even with a strong headline accuracy.", { left: 880, top: 160, width: 330, height: 410 });
    const script = "The class-level F1 chart makes the same pattern easier to compare. Lying is highest at approximately 0.9916. Walking and walking downstairs are both around 0.984. Walking upstairs is approximately 0.9745. Standing is lower at 0.9283, and sitting is lowest at 0.9126. These are still strong values, but the difference matters because a single overall accuracy score could make the model appear uniformly reliable. Macro F1 protects against that interpretation by averaging the class F1 scores equally. The chart also suggests a sensible future experiment: group the labels into broader movement and posture categories or build a hierarchical classifier. A first stage could separate locomotion from stationary posture, and a second model could specialize in sitting versus standing. That design might improve the difficult boundary, but it would need to be validated without using the test set for repeated model selection. The current project reports the baseline rather than claiming that extension has already been tested.";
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
    const script = "The unsupervised result is deliberately more modest. K-means uses six clusters, 20 initial centroid seeds, and all standardized features. The adjusted Rand index is 0.4192 and normalized mutual information is 0.5592. Homogeneity is 0.5407, completeness is 0.5790, and V-measure is 0.5592. Those values indicate meaningful alignment, but not a one-to-one match between clusters and activity labels. The visualization colors points by cluster and uses marker shape for the true activity. Clusters divide the broad geometry, but related activities share regions and the data are elongated rather than spherical. This does not contradict the supervised result. Supervised models use labels to place boundaries through overlapping regions, while k-means only minimizes distance to centroids. The gap between 0.9626 macro F1 and 0.4192 ARI therefore illustrates the value of labeled examples and the limitation of simple centroid geometry. It also shows why the clustering analysis should be interpreted as exploratory, not as an alternative deployable classifier.";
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
    const script = "Random forest is not the accuracy winner, but it contributes interpretation. The leading feature is the mean gravity acceleration on the X axis, followed by the minimum gravity acceleration on X, the angle between X and the mean gravity direction, the mean gravity acceleration on Y, and gravity-acceleration energy on X. The top of the ranking is therefore dominated by gravity, orientation, and posture signals. That is physically sensible. Phone orientation relative to gravity should help separate lying, sitting, and standing, while acceleration energy and jerk help distinguish movement. In a health or rehabilitation context, these results could guide feature reduction, sensor summaries, or posture-monitoring research. The caution is equally important: these are impurity-based random forest importances. Correlated engineered features can share or redistribute importance, and importance does not establish that a variable causes an activity or a health outcome. Permutation importance on held-out participants or grouped feature ablation would provide stronger evidence about which sensor families are truly necessary.";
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
      ["Baseline comparison", "One fixed configuration per model; no subject-grouped tuning or calibration."],
      ["Deployment unknowns", "Latency, battery, privacy, fairness, drift, and device variation were not measured."],
    ];
    limits.forEach(([title, body], index) => {
      const left = index % 2 === 0 ? 72 : 660;
      const top = index < 2 ? 170 : 410;
      addText(slide, `limit-number-${index}`, `0${index + 1}`, { left, top, width: 72, height: 60 }, { fontSize: 36, bold: true, color: ORANGE });
      addText(slide, `limit-title-${index}`, title, { left: left + 82, top, width: 470, height: 48 }, { fontSize: 29, bold: true });
      addText(slide, `limit-body-${index}`, body, { left: left + 82, top: top + 64, width: 470, height: 92 }, { fontSize: 21, color: MUTED });
    });
    const script = "The model should be critiqued in proportion to the evidence. First, the dataset is controlled. Activities were scripted and the phone was fixed at the waist, unlike free-living use where phones move between hands, pockets, bags, and surfaces. Second, the participant pool is small and relatively young. Results may not transfer to older adults, people with mobility impairments, or different gait patterns. Third, this is a reproducible baseline comparison, not an exhaustive tuned benchmark. I used one fixed configuration per classifier and the official test split. A stronger model-selection process would use subject-grouped cross-validation inside the training participants, followed by one untouched final test. Linear SVM also lacks calibrated probabilities by default. Finally, deployment characteristics were not measured: latency, memory, battery use, privacy, fairness, device variation, and concept drift. The next-step plan is to tune within grouped validation, compare reduced feature sets, calibrate the winner, and test external free-living data with domain experts involved in defining acceptable errors.";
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
    addBullets(slide, "repo-items", ["Official archive cached locally", "Tracked 60-row sample in Git", "CSV, JSON, notebook, and figures checked", "Public GitHub repository"], { left: 72, top: 330, width: 520, height: 240 }, 23);
    addText(slide, "ai-heading", "AI ASSISTANCE DISCLOSURE", { left: 700, top: 174, width: 470, height: 42 }, { fontSize: 20, bold: true, color: ORANGE });
    addText(slide, "ai-body", "OpenAI Codex assisted with repository scaffolding, portions of code and prose, APA formatting, and slide structure. The analysis was rerun against the official archive, outputs were checked, and responsibility for understanding and presenting the work remains with me.", { left: 700, top: 232, width: 470, height: 258 }, { fontSize: 24 });
    addText(slide, "contrib", "Individual project: Tim Hays", { left: 700, top: 526, width: 470, height: 42 }, { fontSize: 23, bold: true });
    addText(slide, "repo-url", REPO_URL, { left: 72, top: 620, width: 1080, height: 30 }, { fontSize: 18, color: BLUE, alignment: "center" });
    const script = "Reproducibility and academic integrity are part of the deliverable, not afterthoughts. The analysis can be rerun from the project root with one command. The loader downloads and caches the official UCI archive if it is missing. The large raw archive stays out of normal Git history, while a 60-row sample with all feature columns is tracked for inspection. The workflow saves CSV and JSON metrics, figures, a clean executed notebook, and a written summary. The repository also includes builder scripts for the paper and presentation. This is an individual project, and my contribution includes selecting the topic and dataset, defining the experiment, directing the repository and submission requirements, reviewing outputs, and presenting the final work. I also disclose the AI assistance explicitly. OpenAI Codex helped scaffold the repository, draft portions of code and prose, format the APA paper, and structure the presentation. The code was rerun against the official data and the metrics were checked. AI was not used to fabricate data, labels, citations, or results.";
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
    addText(slide, "close-metrics", "0.9626 macro F1  |  0.4192 clustering ARI  |  sitting vs. standing is the next problem", { left: 50, top: 522, width: 1130, height: 60 }, { fontSize: 24, color: MUTED });
    addText(slide, "close-next", "Next: grouped tuning, feature reduction, calibration, and free-living validation", { left: 50, top: 610, width: 1040, height: 42 }, { fontSize: 23, bold: true, color: BLUE });
    addText(slide, "close-number", "16", { left: 1190, top: 674, width: 48, height: 20 }, { fontSize: 14, color: MUTED, alignment: "right" });
    const script = "The final takeaway is that the engineered smartphone feature space is highly informative, but labels are doing essential work. Linear SVM reaches 0.9626 macro F1 on unseen participants, while k-means reaches a moderate 0.4192 adjusted Rand index. That gap explains why supervised learning succeeds even though the natural geometry is not six clean clusters. The remaining supervised weakness is sitting versus standing, and the most prominent random forest features involve gravity and orientation. The project therefore supports smartphone activity recognition as a promising technical foundation for wellness and rehabilitation analytics, not as a finished clinical product. The most valuable next steps are subject-grouped tuning, reduced feature experiments, probability calibration, and external free-living validation. The complete repository and paper document the workflow, limitations, references, contributions, and AI assistance. After I record this presentation, I will place the final YouTube or Vimeo link on the title slide before submission.";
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
    "Replace the recording-link note on slide 1 after uploading the final recording.",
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
