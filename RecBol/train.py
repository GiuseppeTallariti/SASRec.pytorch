from recbole.quick_start import run_recbole

if __name__ == '__main__':
    # Make sure dataset name matches the folder name in Step 1
    run_recbole(model='SASRec', dataset='video_games', config_file_list=['sasrec.yaml'])