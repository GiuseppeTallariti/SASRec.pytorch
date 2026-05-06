import pandas as pd
import ast

BASE_DIR = "office"
NEW_CSV = f"{BASE_DIR}/new_sequence.csv"
ITEM_MAP_CSV = f"{BASE_DIR}/item_mapping.csv"
USER_MAP_CSV = f"{BASE_DIR}/user_mapping.csv"
OUTPUT_TXT = f"{BASE_DIR}/new_{BASE_DIR}.txt"


def parse_history(val):
    """Safely converts a string like "['id1', 'id2']" into a real Python list."""
    if pd.isna(val): return []
    if isinstance(val, list): return val
    try:
        return ast.literal_eval(val)
    except:
        cleaned = str(val).strip('[]').replace('"', '').replace("'", "")
        return [x.strip() for x in cleaned.split(',') if x.strip()]


def process_new_data():
    # Load existing mappings
    print("Loading existing mappings...")
    try:
        item_map_df = pd.read_csv(ITEM_MAP_CSV)
        user_map_df = pd.read_csv(USER_MAP_CSV)
    except FileNotFoundError as e:
        print(f"Error: {e}. Please ensure the mapping CSVs are in the folder.")
        return

    # Create the item dictionary. We convert Original_ID to string to prevent int/str mismatches
    item_dict = dict(zip(item_map_df['Original_ID'].astype(str), item_map_df['Mapped_ID']))

    # Find the maximum user ID from the old mapping to guarantee new, non-overlapping IDs
    max_old_user_id = user_map_df['Mapped_ID'].max()
    print(
        f"Max previous User ID was {max_old_user_id}. Assigning completely new IDs starting from {max_old_user_id + 1}...")

    # 2. Load the new CSV
    print(f"Loading {NEW_CSV}...")
    try:
        df = pd.read_csv(NEW_CSV)
    except FileNotFoundError:
        print(f"Error: Could not find '{NEW_CSV}'.")
        return

    # 3. Parse and unroll the history sequences
    print("Parsing and unrolling item sequences...")
    df['parsed_history'] = df['history_item_id'].apply(parse_history)
    df_exploded = df.explode('parsed_history').dropna(subset=['parsed_history'])

    # 4. Apply the strict Item Mapping
    df_exploded['parsed_history'] = df_exploded['parsed_history'].astype(str)
    df_exploded['mapped_item'] = df_exploded['parsed_history'].map(item_dict)

    # Check for items that weren't in the original mapping and drop them
    missing_items = df_exploded['mapped_item'].isna().sum()
    if missing_items > 0:
        print(f"Warning: Dropped {missing_items} interactions because the item was not in '{ITEM_MAP_CSV}'.")
        df_exploded = df_exploded.dropna(subset=['mapped_item'])

    df_exploded['mapped_item'] = df_exploded['mapped_item'].astype(int)

    # 5. Assign entirely NEW User IDs
    unique_new_users = df_exploded['user_id'].unique()

    # Start numbering from (max_old_user_id + 1)
    new_user_map = {
        user_id: idx + max_old_user_id + 1
        for idx, user_id in enumerate(unique_new_users)
    }

    df_exploded['mapped_user'] = df_exploded['user_id'].map(new_user_map)

    # 6. Write out the SASRec txt file
    print(f"Writing SASRec sequence file to '{OUTPUT_TXT}'...")
    lines = df_exploded['mapped_user'].astype(str) + " " + df_exploded['mapped_item'].astype(str)

    with open(OUTPUT_TXT, 'w') as f:
        f.write('\n'.join(lines) + '\n')

    print("\n--- SUCCESS ---")
    print(f"Valid interactions written: {len(df_exploded)}")
    print(f"Total New Unique Users Processed: {len(unique_new_users)}")

    # Save the new user mapping just in case you need to reference it later
    #new_user_map_df = pd.DataFrame(list(new_user_map.items()), columns=['Original_ID', 'Mapped_ID'])
    #new_user_map_df.to_csv("new_user_mapping.csv", index=False)
    #print("Saved 'new_user_mapping.csv' for your records.")


if __name__ == "__main__":
    process_new_data()