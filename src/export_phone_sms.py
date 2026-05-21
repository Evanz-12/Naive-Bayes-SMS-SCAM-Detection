"""
export_phone_sms.py
--------------------
Pulls SMS from connected Android phone via ADB and saves to
data/nigeria_sms_unlabeled.csv for manual labeling.

Run with:  python src/export_phone_sms.py
Then open the CSV, fill in the 'label' column (ham or spam), save as
data/nigeria_sms_labeled.csv  and run retrain_with_nigeria.py
"""

import subprocess
import json
import csv
import os

OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'nigeria_sms_unlabeled.csv')

def pull_sms():
    # Use ADB to dump the SMS database via content provider
    cmd = [
        'adb', 'shell', 'content', 'query',
        '--uri', 'content://sms/inbox',
        '--projection', 'address:body:date',
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    lines = result.stdout.strip().split('\n')

    messages = []
    current = {}
    for line in lines:
        line = line.strip()
        if line.startswith('Row:'):
            if current:
                messages.append(current)
            current = {}
        for field in ['address', 'body', 'date']:
            tag = f'{field}='
            if tag in line:
                # Extract value after tag
                idx = line.index(tag) + len(tag)
                # Find next comma-separated field or end
                rest = line[idx:]
                # Find next known field boundary
                for other in ['address=', 'body=', 'date=']:
                    if other != tag and other in rest:
                        rest = rest[:rest.index(other)].rstrip(', ')
                        break
                current[field] = rest.strip()
    if current:
        messages.append(current)
    return messages

def main():
    print("Pulling SMS from phone via ADB...")
    messages = pull_sms()
    print(f"Found {len(messages)} messages")

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['label', 'message', 'sender'])
        writer.writeheader()
        for msg in messages:
            writer.writerow({
                'label': '',          # ← fill this in: ham or spam
                'message': msg.get('body', '').replace('\n', ' '),
                'sender':  msg.get('address', ''),
            })

    print(f"\nSaved to: {OUTPUT}")
    print("\nNext steps:")
    print("  1. Open the CSV in Excel or Notepad")
    print("  2. Fill the 'label' column: type  ham  or  spam  for each row")
    print("  3. Save as data/nigeria_sms_labeled.csv")
    print("  4. Run:  python src/retrain_with_nigeria.py")

if __name__ == '__main__':
    main()
