from __future__ import annotations

from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"
OUTPUT_PATH = REPORT_DIR / "har_final_project_paper.docx"
FIGURE_DIR = ROOT / "outputs" / "figures"
MODEL_RESULTS = ROOT / "outputs" / "tuned_model_comparison.csv"

FONT_NAME = "Times New Roman"
BODY_SIZE = 12
USABLE_WIDTH_DXA = 9360


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths_dxa: list[int]) -> None:
    if sum(widths_dxa) != USABLE_WIDTH_DXA:
        raise ValueError("Table column widths must sum to 9360 DXA.")

    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr

    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(USABLE_WIDTH_DXA))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "0")
    tbl_ind.set(qn("w:type"), "dxa")

    old_grid = table._tbl.tblGrid
    new_grid = OxmlElement("w:tblGrid")
    for width in widths_dxa:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        new_grid.append(grid_col)
    table._tbl.replace(old_grid, new_grid)

    for row in table.rows:
        for index, cell in enumerate(row.cells):
            cell.width = Inches(widths_dxa[index] / 1440)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(widths_dxa[index]))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)


def set_run_font(run, size=BODY_SIZE, bold=None, italic=None) -> None:
    run.font.name = FONT_NAME
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), FONT_NAME)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), FONT_NAME)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run()
    set_run_font(run)
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char_begin, instr_text, fld_char_end])


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal._element.rPr.rFonts.set(qn("w:ascii"), FONT_NAME)
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), FONT_NAME)
    normal.font.size = Pt(BODY_SIZE)
    normal.paragraph_format.line_spacing = 2
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    for style_name in ("Heading 1", "Heading 2", "Heading 3"):
        style = doc.styles[style_name]
        style.font.name = FONT_NAME
        style._element.rPr.rFonts.set(qn("w:ascii"), FONT_NAME)
        style._element.rPr.rFonts.set(qn("w:hAnsi"), FONT_NAME)
        style.font.size = Pt(BODY_SIZE)
        style.font.bold = True
        style.font.color.rgb = None
        style.paragraph_format.line_spacing = 2
        style.paragraph_format.space_before = Pt(0)
        style.paragraph_format.space_after = Pt(0)
        style.paragraph_format.keep_with_next = True

    doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.styles["Heading 2"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.styles["Heading 3"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.styles["Heading 3"].font.italic = True

    if "APA Reference" not in doc.styles:
        reference_style = doc.styles.add_style("APA Reference", WD_STYLE_TYPE.PARAGRAPH)
        reference_style.base_style = normal
        reference_style.font.name = FONT_NAME
        reference_style.font.size = Pt(BODY_SIZE)
        reference_style.paragraph_format.left_indent = Inches(0.5)
        reference_style.paragraph_format.first_line_indent = Inches(-0.5)
        reference_style.paragraph_format.line_spacing = 2

    add_page_number(section.header.paragraphs[0])


def add_body_paragraph(doc: Document, text: str, indent=True) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = 2
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    if indent:
        paragraph.paragraph_format.first_line_indent = Inches(0.5)
    paragraph.paragraph_format.widow_control = True
    run = paragraph.add_run(text)
    set_run_font(run)


def add_title_page(doc: Document) -> None:
    for _ in range(3):
        doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.line_spacing = 2
    title.paragraph_format.space_after = Pt(0)
    set_run_font(
        title.add_run("Human Activity Recognition From Smartphone Sensor Data"),
        bold=True,
    )

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.line_spacing = 2
    set_run_font(subtitle.add_run("Classification, Clustering, and Model Interpretation"))

    for text in (
        "Tim Hays",
        "University of San Diego",
        "AAI 501: Introduction to Artificial Intelligence",
        "August 3, 2026",
    ):
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.line_spacing = 2
        set_run_font(paragraph.add_run(text))

    doc.add_paragraph()
    repo = doc.add_paragraph()
    repo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(repo.add_run("Code repository: https://github.com/tim17hays/ML_AAI_501_Project"))
    repo.runs[0].font.size = Pt(10)
    doc.add_page_break()


def add_abstract(doc: Document) -> None:
    heading = doc.add_paragraph()
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(heading.add_run("Abstract"), bold=True)
    heading.paragraph_format.line_spacing = 2

    add_body_paragraph(
        doc,
        "This project evaluates whether engineered accelerometer and gyroscope features from a smartphone can distinguish six activities of daily living. The UCI Human Activity Recognition Using Smartphones dataset contains 10,299 observation windows from 30 volunteers and 561 time- and frequency-domain features. Logistic regression, a linear support vector machine (SVM), and random forest were compared on the official subject-separated test set, while k-means clustering and principal component analysis examined unsupervised structure. A modest five-fold GroupKFold search tuned the regularization parameter for logistic regression and LinearSVC without exposing the nine test participants during selection. Both searches selected C = 0.1, and tuned LinearSVC achieved the strongest supervised result, with 96.20% accuracy and a macro F1 score of 0.9629. Most remaining errors involved sitting and standing, which produced similar gravity and posture signatures. K-means showed moderate agreement with the known labels (adjusted Rand index = 0.4192; normalized mutual information = 0.5592). The findings support the technical feasibility of smartphone-based activity recognition while showing that controlled data collection, fixed phone placement, limited participant diversity, and modest tuning constrain medical or operational generalization.",
        indent=False,
    )
    keywords = doc.add_paragraph()
    keywords.alignment = WD_ALIGN_PARAGRAPH.LEFT
    keywords.paragraph_format.line_spacing = 2
    set_run_font(keywords.add_run("Keywords: "), italic=True)
    set_run_font(
        keywords.add_run(
            "human activity recognition, smartphone sensors, support vector machine, grouped cross-validation, hyperparameter tuning"
        )
    )
    doc.add_page_break()


def add_heading(doc: Document, text: str, level=1) -> None:
    heading = doc.add_paragraph(style=f"Heading {level}")
    heading.paragraph_format.keep_with_next = True
    set_run_font(heading.add_run(text), bold=True, italic=level == 3)


def add_figure(
    doc: Document,
    number: int,
    title: str,
    image_name: str,
    note: str,
    width: float = 6.2,
) -> None:
    label = doc.add_paragraph()
    label.paragraph_format.keep_with_next = True
    label.paragraph_format.line_spacing = 1
    set_run_font(label.add_run(f"Figure {number}"), bold=True)

    title_p = doc.add_paragraph()
    title_p.paragraph_format.keep_with_next = True
    title_p.paragraph_format.line_spacing = 1
    set_run_font(title_p.add_run(title), italic=True)

    image_p = doc.add_paragraph()
    image_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_p.paragraph_format.keep_with_next = True
    image_p.paragraph_format.line_spacing = 1
    run = image_p.add_run()
    inline_shape = run.add_picture(str(FIGURE_DIR / image_name), width=Inches(width))
    doc_pr = inline_shape._inline.docPr
    doc_pr.set("descr", title)

    note_p = doc.add_paragraph()
    note_p.paragraph_format.line_spacing = 1
    note_p.paragraph_format.space_after = Pt(6)
    set_run_font(note_p.add_run("Note. "), italic=True)
    set_run_font(note_p.add_run(note))


def add_model_table(doc: Document) -> None:
    results = pd.read_csv(MODEL_RESULTS)

    label = doc.add_paragraph()
    label.paragraph_format.keep_with_next = True
    label.paragraph_format.line_spacing = 1
    set_run_font(label.add_run("Table 1"), bold=True)

    title = doc.add_paragraph()
    title.paragraph_format.keep_with_next = True
    title.paragraph_format.line_spacing = 1
    set_run_font(
        title.add_run("Baseline and Tuned Model Performance on the Official Test Set"),
        italic=True,
    )

    table = doc.add_table(rows=1, cols=5)
    table.style = "Table Grid"
    widths = [2800, 1640, 1640, 1640, 1640]
    set_table_geometry(table, widths)
    headers = ["Model", "Accuracy", "Macro precision", "Macro recall", "Macro F1"]
    for cell, text in zip(table.rows[0].cells, headers):
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.line_spacing = 1
        set_run_font(paragraph.add_run(text), size=10, bold=True)

    for _, row in results.iterrows():
        cells = table.add_row().cells
        values = [
            row["model"],
            f"{row['accuracy']:.4f}",
            f"{row['macro_precision']:.4f}",
            f"{row['macro_recall']:.4f}",
            f"{row['macro_f1']:.4f}",
        ]
        for index, (cell, value) in enumerate(zip(cells, values)):
            cell.paragraphs[0].alignment = (
                WD_ALIGN_PARAGRAPH.LEFT if index == 0 else WD_ALIGN_PARAGRAPH.CENTER
            )
            cell.paragraphs[0].paragraph_format.line_spacing = 1
            set_run_font(cell.paragraphs[0].add_run(str(value)), size=10)

    note = doc.add_paragraph()
    note.paragraph_format.line_spacing = 1
    note.paragraph_format.space_after = Pt(6)
    set_run_font(note.add_run("Note. "), italic=True)
    set_run_font(
        note.add_run(
            "Macro metrics average the six activity classes equally. Tuned LinearSVC was selected through participant-grouped cross-validation before final test evaluation."
        )
    )


def add_references(doc: Document) -> None:
    references = [
        [
            ("Anguita, D., Ghio, A., Oneto, L., Parra, X., & Reyes-Ortiz, J. L. (2013). A public domain dataset for human activity recognition using smartphones. ", False),
            ("Proceedings of the 21st European Symposium on Artificial Neural Networks, Computational Intelligence and Machine Learning", True),
            (", 437-442.", False),
        ],
        [
            ("Breiman, L. (2001). Random forests. ", False),
            ("Machine Learning, 45", True),
            ("(1), 5-32. https://doi.org/10.1023/A:1010933404324", False),
        ],
        [
            ("Cortes, C., & Vapnik, V. (1995). Support-vector networks. ", False),
            ("Machine Learning, 20", True),
            (", 273-297. https://doi.org/10.1007/BF00994018", False),
        ],
        [
            ("MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. In ", False),
            ("Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability", True),
            (" (Vol. 1, pp. 281-297). University of California Press.", False),
        ],
        [
            ("Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. ", False),
            ("Journal of Machine Learning Research, 12", True),
            (", 2825-2830.", False),
        ],
        [
            ("Poole, D. L., & Mackworth, A. K. (2023). ", False),
            ("Artificial intelligence: Foundations of computational agents", True),
            (" (3rd ed.). Cambridge University Press.", False),
        ],
        [
            ("Reyes-Ortiz, J., Anguita, D., Ghio, A., Oneto, L., & Parra, X. (2013). ", False),
            ("Human Activity Recognition Using Smartphones", True),
            (" [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C54S4K", False),
        ],
        [
            ("Straczkiewicz, M., James, P., & Onnela, J.-P. (2021). A systematic review of smartphone-based human activity recognition methods for health research. ", False),
            ("npj Digital Medicine, 4", True),
            (", Article 148. https://doi.org/10.1038/s41746-021-00514-4", False),
        ],
    ]
    for parts in references:
        paragraph = doc.add_paragraph(style="APA Reference")
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.space_after = Pt(4)
        for text, italic in parts:
            set_run_font(paragraph.add_run(text), italic=italic)


def build_paper() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)
    add_title_page(doc)
    add_abstract(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.keep_with_next = True
    title.paragraph_format.line_spacing = 2
    set_run_font(
        title.add_run("Human Activity Recognition From Smartphone Sensor Data"),
        bold=True,
    )

    add_heading(doc, "Purpose, Goals, and Scope")
    add_body_paragraph(
        doc,
        "Human activity recognition (HAR) translates sensor measurements into labels that describe what a person is doing. The practical question in this project is whether data produced by a consumer smartphone can distinguish walking, walking upstairs, walking downstairs, sitting, standing, and lying with enough reliability to support a lightweight activity-monitoring system. This question matters because smartphones already include accelerometers and gyroscopes and are carried by a large portion of the population. If activity can be recognized accurately from these sensors, the resulting information could support fitness feedback, rehabilitation monitoring, mobility assessment, workplace safety, and population health research without requiring specialized laboratory equipment.",
    )
    add_body_paragraph(
        doc,
        "The project has four goals. First, it compares supervised classifiers that represent different modeling assumptions: multinomial logistic regression as an interpretable linear baseline, a linear support vector machine as a maximum-margin classifier, and random forest as a nonlinear tree ensemble. Second, it conducts a modest participant-grouped hyperparameter search for the two strongest linear models. Third, it uses k-means clustering to test whether the engineered feature space has natural groupings that align with the six known activities. Fourth, it interprets errors and random forest feature importance so the analysis explains what the models learned instead of reporting accuracy alone. The scope is deliberately limited to the processed UCI HAR feature vectors and the repository's reproducible Python workflow; it does not attempt live sensor collection, a mobile application, clinical validation, or on-device deployment.",
    )
    add_body_paragraph(
        doc,
        "Smartphone HAR is relevant to health research because built-in sensors can measure movement repeatedly and at low marginal cost. A systematic review by Straczkiewicz et al. (2021) concluded that smartphones are well suited to activity recognition but also emphasized challenges involving phone placement, user diversity, data quality, and generalization to free-living settings. Those issues shape the interpretation of this project: a high score on a controlled benchmark demonstrates technical promise, but it does not by itself establish safety or effectiveness for medical decisions.",
    )

    add_heading(doc, "Algorithm Provenance and Relation to Course Topics")
    add_body_paragraph(
        doc,
        "This project adapts published algorithms; it does not devise a new learning algorithm. The linear SVM follows the maximum-margin approach introduced by Cortes and Vapnik (1995), the random forest follows Breiman's (2001) ensemble of randomized decision trees, and k-means follows the centroid-based clustering method described by MacQueen (1967). The implementations are provided by scikit-learn, a library designed to expose consistent tools for supervised and unsupervised machine learning (Pedregosa et al., 2011). The adaptation lies in constructing a consistent experiment around these methods: using the official subject-separated split, standardizing features where distance or linear coefficients matter, selecting regularization with participant-grouped validation, evaluating all classifiers with the same metrics, and adding clustering, dimensionality reduction, error analysis, and feature importance.",
    )
    add_body_paragraph(
        doc,
        "The work connects directly to AAI 501 topics in classification, tree-based learning, clustering, model evaluation, visualization, and the machine learning lifecycle. Defining the real-world question establishes the problem and its stakeholders; loading and inspecting the data addresses collection and understanding; scaling and the fixed train/test split address preparation; comparing models addresses experimentation; and confusion matrices, macro metrics, and feature importance address evaluation and communication. The comparison is also a useful test of model complexity. If a linear method matches or exceeds a nonlinear ensemble, the engineered representation may already make the classes close to linearly separable, reducing the need for a more complex model.",
    )

    add_heading(doc, "Data and Preparation")
    add_body_paragraph(
        doc,
        "The Human Activity Recognition Using Smartphones dataset was created from 30 volunteers between 19 and 48 years old who performed six activities while wearing a Samsung Galaxy S II at the waist (Anguita et al., 2013; Reyes-Ortiz et al., 2013). The phone recorded three-axis linear acceleration and angular velocity at 50 Hz. Signals were filtered and divided into 2.56-second windows with 50% overlap. For each window, the dataset creators computed 561 normalized time- and frequency-domain variables describing means, standard deviations, energy, correlations, jerk, gravity, and signal angles. The resulting data contain 10,299 labeled windows and no reported missing values.",
    )
    add_body_paragraph(
        doc,
        "The official split contains 7,352 training windows from 21 participants and 2,947 test windows from nine different participants. Preserving this split is important because random row-level splitting could place windows from the same person in both sets and inflate performance through subject-specific patterns. Class frequencies are reasonably balanced but not identical: the complete data include 1,944 lying windows, 1,906 standing, 1,777 sitting, 1,722 walking, 1,544 walking upstairs, and 1,406 walking downstairs. Because the largest class is only about 38% larger than the smallest, imbalance is modest; nevertheless, macro-averaged metrics are reported so each activity contributes equally.",
    )
    add_body_paragraph(
        doc,
        "StandardScaler was placed inside the logistic regression and linear SVM pipelines because both models are sensitive to feature scale. Random forest was trained on the original normalized features because tree splits are invariant to monotonic scaling. K-means and principal component analysis (PCA) used standardized features so Euclidean distance would not be dominated by variables with larger variance. A fixed random state of 42 supports repeatability. The full UCI archive is downloaded and cached locally, while a 60-row sample is tracked in Git for inspection; this keeps the repository lightweight without sacrificing reproducibility.",
    )

    add_heading(doc, "Methods and Experimental Design")
    add_heading(doc, "Supervised Classification", level=2)
    add_body_paragraph(
        doc,
        "Logistic regression provides a linear probabilistic baseline. The implementation uses the lbfgs solver and a maximum of 1,500 iterations. Its strengths are speed, a comparatively transparent linear decision structure, and stable multiclass behavior. Its main limitation is that a single linear boundary may underfit nonlinear relationships unless the engineered features already encode the necessary separation.",
    )
    add_body_paragraph(
        doc,
        "LinearSVC constructs maximum-margin boundaries in the standardized 561-dimensional space. Support vector methods are attractive for high-dimensional classification because the decision function focuses on observations near class boundaries (Cortes & Vapnik, 1995). The linear implementation is computationally lighter than a nonlinear kernel SVM on more than 7,000 training rows. However, its decision scores are not calibrated probabilities, and the model is less directly interpretable than logistic coefficients. The implementation sets dual to auto, allows up to 5,000 iterations, and tunes the inverse regularization parameter C.",
    )
    add_body_paragraph(
        doc,
        "Random forest uses 300 decision trees, all available processor cores, and the same random seed. Each tree learns nonlinear thresholds from a bootstrap sample and considers randomized feature subsets, which can reduce variance and capture interactions (Breiman, 2001). The model also exposes impurity-based feature importance. Its disadvantages include a larger fitted model, less transparent individual predictions, and the possibility that correlated or high-cardinality predictors distort impurity importance.",
    )
    add_heading(doc, "Unsupervised Analysis", level=2)
    add_body_paragraph(
        doc,
        "K-means was fit to the combined standardized feature matrix using six clusters, 20 initial centroid seeds, and random state 42. Six was selected to match the known number of activities, so this is a structure-discovery exercise rather than a fully label-agnostic model-selection study. Agreement with labels was measured using adjusted Rand index (ARI), normalized mutual information (NMI), homogeneity, completeness, and V-measure. PCA reduced the standardized space to two dimensions for visualization only; the classifiers and k-means model were trained on all 561 features.",
    )
    add_heading(doc, "Evaluation Strategy", level=2)
    add_body_paragraph(
        doc,
        "Accuracy reports the proportion of all correct test predictions, while macro precision, macro recall, and macro F1 average class-specific values equally. Macro F1 is the primary selection metric because it balances false positives and false negatives and prevents the most frequent classes from dominating the comparison. Baseline models use C = 1.0 for both linear methods. The tuning experiment evaluates C values of 0.001, 0.01, 0.1, and 1.0 with five-fold GroupKFold on the 21 training participants. Every window from a participant remains in one validation fold, preventing subject leakage. GridSearchCV selects the highest mean validation macro F1 and refits that configuration on all training rows. The nine official test participants are excluded from selection and used only for final evaluation.",
    )

    doc.add_page_break()
    add_heading(doc, "Results")
    add_model_table(doc)
    add_body_paragraph(
        doc,
        "The baseline LinearSVC was the strongest initial classifier, reaching 0.9620 accuracy and 0.9626 macro F1. Baseline logistic regression followed at 0.9545 accuracy and 0.9544 macro F1, while random forest reached 0.9281 accuracy and 0.9263 macro F1. The narrow difference between the two linear methods, together with both outperforming random forest, suggests that the UCI feature engineering organizes much of the decision information into a representation that linear boundaries can exploit. Greater algorithmic complexity did not improve this test set.",
    )
    add_heading(doc, "Grouped Hyperparameter Tuning", level=2)
    add_body_paragraph(
        doc,
        "For LinearSVC, mean grouped-validation macro F1 increased from 0.9271 at C = 0.001 to 0.9349 at C = 0.01 and peaked at 0.9364 at C = 0.1 before declining to 0.9299 at C = 1.0. Logistic regression followed a similar pattern: 0.9130, 0.9283, 0.9339, and 0.9331 across the four values. Both searches therefore selected C = 0.1, indicating that stronger regularization than the baseline was preferred when validation participants were fully separated. LinearSVC had the higher selected CV score and was designated the final model before official test evaluation.",
    )
    add_figure(
        doc,
        1,
        "Participant-Grouped Cross-Validation Across Regularization Values",
        "hyperparameter_tuning.png",
        "Points show mean five-fold macro F1 and error bars show one standard deviation across participant-grouped validation folds. Stars identify the selected C value for each model.",
        width=6.2,
    )
    add_body_paragraph(
        doc,
        "On the untouched test participants, tuned LinearSVC maintained accuracy at 0.9620 and increased macro F1 from 0.9626 to 0.9629. The improvement of 0.0004 is small, showing that the baseline was already near the best result available within this narrow grid. Tuned logistic regression reached 0.9498 accuracy and 0.9500 macro F1, below its C = 1.0 baseline on this specific test split even though C = 0.1 had the stronger grouped-CV estimate. This difference is not a reason to override the training-only selection with test-set feedback; instead, it demonstrates sampling variability and the fact that tuning does not guarantee a test improvement.",
    )
    add_figure(
        doc,
        2,
        "Baseline and Tuned Macro F1 on the Official Test Set",
        "tuned_model_comparison_macro_f1.png",
        "Hyperparameters were selected with grouped training-only validation. The official test set was then used once to compare the selected configurations with the original baselines.",
        width=6.2,
    )
    add_heading(doc, "Error Analysis", level=2)
    add_body_paragraph(
        doc,
        "The tuned confusion matrix reveals that most remaining error is concentrated in stationary postures. Tuned LinearSVC correctly classified 426 of 491 sitting windows, while 61 sitting windows were predicted as standing. Sitting recall was therefore 0.8676, the lowest class recall. Standing had recall of 0.9718 but precision of 0.8778 because it received many of the sitting errors. This asymmetry indicates that the classifier more often expands the standing region into sitting examples than the reverse. The result is plausible because both activities involve limited body movement and differ primarily in body orientation and gravity components.",
    )
    add_body_paragraph(
        doc,
        "Locomotion and lying were substantially easier. Walking achieved an F1 score of 0.9841, walking upstairs 0.9766, walking downstairs 0.9916, and lying 0.9897. Only seven walking-downstairs windows were misclassified, and the three locomotion classes rarely crossed into stationary postures. Tuning therefore improved several locomotion decisions while slightly shifting stationary-posture errors. These patterns are operationally important: a system that summarizes broad mobility may be more dependable than one that must distinguish fine-grained sedentary postures.",
    )
    add_figure(
        doc,
        3,
        "Tuned LinearSVC Confusion Matrix",
        "best_model_confusion_matrix.png",
        "Rows are true activity labels and columns are predicted labels. The largest off-diagonal count is 61 sitting windows classified as standing.",
        width=5.7,
    )

    add_heading(doc, "Clustering and Feature Interpretation")
    add_body_paragraph(
        doc,
        "K-means produced moderate, not strong, agreement with the activity labels: ARI was 0.4192, NMI was 0.5592, homogeneity was 0.5407, completeness was 0.5790, and V-measure was 0.5592. These values show that the engineered feature space contains real unsupervised structure but does not naturally form six compact spherical groups that correspond one-to-one with the labels. The PCA view supports that interpretation. Broad movement and posture regions are visible, while related activities overlap and stretch along continuous directions. K-means centroids divide that geometry into convenient partitions, but the partitions are not equivalent to the human-defined activity classes.",
    )
    add_figure(
        doc,
        4,
        "K-Means Clusters Projected Into Two Principal Components",
        "kmeans_pca_clusters.png",
        "Color represents cluster assignment and marker shape represents the known activity label. PCA is used only to display the 561-dimensional standardized feature space.",
        width=6.25,
    )
    add_body_paragraph(
        doc,
        "Random forest feature importance is dominated by gravity and orientation measurements. The leading feature, tGravityAcc-mean()-X, has importance 0.0346, followed by tGravityAcc-min()-X at 0.0307, angle(X,gravityMean) at 0.0294, tGravityAcc-mean()-Y at 0.0294, and tGravityAcc-energy()-X at 0.0262. This pattern is consistent with the classification task: the phone's orientation relative to gravity should separate lying, sitting, and standing, while acceleration energy and jerk distinguish movement. In a medical or rehabilitation context, this interpretation could help researchers identify compact sensor summaries, monitor posture and mobility, or design lower-cost feature sets. It should not be treated as evidence that these variables cause a health outcome.",
    )
    add_heading(doc, "Discussion and Critique")
    add_body_paragraph(
        doc,
        "The central result is that a comparatively simple linear classifier generalizes well to the nine test participants when supplied with the UCI engineered features. Tuned LinearSVC improved macro F1 by only 0.0004 over its baseline, by 0.0085 over baseline logistic regression, and by 0.0366 over random forest. The tuning gain is real within the reported test set but practically small, so model choice would also depend on probability needs, interpretability, memory, and inference constraints. Logistic regression may remain attractive when calibrated probabilities or coefficient inspection are required. LinearSVC is preferable here when predictive performance is primary and decision scores are sufficient. Random forest contributes nonlinear comparison and useful descriptive importance even though it is not the accuracy winner.",
    )
    add_body_paragraph(
        doc,
        "The supervised and unsupervised findings complement each other. Strong classification and only moderate clustering are not contradictory. Supervised models use labels to place boundaries through overlapping regions, whereas k-means knows only Euclidean distance and assumes centroid-shaped clusters. The gap between 0.9629 macro F1 and 0.4192 ARI therefore shows the value of labeled examples and the mismatch between activity categories and simple spherical geometry. It also cautions against assuming that visible separation in a two-dimensional PCA chart is a complete representation of the high-dimensional decision problem.",
    )
    add_body_paragraph(
        doc,
        "The implementation has several strengths. It preserves the official participant split, keeps participants intact during validation, places scaling inside model pipelines so it is refit within each fold, fixes random seeds, saves both tabular metrics and figures, separates loading from analysis code, caches the official archive, and includes a tracked sample for lightweight review. A grader can reproduce the workflow from the project root with one command. The repository also documents the file structure, dependencies, data storage decision, and AI assistance.",
    )
    add_body_paragraph(
        doc,
        "Important limitations remain. The 30 volunteers represent a small and relatively young sample, the activities were scripted, the phone was fixed at the waist, and the model does not encounter transitions, missing windows, arbitrary phone orientations, or daily-life sensor noise. Performance may decline for older adults, people with mobility impairments, different devices, or phones carried in a hand, pocket, or bag. The tuning search covers one parameter and four values for each of two linear models; it does not tune the random forest, use repeated grouped folds, or nest model-family selection inside an outer validation loop. LinearSVC lacks calibrated probabilities, and no latency, memory, battery, fairness, or privacy measurements were collected.",
    )
    add_body_paragraph(
        doc,
        "Interpretability also requires restraint. Random forest impurity importance can favor variables that offer many split opportunities, and the 561 engineered predictors are heavily correlated. A permutation-based analysis on held-out participants or grouped feature ablation would provide stronger evidence about which sensor families are necessary. Future work should tune random forest depth and leaf size, repeat or nest participant-grouped validation, compare reduced feature sets, calibrate the winning classifier, and evaluate external or free-living data. A clinically oriented extension would also define the consequence of each error type and involve domain experts before deployment.",
    )

    add_heading(doc, "Conclusion")
    add_body_paragraph(
        doc,
        "This project demonstrates that engineered smartphone inertial features can support accurate six-class activity recognition on unseen participants in the UCI HAR benchmark. Five-fold participant-grouped tuning selected LinearSVC with C = 0.1 as the final model. It achieved 96.20% accuracy and 0.9629 macro F1, a small improvement over the 0.9626 baseline that confirms the initial configuration was already strong. Sitting-versus-standing confusion remains the primary supervised weakness. K-means found meaningful but incomplete structure, showing that labels provide information that centroid-based clustering cannot recover on its own. Gravity and orientation features were most prominent in the random forest interpretation. Taken together, the results support smartphone HAR as a promising technical foundation for wellness and rehabilitation analytics, but broader populations, natural phone placement, external validation, calibration, and privacy analysis are required before medical or operational deployment.",
    )

    doc.add_page_break()
    add_heading(doc, "References")
    add_references(doc)

    doc.add_page_break()
    add_heading(doc, "Appendix A")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(subtitle.add_run("Participant Contributions"), bold=True)
    add_body_paragraph(
        doc,
        "Tim Hays completed this project individually. His contributions were selecting the Human Activity Recognition topic and UCI dataset; defining the research question, scope, and algorithm comparison; preparing the Module 3 proposal and Module 4 status update; directing the repository organization, dataset-storage decision, and submission requirements; reviewing the generated analysis outputs; and assuming responsibility for the final submission and oral presentation. No additional team members participated.",
        indent=False,
    )

    doc.add_page_break()
    add_heading(doc, "Appendix B")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(subtitle.add_run("AI Assistance Disclosure"), bold=True)
    add_body_paragraph(
        doc,
        "OpenAI Codex was used to assist with repository scaffolding, drafting and revising portions of the Python code, organizing the machine learning workflow, producing initial explanatory prose, formatting this APA-style paper, and generating the PowerPoint structure and speaker notes. I supplied the project topic, assignment criteria, repository destination, and decisions about data storage and final scope. The analysis was executed against the official UCI archive, and reported values were checked against the saved CSV and JSON outputs, the executed Jupyter notebook, and the rendered figures. AI was not used to fabricate observations, labels, references, or model results. AI outputs were treated as drafts and implementation support; responsibility for understanding the methods, checking the final submission, disclosing the assistance, and presenting the work in my own words remains with me.",
        indent=False,
    )

    doc.core_properties.title = "Human Activity Recognition From Smartphone Sensor Data"
    doc.core_properties.subject = "AAI 501 Final Project"
    doc.core_properties.author = "Tim Hays"
    doc.save(OUTPUT_PATH)
    print(f"Created {OUTPUT_PATH}")


if __name__ == "__main__":
    build_paper()
