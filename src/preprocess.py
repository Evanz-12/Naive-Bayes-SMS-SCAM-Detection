"""
preprocess.py
-------------
Handles loading and cleaning of the SMS Spam Collection dataset.

Steps:
    1. Load the CSV file
    2. Drop unnecessary columns
    3. Rename columns to 'label' and 'message'
    4. Encode labels: ham=0, spam=1
    5. Clean text: lowercase, remove punctuation, remove stopwords
"""

import re
import pandas as pd
import nltk
from nltk.corpus import stopwords

# Download NLTK stopwords if not already present
nltk.download('stopwords', quiet=True)

STOPWORDS = set(stopwords.words('english'))


def load_data(filepath):
    """
    Load the SMS Spam Collection CSV dataset.

    Args:
        filepath (str): Path to spam.csv

    Returns:
        pd.DataFrame: Cleaned dataframe with 'label', 'label_num', and 'message' columns
    """
    # The dataset has extra unnamed columns — only keep the first two
    df = pd.read_csv(filepath, encoding='latin-1', usecols=[0, 1], header=0)

    # Rename to standard column names
    df.columns = ['label', 'message']

    # Encode labels as integers: ham=0, spam=1
    df['label_num'] = df['label'].map({'ham': 0, 'spam': 1})

    return df


def clean_text(text):
    """
    Clean a single SMS message.

    Steps:
        - Convert to lowercase
        - Remove punctuation and special characters
        - Remove stopwords

    Args:
        text (str): Raw SMS message

    Returns:
        str: Cleaned message
    """
    # Lowercase
    text = text.lower()

    # Remove punctuation and non-alphabetic characters
    text = re.sub(r'[^a-z\s]', '', text)

    # Remove extra whitespace
    text = text.strip()

    # Remove stopwords
    tokens = text.split()
    tokens = [word for word in tokens if word not in STOPWORDS]

    return ' '.join(tokens)


def preprocess(filepath):
    """
    Full preprocessing pipeline: load data and clean all messages.

    Args:
        filepath (str): Path to spam.csv

    Returns:
        pd.DataFrame: DataFrame with an added 'cleaned_message' column
    """
    df = load_data(filepath)

    # Apply text cleaning to every message
    df['cleaned_message'] = df['message'].apply(clean_text)

    print(f"[INFO] Dataset loaded: {len(df)} messages")
    print(f"[INFO] Spam: {df['label_num'].sum()} | Ham: {(df['label_num'] == 0).sum()}")

    return df


# Quick test when run directly
if __name__ == '__main__':
    df = preprocess('data/spam.csv')
    print(df[['label', 'message', 'cleaned_message']].head(5))
