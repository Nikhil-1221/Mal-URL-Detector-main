from datasets import load_dataset
import pandas as pd
from pathlib import Path

ROOT = Path("/home/shivam-bhardwaj/Desktop/Mal-URL-Detector")
DATA_PATH = ROOT / "dataset" / "urls.csv"

def main():
    print("Loading dataset purely from HuggingFace cache...")
    try:
        ds = load_dataset("pirocheto/phishing-url", split="train")
    except Exception as e:
        print(f"Failed to fetch pirocheto/phishing-url: {e}")
        return
    
    df = ds.to_pandas()
    print("Original Columns:", df.columns)
    print("Original Shape:", df.shape)
    
    if 'status' in df.columns:
        df.rename(columns={'status': 'label'}, inplace=True)
    if 'URL' in df.columns:
        df.rename(columns={'URL': 'url'}, inplace=True)
        
    if df['label'].dtype == 'object' or df['label'].dtype.name == 'category':
        print("Converting string labels to integer...")
        df['label'] = df['label'].apply(lambda x: 1 if 'phishing' in str(x).lower() or 'malicious' in str(x).lower() else 0)
        
    if len(df) > 60000:
        print("Sampling 60,000 queries for manageable memory and fast metrics...")
        df = df.sample(n=60000, random_state=42)
        
    df = df[['url', 'label']]
    df.dropna(inplace=True)
    
    # Check balancing
    counts = df['label'].value_counts()
    print("Balanced distribution:\n", counts)

    print(f"Writing dataset to {DATA_PATH}...")
    df.to_csv(DATA_PATH, index=False)
    print("Successfully migrated the mock miniature dataset to the massive Real-World Dataset!")

if __name__ == "__main__":
    main()
