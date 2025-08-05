import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import json
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from utils.email_cleaner import clean_enron_email
from tqdm import tqdm

INPUT_CSV = './data/enron_emails/emails.csv'
OUTPUT_JSONL = 'data/emails_cleaned.jsonl'
ERROR_LOG = 'data/batch_process_errors.log'

CHUNK_SIZE = 1000
N_PROCESSES = 4  # Adjust based on your CPU

def process_row(args):
    idx, row = args
    try:
        cleaned = clean_enron_email(row.get('message', ''))
        cleaned['file'] = row.get('file', '')
        return idx, cleaned, None
    except Exception as e:
        return idx, None, str(e)


if __name__ == "__main__":
    print("Starting batch processing...")

    # Debug: Check if CSV exists
    print(f"Checking CSV exists at {INPUT_CSV}: {os.path.exists(INPUT_CSV)}")
    if not os.path.exists(INPUT_CSV):
        print(f"ERROR: CSV file not found at {INPUT_CSV}")
        sys.exit(1)

    total_cleaned = 0
    total_errors = 0
    with open(OUTPUT_JSONL, 'w', encoding='utf-8') as jsonlfile, open(ERROR_LOG, 'w', encoding='utf-8') as errfile:
        # Show progress on the chunking process itself
        chunks = pd.read_csv(INPUT_CSV, chunksize=CHUNK_SIZE)
        for chunk_num, chunk in enumerate(tqdm(chunks, desc="Chunks")):
            print(f"Processing chunk {chunk_num+1} (rows {chunk_num * CHUNK_SIZE + 1} to {(chunk_num + 1) * CHUNK_SIZE}) ...")
            args_iter = list(chunk.iterrows())
            with ProcessPoolExecutor(max_workers=N_PROCESSES) as executor:
                results = list(executor.map(process_row, args_iter))
            for idx, cleaned, error in results:
                if cleaned is not None:
                    jsonlfile.write(json.dumps(cleaned, ensure_ascii=False) + '\n')
                    total_cleaned += 1
                    # Print every 5000 emails
                    if total_cleaned % 5000 == 0:
                        print(f"Processed {total_cleaned} emails so far...")
                else:
                    errfile.write(f"Row {idx}: {error}\n")
                    total_errors += 1
            print(f"Chunk {chunk_num+1} done. Total cleaned so far: {total_cleaned} | Total errors: {total_errors}")

    print(f"\nTotal emails cleaned: {total_cleaned}")
    print(f"Total errors: {total_errors}")
    print(f"Errors logged to {ERROR_LOG}")
