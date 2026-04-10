"""
evaluate.py
-----------
Evaluates the trained Naive Bayes model using standard classification metrics.

Outputs:
    - Accuracy score
    - Classification report (precision, recall, F1-score)
    - Confusion matrix (visualized as a seaborn heatmap)
    - ROC curve with AUC score
"""

import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_curve,
    roc_auc_score
)


def evaluate(model, X_test, y_test):
    """
    Run full evaluation on the test set and display all metrics.

    Args:
        model: Trained MultinomialNB classifier
        X_test: Test feature matrix (already vectorized)
        y_test: True labels for the test set
    """
    # Generate predictions
    y_pred = model.predict(X_test)

    # --- Accuracy ---
    accuracy = accuracy_score(y_test, y_pred)
    print("=" * 50)
    print(f"  Accuracy: {accuracy * 100:.2f}%")
    print("=" * 50)

    # --- Classification Report ---
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Ham', 'Spam']))

    # --- Confusion Matrix ---
    plot_confusion_matrix(y_test, y_pred)

    # --- ROC Curve ---
    plot_roc_curve(model, X_test, y_test)


def plot_confusion_matrix(y_test, y_pred):
    """
    Display a seaborn heatmap of the confusion matrix.

    Args:
        y_test: True labels
        y_pred: Predicted labels
    """
    cm = confusion_matrix(y_test, y_pred)

    plt.figure(figsize=(6, 4))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        xticklabels=['Ham', 'Spam'],
        yticklabels=['Ham', 'Spam']
    )
    plt.title('Confusion Matrix')
    plt.xlabel('Predicted Label')
    plt.ylabel('True Label')
    plt.tight_layout()
    plt.show()


def plot_roc_curve(model, X_test, y_test):
    """
    Display the ROC curve and print the AUC score.

    Args:
        model: Trained classifier with predict_proba support
        X_test: Test feature matrix (already vectorized)
        y_test: True labels
    """
    # Get probability scores for the positive class (spam = 1)
    y_prob = model.predict_proba(X_test)[:, 1]

    fpr, tpr, _ = roc_curve(y_test, y_prob)
    auc_score = roc_auc_score(y_test, y_prob)

    print(f"AUC Score: {auc_score:.4f}")

    plt.figure(figsize=(6, 4))
    plt.plot(fpr, tpr, color='darkorange', lw=2,
             label=f'ROC Curve (AUC = {auc_score:.4f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=1, linestyle='--', label='Random Classifier')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curve — Naive Bayes SMS Spam Detector')
    plt.legend(loc='lower right')
    plt.tight_layout()
    plt.show()
