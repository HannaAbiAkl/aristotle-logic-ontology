'''
Normalize columns in train, val and test files to have the same shape as the proofwriter dataset.
'''

import pandas as pd

# Split on the last occurrence of '. ' (or '.' if there's no space)
def split_last_sentence(text):
    if not isinstance(text, str):
        return pd.Series([None, None])
    
    # Strip trailing period first so rpartition finds the period before the last sentence
    clean_text = text.rstrip('.')
    theory, sep, question = clean_text.rpartition('.')
    
    # Re-add the periods and strip extra whitespace
    return pd.Series([theory.strip() + '.', question.strip() + '.'])

def normalize_columns(input_file):
    # 1. Load your CSV file
    df = pd.read_csv(input_file)

    print(f"Loaded {input_file} with shape {df.shape}")
    
    df[['theory', 'question']] = df['question'].apply(split_last_sentence)

    # Reorder columns
    df = df[['theory', 'question', 'steps', 'answer']]
    
    # 5. (Optional) Save the updated DataFrame
    df.to_csv(f"{input_file}_updated.csv", index=False)
    print(f"Saved {input_file}_updated.csv with shape {df.shape}")

if __name__ == "__main__":
    for input_file in ["C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/prontoqa/data/prontoqa_test.csv",
                       "C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/prontoqa/data/prontoqa_val.csv",
                       "C:/Users/hanna/Desktop/aristotle-logic-ontology/experiments/prontoqa/data/prontoqa_train.csv"]:
        normalize_columns(input_file)