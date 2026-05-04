import pandas as pd
import os

dataset_name = 'video_games' # Change this to your preferred dataset name
txt_file_path = '../python/data/games/video_games.txt' # Path to your current txt file

# 1. Read the original txt file (using \s+ to handle spaces or tabs)
df = pd.read_csv(txt_file_path, sep=r'\s+', names=['user_id', 'item_id'])

# 2. Add a mock timestamp based on the row index
# Because your rows are already ordered by time, the row index acts as a perfect timestamp
df['timestamp'] = df.index

# 3. Rename columns to RecBole's required header format
df.columns = ['user_id:token', 'item_id:token', 'timestamp:float']

# 4. Create the dataset directory if it doesn't exist
os.makedirs(f'dataset/{dataset_name}', exist_ok=True)

# 5. Save as a RecBole .inter file (must be tab-separated)
output_path = f'dataset/{dataset_name}/{dataset_name}.inter'
df.to_csv(output_path, sep='\t', index=False)

print(f"Success! Data saved to {output_path}")