import pandas as pd
import ast

BASE_DIR = "games"
TRAIN_CSV = f"{BASE_DIR}/train.csv"
VAL_CSV = f"{BASE_DIR}/valid.csv"
TEST_CSV = f"{BASE_DIR}/test.csv"
OUTPUT_TXT = f"{BASE_DIR}/video_games.txt"

USER_COL = "user_id"
HISTORY_COL = "history_item_id"
TARGET_COL = "item_id"


def parse_history(val):
    """Safely parses string representations of lists like '[1, 2, 3]'."""
    if pd.isna(val): return []
    if isinstance(val, list): return val
    try:
        return ast.literal_eval(val)
    except:
        cleaned = str(val).strip('[]').replace('"', '').replace("'", "")
        return [int(x.strip()) for x in cleaned.split(',') if x.strip()]


def reconstruct_user_sequence(user_df):
    """
    Reconstructs the full timeline by taking the first row's history
    and appending all target items in order.
    """
    # Get the starting history from the very first interaction
    first_history = parse_history(user_df.iloc[0][HISTORY_COL])

    # Get all target predictions in chronological order
    targets = user_df[TARGET_COL].tolist()

    # Combine them to get the full timeline
    return first_history + targets


def create_sasrec_dataset():
    try:
        df_train = pd.read_csv(TRAIN_CSV)
        df_val = pd.read_csv(VAL_CSV)
        df_test = pd.read_csv(TEST_CSV)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return

    # Concatenate to ensure the chronological flow continues from Train -> Val -> Test
    df_all = pd.concat([df_train, df_val, df_test], ignore_index=True)

    # Group by user (maintaining row order) and reconstruct timelines
    user_sequences = df_all.groupby(USER_COL, sort=False).apply(reconstruct_user_sequence, include_groups=False)

    # Flatten the sequences so we can find global unique items for ID mapping
    all_items_flat = [item for seq in user_sequences for item in seq]

    unique_users = user_sequences.index.unique()
    user_map = {user_id: idx + 1 for idx, user_id in enumerate(unique_users)}

    # We use a set for unique items to speed it up, then map to 1-indexed integers
    unique_items = list(dict.fromkeys(all_items_flat))
    item_map = {item_id: idx + 1 for idx, item_id in enumerate(unique_items)}

    # Apply mappings and write to file
    with open(OUTPUT_TXT, 'w') as f:
        for original_user, sequence in user_sequences.items():
            mapped_user = user_map[original_user]

            # Map every item in the sequence
            for item in sequence:
                mapped_item = item_map[item]
                f.write(f"{mapped_user} {mapped_item}\n")

    print(f"Generated: {OUTPUT_TXT}")
    print(f"Total Unique Users: {len(unique_users)} | Unique Items: {len(unique_items)}")

    # Save mapping files
    pd.DataFrame(list(user_map.items()), columns=['Original_ID', 'Mapped_ID']).to_csv(f"{BASE_DIR}/user_mapping.csv",
                                                                                      index=False)
    pd.DataFrame(list(item_map.items()), columns=['Original_ID', 'Mapped_ID']).to_csv(f"{BASE_DIR}/item_mapping.csv",
                                                                                      index=False)

if __name__ == "__main__":
    create_sasrec_dataset()