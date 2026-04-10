"""
main.py
-------
Entry point for the SMS Scam Detection system.

This script ties together the full pipeline:
    1. Train the Naive Bayes model on the SMS Spam Collection dataset
    2. Evaluate the model with accuracy, classification report, confusion matrix, and ROC curve
    3. Launch an interactive prompt to classify custom SMS messages

Usage:
    python main.py
"""

import sys
import os

# Allow imports from the src/ directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from train import train
from evaluate import evaluate
from predict import predict_message


DATA_PATH = 'data/spam.csv'


def main():
    print("=" * 60)
    print("   SMS Scam Detection — Naive Bayes Classifier")
    print("=" * 60)

    # ----------------------------------------------------------------
    # Step 1: Train the model
    # ----------------------------------------------------------------
    print("\n[STEP 1] Training the model...\n")
    model, vectorizer, X_test, y_test = train(DATA_PATH)

    # ----------------------------------------------------------------
    # Step 2: Evaluate the model
    # ----------------------------------------------------------------
    print("\n[STEP 2] Evaluating the model...\n")
    evaluate(model, X_test, y_test)

    # ----------------------------------------------------------------
    # Step 3: Interactive prediction
    # ----------------------------------------------------------------
    print("\n[STEP 3] Interactive SMS Classifier")
    print("-" * 60)
    print("Type any SMS message to check if it's spam or ham.")
    print("Type 'quit' to exit.\n")

    while True:
        message = input("Enter SMS: ").strip()

        if message.lower() == 'quit':
            print("\nGoodbye!")
            break

        if not message:
            print("Please enter a message.\n")
            continue

        result = predict_message(message, model, vectorizer)
        print(f"\n  Result    : {result['label']}")
        print(f"  Confidence: {result['confidence']}%\n")


if __name__ == '__main__':
    main()
