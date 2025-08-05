import pandas as pd
import os

# Change to your actual CSV filename
# FIXED: Corrected the path to the CSV file
csv_path = "data/enron_emails/emails.csv"
df = pd.read_csv(csv_path)

# Take a sample (first 100 rows, or random sample)
sample = df.sample(n=100, random_state=42)  # or use .head(100)

# Folder to save samples
sample_dir = "data/sample_emails/"
os.makedirs(sample_dir, exist_ok=True)

# Save each as a txt file
for idx, row in sample.iterrows():
    # If your message field is named differently, change it here
    email_content = f"From: {row.get('sender', '')}\nTo: {row.get('recipient', '')}\nSubject: {row.get('subject', '')}\nDate: {row.get('date', '')}\n\n{row.get('message', row.get('body', ''))}"
    filename = os.path.join(sample_dir, f"email_{idx}.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(email_content)
