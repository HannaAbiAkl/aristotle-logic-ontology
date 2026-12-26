'''
Combine multiple train files into a single file for training.
'''

import pandas as pd

def combine_train_files():
    # List of train files to combine
    train_files = [
        "C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/proofwriter/data/proofwriter_train1.csv",
        "C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/proofwriter/data/proofwriter_train2.csv"   
    ]

    # Read and concatenate all train files
    combined_df = pd.concat([pd.read_csv(file) for file in train_files], ignore_index=True)

    # Save the combined DataFrame to a new CSV file
    combined_df.to_csv(r"C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/proofwriter/data/proofwriter_train.csv", index=False, encoding="utf-8")
    print(f"Combined train files saved to 'proofwriter_train.csv' with shape {combined_df.shape}")

if __name__ == "__main__":
    combine_train_files()