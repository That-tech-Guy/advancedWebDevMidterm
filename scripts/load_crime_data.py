#import libraries and modules needed for the script
import os
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
import django
import pandas as pd



# This lets the script find the Django project and the processed CSV files
BASE_DIR = Path(__file__).resolve().parent.parent
# django needs to know where the project is located so it can find the settings file and connect to the database
sys.path.append(str(BASE_DIR))

# help tell which settings file to use before  accessing the database

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "crime_project.settings")

# This starts Django so that the ORM models can be used inside this standalone script
django.setup()
# get the models from the crime_api app so that they can be used to create records in the database
from crime_api.models import CrimeCategory, CrimeLocation, CrimeRecord, PoliceForce

# The processed CSV files are stored in the data/processed folder of the projct
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

KENT_FILE = PROCESSED_DATA_DIR / "kent_jan_2026_street_sampled.csv"
ESSEX_FILE = PROCESSED_DATA_DIR / "essex_jan_2026_street_sampled.csv"

#
def clean_text(value):

    #Convert missing CSV values into empty strings
    if pd.isna(value):
        return ""
    #Remove leading and trailing whitespace from text values
    return str(value).strip()


def clean_decimal(value):
   
    #Convert long and lat values into decimal values
    if pd.isna(value) or value == "":
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def load_force_data(csv_file, force_name, force_code):

    #Load one police force CSV into the relational database

    print(f"\nLoading data for {force_name}...")

    df = pd.read_csv(csv_file)

    # Store the police force once and reuse it for all records from this file
    police_force, _ = PoliceForce.objects.get_or_create(
        name=force_name,
        defaults={"code": force_code}
    )
    # a counter to keep track of how many records are created for this police force
    records_created = 0

    for _, row in df.iterrows():
        # Clean and normalize the data from the CSV row before creating the database records
        crime_type = clean_text(row["Crime type"])

        # Store each crime category once
        crime_category, _ = CrimeCategory.objects.get_or_create(
            name  = crime_type
        )

        # separate the location data into its own table to avoid duplication and make it easier to query
        crime_location, _ = CrimeLocation.objects.get_or_create(
            location_description=clean_text(row["Location"]),
            longitude=clean_decimal(row["Longitude"]),
            latitude=clean_decimal(row["Latitude"]),
            lsoa_code=clean_text(row["LSOA code"]) or None,
            lsoa_name=clean_text(row["LSOA name"]) or None,
        )

        # creates the actual crime record 
        CrimeRecord.objects.create(
            crime_id=clean_text(row["Crime ID"]) or None,
            month=clean_text(row["Month"]),
            reported_by= clean_text(row["Reported by"]),
            falls_within=clean_text(row["Falls within"]),
            police_force=police_force,
            crime_category= crime_category,
            location = crime_location,
            last_outcome_category=clean_text(row["Last outcome category"]) or None,
            context=clean_text(row["Context"]) or None,
        )
        # increment the counter for each record created
        records_created += 1
    # print a summary of how many records were created for this police force
    print(f"Created {records_created} crime records for {force_name}.")


def clear_existing_data():
    # Remove old imported data before loading the CSV files again.
    print("Clearing existing crime data...")

    CrimeRecord.objects.all().delete()
    CrimeLocation.objects.all().delete()
    CrimeCategory.objects.all().delete()
    PoliceForce.objects.all().delete()

    print("Existing data cleared.")


def main():
    # Load both processed CSV files into SQLite.

    clear_existing_data()

    load_force_data(
        csv_file=KENT_FILE,
        force_name="Kent Police",
        force_code="kent"
    )

    load_force_data(
        csv_file=ESSEX_FILE,
        force_name="Essex Police",
        force_code="essex"
    )
    # print a summary of how many records were created for each model after loading both CSV files
    print("\nFinished loading crime data.")
    print(f"Police forces: {PoliceForce.objects.count()}")
    print(f"Crime categories: {CrimeCategory.objects.count()}")
    print(f"Crime locations: {CrimeLocation.objects.count()}")
    print(f"Crime records: {CrimeRecord.objects.count()}")


if __name__ == "__main__":
    main()