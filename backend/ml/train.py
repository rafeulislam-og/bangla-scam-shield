"""
Model training, validation-based selection, probability calibration,
and held-out test set evaluation for Bangla Scam Shield.

Candidate models:
1. Baseline: Word TF-IDF (1,2) + Multinomial Naive Bayes (calibrated)
2. Primary Candidate: Word TF-IDF (1,2) + Char TF-IDF (2,5) + Class-weighted Logistic Regression (calibrated)
3. Comparison Model: Word TF-IDF (1,2) + Char TF-IDF (2,5) + Class-weighted Linear SVM (CalibratedClassifierCV)

All model selection happens strictly on the validation split.
The held-out test split is evaluated only once after final model selection.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
)
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

from backend.ml.text_processing import BENGALI_SAFE_TOKEN_PATTERN, preprocess_for_ml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"

CLASSES = ["SAFE", "PROMOTIONAL", "SUSPICIOUS"]
MODEL_VERSION = "1.0.0"
RANDOM_SEED = 42


def build_word_vectorizer() -> TfidfVectorizer:
    """Word-level TF-IDF preserving Bengali script words and Banglish/English tokens."""
    return TfidfVectorizer(
        preprocessor=preprocess_for_ml,
        token_pattern=BENGALI_SAFE_TOKEN_PATTERN,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.98,
        max_features=45000,
        sublinear_tf=True,
    )


def build_combined_features() -> FeatureUnion:
    """Word (1,2) + Character (2,5) TF-IDF for Bangla, Banglish, and mixed-language text."""
    return FeatureUnion(
        transformer_list=[
            ("word_tfidf", build_word_vectorizer()),
            (
                "char_tfidf",
                TfidfVectorizer(
                    preprocessor=preprocess_for_ml,
                    analyzer="char_wb",
                    ngram_range=(2, 5),
                    min_df=3,
                    max_df=0.98,
                    max_features=65000,
                    sublinear_tf=True,
                ),
            ),
        ],
        transformer_weights={"word_tfidf": 1.0, "char_tfidf": 0.85},
    )


def build_candidate_pipelines() -> Dict[str, Dict[str, Any]]:
    """Construct the three candidate ML pipelines with probability calibration."""
    return {
        "multinomial_nb_baseline": {
            "display_name": "Multinomial Naive Bayes (Baseline)",
            "architecture": "Word TF-IDF (1,2) + Calibrated Multinomial Naive Bayes",
            "features": "Word n-grams (1,2), Bengali-aware tokenization",
            "pipeline": Pipeline(
                steps=[
                    ("features", build_word_vectorizer()),
                    (
                        "classifier",
                        CalibratedClassifierCV(
                            estimator=MultinomialNB(alpha=0.5),
                            method="sigmoid",
                            cv=5,
                        ),
                    ),
                ]
            ),
        },
        "logreg_word_char_tfidf": {
            "display_name": "Word + Char TF-IDF Logistic Regression",
            "architecture": (
                "Word TF-IDF (1,2) + Char_wb TF-IDF (2,5) + "
                "Class-Weighted Logistic Regression (Sigmoid Calibrated)"
            ),
            "features": "Word n-grams (1,2) + Character n-grams (2,5), Bengali-aware tokenization",
            "pipeline": Pipeline(
                steps=[
                    ("features", build_combined_features()),
                    (
                        "classifier",
                        CalibratedClassifierCV(
                            estimator=LogisticRegression(
                                C=2.5,
                                class_weight="balanced",
                                max_iter=1500,
                                solver="lbfgs",
                                random_state=RANDOM_SEED,
                            ),
                            method="sigmoid",
                            cv=5,
                        ),
                    ),
                ]
            ),
        },
        "linear_svm_calibrated": {
            "display_name": "Word + Char TF-IDF Calibrated Linear SVM",
            "architecture": (
                "Word TF-IDF (1,2) + Char_wb TF-IDF (2,5) + "
                "Class-Weighted LinearSVC (CalibratedClassifierCV Sigmoid)"
            ),
            "features": "Word n-grams (1,2) + Character n-grams (2,5), Bengali-aware tokenization",
            "pipeline": Pipeline(
                steps=[
                    ("features", build_combined_features()),
                    (
                        "classifier",
                        CalibratedClassifierCV(
                            estimator=LinearSVC(
                                C=0.8,
                                class_weight="balanced",
                                random_state=RANDOM_SEED,
                                max_iter=3000,
                            ),
                            method="sigmoid",
                            cv=5,
                        ),
                    ),
                ]
            ),
        },
    }


def compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: np.ndarray,
    class_order: List[str],
) -> Dict[str, Any]:
    """Compute honest multi-class metrics, confusion matrix, FPR, FNR, and calibration metrics."""
    # Reorder probabilities to match canonical CLASSES order
    col_indices = [class_order.index(c) for c in CLASSES]
    proba_ordered = y_proba[:, col_indices]

    acc = float(accuracy_score(y_true, y_pred))
    macro_f1 = float(f1_score(y_true, y_pred, labels=CLASSES, average="macro", zero_division=0))
    weighted_f1 = float(f1_score(y_true, y_pred, labels=CLASSES, average="weighted", zero_division=0))
    macro_precision = float(precision_score(y_true, y_pred, labels=CLASSES, average="macro", zero_division=0))
    macro_recall = float(recall_score(y_true, y_pred, labels=CLASSES, average="macro", zero_division=0))

    report = classification_report(
        y_true,
        y_pred,
        labels=CLASSES,
        output_dict=True,
        zero_division=0,
    )
    per_class = {
        cls: {
            "precision": round(float(report[cls]["precision"]), 4),
            "recall": round(float(report[cls]["recall"]), 4),
            "f1": round(float(report[cls]["f1-score"]), 4),
            "support": int(report[cls]["support"]),
        }
        for cls in CLASSES
    }

    cm = confusion_matrix(y_true, y_pred, labels=CLASSES)
    cm_list = cm.tolist()

    # Suspicious-class binary error rates (one-vs-rest)
    susp_idx = CLASSES.index("SUSPICIOUS")
    tp_susp = int(cm[susp_idx, susp_idx])
    fn_susp = int(cm[susp_idx, :].sum() - tp_susp)
    fp_susp = int(cm[:, susp_idx].sum() - tp_susp)
    tn_susp = int(cm.sum() - tp_susp - fn_susp - fp_susp)

    susp_fpr = fp_susp / (fp_susp + tn_susp) if (fp_susp + tn_susp) > 0 else 0.0
    susp_fnr = fn_susp / (fn_susp + tp_susp) if (fn_susp + tp_susp) > 0 else 0.0

    # Multi-class log loss & multi-class Brier score for calibration honesty
    y_true_idx = np.array([CLASSES.index(lbl) for lbl in y_true])
    y_onehot = np.eye(len(CLASSES))[y_true_idx]
    brier_multiclass = float(np.mean(np.sum((proba_ordered - y_onehot) ** 2, axis=1)))
    m_log_loss = float(log_loss(y_true_idx, np.clip(proba_ordered, 1e-6, 1.0 - 1e-6), labels=[0, 1, 2]))

    return {
        "accuracy": round(acc, 4),
        "macro_precision": round(macro_precision, 4),
        "macro_recall": round(macro_recall, 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "per_class": per_class,
        "suspicious_precision": per_class["SUSPICIOUS"]["precision"],
        "suspicious_recall": per_class["SUSPICIOUS"]["recall"],
        "suspicious_f1": per_class["SUSPICIOUS"]["f1"],
        "suspicious_false_positive_rate": round(float(susp_fpr), 4),
        "suspicious_false_negative_rate": round(float(susp_fnr), 4),
        "suspicious_counts": {
            "true_positives": tp_susp,
            "false_positives": fp_susp,
            "false_negatives": fn_susp,
            "true_negatives": tn_susp,
        },
        "multiclass_brier_score": round(brier_multiclass, 4),
        "log_loss": round(m_log_loss, 4),
        "confusion_matrix": {
            "labels": CLASSES,
            "matrix": cm_list,
        },
    }


def selection_score(metrics: Dict[str, Any]) -> float:
    """
    Transparent multi-criteria selection score evaluated strictly on validation data:
    - 45% Macro F1 (balanced performance across SAFE, PROMOTIONAL, SUSPICIOUS)
    - 30% SUSPICIOUS-class Recall (catching scam/phishing messages)
    - 20% SUSPICIOUS-class Precision (limiting false alarms)
    - -5% penalty on SUSPICIOUS False Positive Rate
    """
    return round(
        0.45 * metrics["macro_f1"]
        + 0.30 * metrics["suspicious_recall"]
        + 0.20 * metrics["suspicious_precision"]
        - 0.05 * metrics["suspicious_false_positive_rate"],
        6,
    )


def train_and_evaluate(
    processed_dir: Path = PROCESSED_DATA_DIR,
    models_dir: Path = MODELS_DIR,
) -> Dict[str, Any]:
    """Train all 3 candidates, compare on validation set, select best, evaluate on held-out test."""
    models_dir.mkdir(parents=True, exist_ok=True)

    train_df = pd.read_parquet(processed_dir / "train.parquet")
    val_df = pd.read_parquet(processed_dir / "validation.parquet")
    test_df = pd.read_parquet(processed_dir / "test.parquet")

    with open(processed_dir / "dataset_summary.json", "r", encoding="utf-8") as f:
        dataset_summary = json.load(f)

    X_train = train_df["text"].astype(str).to_numpy(dtype=object)
    y_train = train_df["label"].astype(str).to_numpy(dtype=object)
    X_val = val_df["text"].astype(str).to_numpy(dtype=object)
    y_val = val_df["label"].astype(str).to_numpy(dtype=object)
    X_test = test_df["text"].astype(str).to_numpy(dtype=object)
    y_test = test_df["label"].astype(str).to_numpy(dtype=object)

    candidates = build_candidate_pipelines()
    validation_comparisons: Dict[str, Any] = {}
    trained_pipelines: Dict[str, Pipeline] = {}

    for key, spec in candidates.items():
        print(f"\n[Training] {spec['display_name']}...")
        t0 = time.perf_counter()
        pipe: Pipeline = spec["pipeline"]
        pipe.fit(X_train, y_train)
        train_seconds = round(time.perf_counter() - t0, 2)

        y_val_pred = pipe.predict(X_val)
        y_val_proba = pipe.predict_proba(X_val)
        class_order = list(pipe.classes_)

        val_metrics = compute_metrics(y_val, y_val_pred, y_val_proba, class_order)
        score = selection_score(val_metrics)

        print(
            f"  -> Val Macro F1: {val_metrics['macro_f1']:.4f} | "
            f"Suspicious Recall: {val_metrics['suspicious_recall']:.4f} | "
            f"Suspicious Precision: {val_metrics['suspicious_precision']:.4f} | "
            f"FPR: {val_metrics['suspicious_false_positive_rate']:.4f} | "
            f"Score: {score:.4f} ({train_seconds}s)"
        )

        validation_comparisons[key] = {
            "model_key": key,
            "display_name": spec["display_name"],
            "architecture": spec["architecture"],
            "features": spec["features"],
            "train_seconds": train_seconds,
            "selection_score": score,
            "validation_metrics": val_metrics,
        }
        trained_pipelines[key] = pipe

    # Select winning model strictly from validation performance
    best_key = max(
        validation_comparisons.keys(),
        key=lambda k: validation_comparisons[k]["selection_score"],
    )
    best_spec = candidates[best_key]
    best_pipeline = trained_pipelines[best_key]
    print(f"\n[Selected Model] {best_spec['display_name']} (key={best_key})")

    # Evaluate selected model ONCE on held-out test set
    t_inf0 = time.perf_counter()
    y_test_pred = best_pipeline.predict(X_test)
    y_test_proba = best_pipeline.predict_proba(X_test)
    inf_total_ms = (time.perf_counter() - t_inf0) * 1000.0
    avg_inference_ms = round(inf_total_ms / max(len(X_test), 1), 3)
    class_order = list(best_pipeline.classes_)

    test_metrics = compute_metrics(y_test, y_test_pred, y_test_proba, class_order)
    print(
        f"[Held-Out Test] Accuracy: {test_metrics['accuracy']:.4f} | "
        f"Macro F1: {test_metrics['macro_f1']:.4f} | "
        f"Suspicious Recall: {test_metrics['suspicious_recall']:.4f} | "
        f"Suspicious Precision: {test_metrics['suspicious_precision']:.4f} | "
        f"Suspicious FPR: {test_metrics['suspicious_false_positive_rate']:.4f}"
    )

    # Per-source breakdown on held-out test set for transparency
    per_source_test: Dict[str, Any] = {}
    for src in sorted(test_df["source_dataset"].unique()):
        mask = (test_df["source_dataset"] == src).values
        if mask.sum() == 0:
            continue
        src_y_true = y_test[mask]
        src_y_pred = y_test_pred[mask]
        present_labels = sorted(set(src_y_true.tolist()), key=lambda x: CLASSES.index(x))
        per_source_test[src] = {
            "samples": int(mask.sum()),
            "accuracy": round(float(accuracy_score(src_y_true, src_y_pred)), 4),
            "macro_f1": round(
                float(f1_score(src_y_true, src_y_pred, labels=present_labels, average="macro", zero_division=0)),
                4,
            ),
            "suspicious_recall": round(
                float(recall_score(src_y_true == "SUSPICIOUS", src_y_pred == "SUSPICIOUS", zero_division=0)),
                4,
            ),
            "suspicious_precision": round(
                float(precision_score(src_y_true == "SUSPICIOUS", src_y_pred == "SUSPICIOUS", zero_division=0)),
                4,
            ),
        }

    # Per-estimated-language breakdown on held-out test set
    per_language_test: Dict[str, Any] = {}
    for lang in sorted(test_df["estimated_language"].unique()):
        mask = (test_df["estimated_language"] == lang).values
        if mask.sum() < 5:
            continue
        lang_y_true = y_test[mask]
        lang_y_pred = y_test_pred[mask]
        present_labels = sorted(set(lang_y_true.tolist()), key=lambda x: CLASSES.index(x))
        per_language_test[lang] = {
            "samples": int(mask.sum()),
            "accuracy": round(float(accuracy_score(lang_y_true, lang_y_pred)), 4),
            "macro_f1": round(
                float(f1_score(lang_y_true, lang_y_pred, labels=present_labels, average="macro", zero_division=0)),
                4,
            ),
        }

    # Save trained pipeline artifact locally
    model_artifact_path = models_dir / "scam_shield_model.joblib"
    joblib.dump(
        {
            "pipeline": best_pipeline,
            "classes": class_order,
            "canonical_classes": CLASSES,
            "model_key": best_key,
            "model_name": best_spec["display_name"],
            "model_version": MODEL_VERSION,
        },
        model_artifact_path,
        compress=3,
    )

    metadata: Dict[str, Any] = {
        "model_key": best_key,
        "model_name": best_spec["display_name"],
        "model_version": MODEL_VERSION,
        "architecture": best_spec["architecture"],
        "feature_engineering": best_spec["features"],
        "calibration_method": "Platt Scaling (Sigmoid Calibration via 5-fold CV)",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "random_seed": RANDOM_SEED,
        "classes": CLASSES,
        "avg_test_inference_ms": avg_inference_ms,
        "artifact_file": model_artifact_path.name,
        "artifact_size_mb": round(model_artifact_path.stat().st_size / (1024 * 1024), 2),
        "supported_languages": ["Bangla", "Banglish", "English", "Mixed (Code-Mixed)"],
        "selection_criteria": (
            "Selected strictly on the held-out validation split using a weighted composite of "
            "Macro F1 (45%), Suspicious Recall (30%), Suspicious Precision (20%), minus a 5% "
            "Suspicious False Positive Rate penalty. Test data was never used for training or selection."
        ),
        "dataset_summary": dataset_summary,
        "validation_comparisons": validation_comparisons,
        "test_metrics": test_metrics,
        "per_source_test_metrics": per_source_test,
        "per_language_test_metrics": per_language_test,
    }

    metadata_path = models_dir / "model_metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"\nSaved model artifact -> {model_artifact_path}")
    print(f"Saved model metadata -> {metadata_path}")
    return metadata


if __name__ == "__main__":
    train_and_evaluate()
