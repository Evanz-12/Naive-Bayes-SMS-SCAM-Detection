"""
Appends hand-curated Nigerian telecom/bank HAM examples to nigeria_sms_labeled.csv
then retrains the model.
"""
import pandas as pd, os, subprocess, sys

BASE    = os.path.join(os.path.dirname(__file__), '..')
LABELED = os.path.join(BASE, 'data', 'nigeria_sms_labeled.csv')

EXTRA_HAM = [
    "Your Balances Are: Weekly Bundle: 14882.94MB till 31-05-2026. To rollover expired data, dial *312# and renew your bundle now. 10% CASHBACK on airtime purchase + UNLIMITED free transfer on SMARTCASH. Dial *939# or click https://bit.ly/4e4UZjX now!",
    "Dear Customer, your data usage on 7086373504 for 2026-05-19 was 2464.99 MB. To stop receiving this notification, dial *312*101# to opt out.",
    "Dear Customer, your data usage for today was 1846.11 MB. To stop receiving this notification, dial *312*101# to opt out.",
    "TXN_ID: D260517.1024.220337, Bundle Amt: N1000. Dial *323# for balance. Get back 3 mins for every 6 mins of calls you make. Dial *414*2# to join Airtel SmartLIFE.",
    "Grab 2% cashback on airtime & data! Recharge via *671*AMOUNT# or use the App.",
    "Discover better data deals. Dial *121#, tap Smart Data, pick an offer, and activate now.",
    "Your Balances Are: Voice: 0.00 mins, Data: 512MB till 30-06-2026. Dial *140# for more info.",
    "Dear Customer, you have been successfully migrated to the Airtel SmartLIFE plan. Dial *312# for your balance.",
    "MTN: Your 1GB data bundle has been activated and is valid for 30 days. Dial *131*4# to check balance.",
    "Your MTN Xtratime credit of N50 has been received. Repay within 24hrs to avoid service suspension.",
    "GLO: You have exhausted your data bundle. To subscribe, text your preferred plan to 127.",
    "Your Airtel number has been successfully linked to your NIN. Thank you for complying with NCC directives.",
    "Acct:221****936. Dr: N15,400.64. ATM/WEB. Desc: APPLE.COM/BILL. Bal: N47,382.19. ZENITH BANK",
    "Acct:221****936. Cr: N50,000.00. TRF from JOHN DOE. Bal: N97,382.19. ZENITH BANK",
    "Your Zenith Bank transaction of N5,000 ATM withdrawal was successful. Balance: N42,382.19",
    "Acct:221****936. Dr: N2,500.00. POS. Desc: SHOPRITE LAGOS. Bal: N39,882.19. ZENITH BANK",
    "DO NOT DISCLOSE. Use 837579 to log in to your OPay account. No staff of OPay will ask for this code.",
    "Your OPay account has been credited with N10,000.00. Available balance: N15,340.00",
    "SmartCash: Your account has been credited with N100.0 cashback. Earn more when you recharge!",
    "Dear Customer, your account has been credited with N100.0 cashback. Earn more cashback when you recharge or pay bills using Smartcash!",
    "Your Opay loan limit up to N3,000,000 is now activated to help ease your financial burden. Click Opay app > Loan.",
    "Hot data deal for you! Get 6GB for N1,500 valid for 30 days. Dial *131*1# to activate. MTN",
    "We have missed you. Please reactivate your account to enjoy limitless banking. Contact customercare@parallexbank.com",
    "Your FCMB account has been debited N2,000 for airtime purchase. Current balance: N8,450.00",
    "GTBank Alert: Debit of N45,000.00 from your account. Merchant: CHICKEN REPUBLIC. Balance: N120,500.00",
    "Access Bank: Your account **** 1234 has been credited with NGN 200,000.00. Balance: NGN 350,000.00",
    "UBA: Debit alert. Amt: NGN 5,000.00. Desc: Transfer. Avail Bal: NGN 95,000.00. Date: 20-May-2026",
]

def main():
    df = pd.read_csv(LABELED)
    print(f"Before: {len(df)} rows")

    extras = pd.DataFrame({'label': 'ham', 'message': EXTRA_HAM})
    df = pd.concat([df, extras], ignore_index=True)
    df.to_csv(LABELED, index=False)
    print(f"After : {len(df)} rows (+{len(EXTRA_HAM)} Nigerian ham examples)")

    print("\nRetraining model...")
    retrain = os.path.join(os.path.dirname(__file__), 'retrain_with_nigeria.py')
    subprocess.run([sys.executable, retrain], check=True)

if __name__ == '__main__':
    main()
