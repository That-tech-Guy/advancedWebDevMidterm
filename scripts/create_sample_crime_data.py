#get libraries
from pathlib import Path
import pandas as pd


# ensures script runs from the project root folder, not the scripts folder
BASE_DIR = Path(__file__).resolve().parent.parent

# data/raw and data/processed are subfolders of the project root folder
RAW_DATA_DIR =BASE_DIR / "data"/"raw"
PROCESSED_DATA_DIR =BASE_DIR / "data"/"processed"

# original police.uk street crime CSV files downloaded from the police.uk website
KENT_RAW_FILE=RAW_DATA_DIR /"2026-01-kent-street.csv"
ESSEX_RAW_FILE=RAW_DATA_DIR /"2026-01-essex-street.csv"

# smaller CSV files created by this script and used 
KENT_OUTPUT_FILE = PROCESSED_DATA_DIR / "kent_jan_2026_street_sampled.csv"
ESSEX_OUTPUT_FILE = PROCESSED_DATA_DIR / "essex_jan_2026_street_sampled.csv"

# entry limit
SAMPLE_SIZE = 4000

# random seed for reproducibility
RANDOM_SEED = 42


def create_stratified_sample(input_file, output_file, sample_size):
    """
    Create a representative sample from a police.uk street crime CSV

    This function samples records based on the 'Crime type' column. 
    Stratified sampling here will keep the crime-type mix closer to the original file
    """

    # load the original CSV file into a pandas DataFrame
    df = pd.read_csv(input_file)

    # IF the input file does not contain a 'Crime type' column, raise an error
    if "Crime type" not in df.columns:
        raise ValueError(
            f"{input_file.name} does not contain a 'Crime type' column."
        )

    # stop accepting requests for a sample larger than the original dataset
    if len(df) < sample_size:
        raise ValueError(
            f"{input_file.name} only contains {len(df)} records, "
            f"which is less than the requested sample size of {sample_size}, fix the input file or reduce the sample size"
        )

    # This calculates what proportion of the original 
    crime_type_proportions = df["Crime type"].value_counts(normalize = True)



    sampled_groups =[]

    # here we loop through each crime type and sample a number of rows based on its proportion in the original dataset
    for crime_type, proportion in crime_type_proportions.items():
        crime_type_rows = df[df["Crime type"] == crime_type]

        # number of rows to sample for this crime type, rounded to the nearest whole number
        category_sample_size = round(proportion*sample_size)

        # ensure that at least one row is sampled for each crime type, even if its proportion is very small
        category_sample_size = max(1, category_sample_size)

        # stops errors if the calculated sample size for a category is larger than the number of available rows for that category
        category_sample_size = min(category_sample_size, len(crime_type_rows))

        sampled_category = crime_type_rows.sample(
            n=category_sample_size,
            random_state=RANDOM_SEED
        )

        sampled_groups.append(sampled_category)

    # Combine all the sampled crime-type groups into a dataframe
    sampled_df = pd.concat(sampled_groups, ignore_index=True)

    # here a check if the sampled dataset is larger or smaller than the requested sample size
    if len(sampled_df) > sample_size:
        #  reduce the sample back to 4,000 if over
        sampled_df = sampled_df.sample(
            n=sample_size,
            random_state=RANDOM_SEED
        )




    elif len(sampled_df) < sample_size:
        # select additional rows from the original dataset to reach the requested sample size
        needed_rows = sample_size - len(sampled_df)

        # index of the rows already sampled, so we don't sample them again
        remaining_df = df.drop(index=sampled_df.index, errors="ignore")
        extra_rows = remaining_df.sample(
            n=needed_rows,
            random_state=RANDOM_SEED
        )
        sampled_df = pd.concat([sampled_df, extra_rows], ignore_index=True)

    # shuffle the final sampled dataset to mix up the crime types, and reset the index
    sampled_df = sampled_df.sample(
        frac = 1,
        random_state = RANDOM_SEED
    ).reset_index(drop= True)

    # processed data folder may not exist yet, so create it if necessary
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # save the sampled dataset to a new CSV file in the processed data folder
    sampled_df.to_csv(output_file, index=False)

    # Prove that the sampling worked by printing out the number of records in the original and sampled datasets, and a breakdown of the crime types in the sampled dataset
    print(f"\nCreated file: {output_file.name}")
    print(f"Original record count: {len(df)}")
    print(f"Sampled record count: {len(sampled_df)}")
    print("\nSampled crime type breakdown:")
    print(sampled_df["Crime type"].value_counts())




def main():


    create_stratified_sample(
        input_file=KENT_RAW_FILE,
        output_file =KENT_OUTPUT_FILE,
        sample_size= SAMPLE_SIZE
    )

    create_stratified_sample(
        input_file=ESSEX_RAW_FILE,
        output_file= ESSEX_OUTPUT_FILE,
        sample_size=SAMPLE_SIZE
    )

    print("\nFinished creating processed datasets.")
    print("Final total records: 8000")


if __name__ == "__main__":
    main()