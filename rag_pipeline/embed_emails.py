import os
import pickle
import json
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
import faiss

EMAILS_PATH = os.path.join('data', 'emails_cleaned.jsonl')
INDEX_PATH = os.path.join('data', 'email_index.faiss')
MAPPING_PATH = os.path.join('data', 'email_mapping.pkl')
METADATA_PATH = os.path.join('data', 'emails_embedded_metadata.json')
MODEL_NAME = 'all-MiniLM-L6-v2'

def main():
    print('Loading embedding model...')
    model = SentenceTransformer(MODEL_NAME)

    email_texts = []
    mapping = []
    all_embedded_emails = []

    print(f'Reading emails from {EMAILS_PATH}...')
    with open(EMAILS_PATH, 'r', encoding='utf-8', errors='ignore') as f:
        for i, line in enumerate(tqdm(f, desc='Reading emails')):
            try:
                email = json.loads(line)
                body = email.get('body', '').strip()
                subject = email.get('subject', '').strip()
                text = f"{subject} {body}".strip()
                if not text:
                    continue
                email_texts.append(text)
                mapping.append(email.get('message_id', f'line_{i}'))
                all_embedded_emails.append(email)
            except Exception as e:
                print(f'Error parsing line {i}: {e}')
                continue

    print(f'Embedding {len(email_texts)} emails...')
    embeddings = model.encode(email_texts, show_progress_bar=True, convert_to_numpy=True, batch_size=32)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    print(f'FAISS index built with {index.ntotal} vectors.')

    faiss.write_index(index, INDEX_PATH)
    with open(MAPPING_PATH, 'wb') as f:
        pickle.dump(mapping, f)
    with open(METADATA_PATH, 'w', encoding='utf-8') as f:
        json.dump(all_embedded_emails, f, ensure_ascii=False, indent=2)
    print(f'Index saved to {INDEX_PATH}')
    print(f'Mapping saved to {MAPPING_PATH}')
    print(f'Embedded email metadata saved to {METADATA_PATH}')

if __name__ == '__main__':
    main()
