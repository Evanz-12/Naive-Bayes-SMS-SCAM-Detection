"""
autolabel_nigeria.py
---------------------
Auto-labels exported Nigerian SMS using sender rules + keyword patterns.
Produces data/nigeria_sms_labeled.csv ready for retraining.
"""

import pandas as pd, re, os

BASE   = os.path.join(os.path.dirname(__file__), '..')
INPUT  = os.path.join(BASE, 'data', 'nigeria_sms_unlabeled.csv')
OUTPUT = os.path.join(BASE, 'data', 'nigeria_sms_labeled.csv')

# ── Definite HAM senders (Nigerian banks, telecoms, trusted fintech) ──────────
HAM_SENDERS = {
    # Banks
    'zenithbank','gtbank','guaranty','accessbank','firstbank','uba','keystone',
    'fidelity','ecobank','stanbic','polaris','sterling','heritage','jaiz',
    'providus','parallex','kuda','moniepoint','fcmb','wema','citibank',
    'coronation','globus','lotus','optimus','premiumtrust','titan','unity',
    # Telecoms
    'airtel','airtelerc','mtn','glo','9mobile','etisalat',
    'mtnngr','mtndatadeal','airtelng',
    # Fintech / Mobile money
    'opay','smartcash','palmpay','piggytech','cowrywise','flutterwave',
    'paystack','momopsb','carbon','fairmoney','renmoney','branch',
    'easemoni','creditville','page','konga','jumia',
    # Utilities / Govt
    'dstv','gotv','ikejaelectric','ekedc','phcn','lawma','nibss',
    'inec','frsc','nimc','nta',
}

# ── Definite SPAM keywords ────────────────────────────────────────────────────
SPAM_KEYWORDS = [
    r'you have won',
    r'you\'ve won',
    r'claim your prize',
    r'claim your reward',
    r'you have been selected.*reward',
    r'winner.*lottery',
    r'lottery.*winner',
    r'free gift.*click',
    r'click.*claim.*free',
    r'\bn\d{1,3},\d{3},\d{3}\b.*loan.*now',   # suspiciously huge loan offers
    r'chatroom',
    r'reply love',
    r'eazy#',
    r'dear winner',
    r'congratulations.*won',
    r'won.*million',
    r'investment.*\d+%.*return',
    r'double your money',
    r'send.*your.*account.*number.*receive',
    r'mtcn.*\d{8,}',   # western union transfer codes in unsolicited msgs
    r'verify.*account.*expire',
    r'account.*suspend.*click',
    r'blocked.*verify.*link',
]

SPAM_RE = re.compile('|'.join(SPAM_KEYWORDS), re.IGNORECASE)

# ── HAM keywords (strong positive signals) ────────────────────────────────────
HAM_KEYWORDS = [
    r'your (transaction|acct|account) (at|has|is)',
    r'otp|one.time.password|one time password',
    r'do not disclose',
    r'if you did not initiate',
    r'your data usage',
    r'your balance (is|are)',
    r'debit alert',
    r'credit alert',
    r'txn_id',
    r'bundle (amt|amount)',
    r'recharge.*successful',
    r'account (credited|debited)',
    r'airtime.*purchase',
    r'transfer.*successful',
    r'payment.*successful',
    r'dial \*\d+#',        # USSD codes = legitimate telecom
    r'\*\d{3}\*\d+#',
]

HAM_RE = re.compile('|'.join(HAM_KEYWORDS), re.IGNORECASE)


def label_message(row):
    sender  = str(row.get('sender', '')).strip().lower()
    message = str(row.get('message', '')).strip()

    # 1. Trusted sender → ham
    sender_clean = re.sub(r'[^a-z]', '', sender)
    if sender_clean:  # only match if sender has letters
        for known in HAM_SENDERS:
            if known in sender_clean or sender_clean in known:
                return 'ham'

    # 2. Personal phone number → ham (family/friend texts)
    if re.match(r'^\+?234\d{10}$|^0[789]\d{9}$', sender.strip()):
        return 'ham'

    # 3. Strong spam keywords → spam
    if SPAM_RE.search(message):
        return 'spam'

    # 4. Strong ham keywords → ham
    if HAM_RE.search(message):
        return 'ham'

    # 5. Very short messages with no context → ham (notification fragments)
    if len(message.split()) <= 4:
        return 'ham'

    # 6. Unknown sender with suspicious patterns → spam
    if re.search(r'^\d{4,6}$', sender.strip()):
        # Short numeric sender — could be spam aggregator
        if re.search(r'(click|visit|http|bit\.ly|prize|win|free|reward)', message, re.I):
            return 'spam'

    # 7. Default → ham (better to have false negatives than destroy legit msgs)
    return 'ham'


def main():
    df = pd.read_csv(INPUT)
    print(f"Loaded {len(df)} messages from {INPUT}")

    df['label'] = df.apply(label_message, axis=1)

    spam_count = (df['label'] == 'spam').sum()
    ham_count  = (df['label'] == 'ham').sum()
    print(f"Auto-labeled: {ham_count} ham, {spam_count} spam")

    # Save labeled
    df[['label', 'message']].to_csv(OUTPUT, index=False)
    print(f"Saved to {OUTPUT}")

    # Show spam examples for review
    print("\n-- Sample SPAM detections --------------------------")
    spams = df[df['label'] == 'spam'][['sender', 'message']].head(10)
    for _, r in spams.iterrows():
        print(f"  [{r['sender']}] {str(r['message'])[:80]}")

if __name__ == '__main__':
    main()
