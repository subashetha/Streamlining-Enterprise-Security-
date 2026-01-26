import pandas as pd
import os
import argparse
from datetime import datetime

def split_csv(input_file, output_dir, train_ratio=0.7, val_ratio=0.15):
    """Split a CSV file into train/val/test splits based on time."""
    print(f"Processing {input_file}...")
    df = pd.read_csv(input_file)
    
    # Sort by timestamp
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    
    # Calculate split indices
    n = len(df)
    train_end = int(n * train_ratio)
    val_end = int(n * (train_ratio + val_ratio))
    
    train_df = df.iloc[:train_end]
    val_df = df.iloc[train_end:val_end]
    test_df = df.iloc[val_end:]
    
    # Save splits with suffix naming
    base_filename = os.path.basename(input_file).replace('.csv', '')
    train_path = os.path.join(output_dir, f'{base_filename}_train.csv')
    val_path = os.path.join(output_dir, f'{base_filename}_val.csv')
    test_path = os.path.join(output_dir, f'{base_filename}_test.csv')
    
    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)
    test_df.to_csv(test_path, index=False)
    
    print(f"Split {base_filename}: Train={len(train_df)}, Val={len(val_df)}, Test={len(test_df)}")

def main():
    parser = argparse.ArgumentParser(description="Split datasets into temporal splits.")
    parser.add_argument("--input-dir", type=str, default="data/raw", help="Input directory containing raw CSVs")
    parser.add_argument("--output-dir", type=str, default="data/processed", help="Output directory for splits")
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
        
    # Process each CSV file in input directory
    for filename in os.listdir(args.input_dir):
        if filename.endswith(".csv"):
            split_csv(os.path.join(args.input_dir, filename), args.output_dir)

if __name__ == "__main__":
    main()
