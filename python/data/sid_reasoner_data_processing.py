import pandas as pd
import ast

# Configuration
BASE_DIR = "office"
TRAIN_CSV = f"{BASE_DIR}/train.csv"
VAL_CSV = f"{BASE_DIR}/valid.csv"
TEST_CSV = f"{BASE_DIR}/test.csv"

# Output files
TRAIN_OUTPUT = f"{BASE_DIR}/{BASE_DIR}.train.txt"
VAL_OUTPUT = f"{BASE_DIR}/{BASE_DIR}.valid.txt"
TEST_OUTPUT = f"{BASE_DIR}/{BASE_DIR}.test.txt"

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


def extract_items(user_df):
    first_history = parse_history(user_df.iloc[0][HISTORY_COL])

    targets = user_df[TARGET_COL].tolist()

    return first_history + targets


def create_sasrec_dataset():
    print("Loading CSVs...")
    try:
        df_train = pd.read_csv(TRAIN_CSV)
        df_val = pd.read_csv(VAL_CSV)
        df_test = pd.read_csv(TEST_CSV)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return

    # 1. Build the Global Mappings across ALL sets
    print("Building global ID maps...")

    # Get all unique users
    all_users = pd.concat([df_train[USER_COL], df_val[USER_COL], df_test[USER_COL]]).unique()
    user_map = {user_id: idx + 1 for idx, user_id in enumerate(all_users)}

    # Get all unique items (checking both targets and history arrays)
    all_items_set = set()
    for df in [df_train, df_val, df_test]:
        all_items_set.update(df[TARGET_COL].unique())
        for hist_str in df[HISTORY_COL]:
            all_items_set.update(parse_history(hist_str))

    item_map = {item_id: idx + 1 for idx, item_id in enumerate(sorted(list(all_items_set)))}

    # 2. Extract and write each split to its respective file
    print("Writing mapped sequences to separate txt files...")

    def write_split(df, output_path):
        with open(output_path, 'w') as f:
            for user, group in df.groupby(USER_COL, sort=False):
                u_id = user_map[user]
                seq = extract_items(group)

                for item in seq:
                    if item in item_map:
                        f.write(f"{u_id} {item_map[item]}\n")

    write_split(df_train, TRAIN_OUTPUT)
    write_split(df_val, VAL_OUTPUT)
    write_split(df_test, TEST_OUTPUT)

    print(f"\n--- SUCCESS ---")
    print(f"Generated: \n - {TRAIN_OUTPUT}\n - {VAL_OUTPUT}\n - {TEST_OUTPUT}")
    print(f"Total Unique Users: {len(user_map)} | Total Unique Items: {len(item_map)}")

    # Save mapping files for later reference
    pd.DataFrame(list(user_map.items()), columns=['Original_ID', 'Mapped_ID']).to_csv(f"{BASE_DIR}/user_mapping.csv",
                                                                                      index=False)
    pd.DataFrame(list(item_map.items()), columns=['Original_ID', 'Mapped_ID']).to_csv(f"{BASE_DIR}/item_mapping.csv",
                                                                                      index=False)


if __name__ == "__main__":
    create_sasrec_dataset()