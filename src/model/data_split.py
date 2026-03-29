from sklearn.model_selection import train_test_split
import pandas as pd


def split_data(df, dev_size=0.1, test_size=0.1, random_state=42, by='season', verbose=False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split the DataFrame into train, dev, and test sets.
    
    Parameters:
    - df: The input DataFrame.
    - dev_size: Proportion of the dataset to include in the dev set. Default = 0.1
    - test_size: Proportion of the dataset to include in the test set. Default = 0.1
    - random_state: Default = 42
    - by: The column to stratify by. Default = 'season'
    - verbose: Whether to print distribution information. Default = False
    
    Returns:
    - train_df: DataFrame
    - dev_df: DataFrame
    - test_df: DataFrame
    """


    if by not in ['season', 'episode', 'speaker', 'annotation_tag']:
        raise ValueError("Invalid 'by' parameter. Must be one of 'season', 'episode', 'speaker', or 'annotation_tag'.")

    def get_strat_col(df):
        if by == "speaker":
            main = ['Rachel', 'Monica', 'Phoebe', 'Ross', 'Chandler', 'Joey']
            return df['speaker'].apply(lambda x: x if x in main else 'other')
        return df[by]


    train_df, temp_df = train_test_split(
        df, test_size=(dev_size + test_size), random_state=random_state, stratify=get_strat_col(df)
    )
    dev_df, test_df = train_test_split(
        temp_df, test_size=test_size/(dev_size + test_size),
        random_state=random_state, stratify=get_strat_col(temp_df)
    )
    print(f"Train size: {len(train_df)}, Dev size: {len(dev_df)}, Test size: {len(test_df)}")

    if verbose:
        print("#" * 50)
        print(f"Split by column: {by}")
        print(f"Distribution in Train: {(get_strat_col(train_df).value_counts(normalize=True).round(4))}")
        print(f"Distribution in Dev: {(get_strat_col(dev_df).value_counts(normalize=True).round(4))}")
        print(f"Distribution in Test: {(get_strat_col(test_df).value_counts(normalize=True).round(4))}")

    return train_df, dev_df, test_df
