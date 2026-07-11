# CM3035 Advanced Web Development Midterm  
## Kent and Essex Crime Data REST API

Django REST Framework web application

It was created to store and expose January 2026 street-leavl crime records for the KENT and ESSEX Police forces in the United Kingdom. The original raw CSV datafiles from the  police.uk were reduced using stratified sampling by crime type so that each police force has 4,000 records. This gives a final processed dataset of 8,000 records

## Main Features

- Django REST Framework API
- SQLite3 database
- Relational model design using police forces, crime categories, locations, and crime records
- CSV sampling script
- CSV loading script
- GET endpoints for listing, filtering, comparing, and summarising crime records
- POST endpoint for creating a new crime record
- Django admin site for viewing loaded data
- Homepage with direct endpoint links

## Development Environment
The project was developed using:
- Operating system:  Windows 11
- Python version: 3.14.4
- Django version: 6.0.7 
- Database: SQLite3

## Installation Instructions

Open a terminal in the main project folder, then create and activate a virtual environment
```powershell
python -m venv venv
venv\Scripts\activate
```

Install the required packages:

```powershell
pip install -r requirements.txt
```


## Database Setup

Run the Django migrations:

```powershell
python manage.py makemigrations
python manage.py migrate
```
The project uses the default SQLite3 database


## Data Files

The processed CSV files are in:

```text
data/processed/
```

Expected processed files:
```text
data/processed/kent_jan_2026_street_sampled.csv
data/processed/essex_jan_2026_street_sampled.csv
```

These are the files used by the application.
Each file contains 4,000 records, final dataset of 8,000 records

The original raw police.uk files were used to create the processed samples, but the application loads data from the processed files


## Data Sampling Script

The sampling script is located at:

```text
scripts/sample_crime_data.py
```

Run it with:

```powershell
python scripts\sample_crime_data.py
```
This creates two processed CSV files with 4,000 records each



## Data Loading Script

The database loading script is located at:

```text
scripts/load_crime_data.py
```

Run it with:

```powershell
python scripts\load_crime_data.py
```

This clears any existing imported data and loads the processed Kent and Essex CSV files into the SQLite database

Expected final database counts:

```text
Police forces: 2
Crime categories:  14
Crime records: 8000
```


## Running the Application

Start the Django development server:

```powershell
python manage.py runserver
```

Then open the homepage:

```text
http://127.0.0.1:8000/
```
Open the admin site:
```text
http://127.0.0.1:8000/admin/
```


## Admin Login

Use the Django superuser account 

```text
Username: admin
Password: adminuser123
```


## REST API Endpoints

Main homepage:
```text
GET /
```

List crime records:
```text
GET /api/crimes/
```
View one crime record:
```text
GET /api/crimes/<id>/
```

Create a new crime record:
```text
POST /api/crimes/create/
```

Compare Kent and Essex:
```text
GET /api/forces/compare/
```

Crime category breakdown:
```text
GET /api/crimes/category-breakdown/
```

Outcome summary:
```text
GET /api/crimes/outcome-summary/
```

Top locations:
```text
GET /api/crimes/top-locations/
```


## Example GET Requests

Filter by Kent Police:
```text
http://127.0.0.1:8000/api/crimes/?force=kent
```

Filter by Essex Police:
```text
http://127.0.0.1:8000/api/crimes/?force=essex
```

Filter by crime category:
```text
http://127.0.0.1:8000/api/crimes/?category=Shoplifting
```

Filter by outcome:
```text
http://127.0.0.1:8000/api/crimes/?outcome=investigation
```

Show top 20 locations:
```text
http://127.0.0.1:8000/api/crimes/top-locations/?limit=20
```

Compare police forces:
```text
http://127.0.0.1:8000/api/forces/compare/?force1=kent&force2=essex
```



## Example POST Request

Endpoint:
```text
http://127.0.0.1:8000/api/crimes/create/
```

Method:
```text
POST
```

Example JSON body:
```json
{
    "crime_id": "TEST-POST-001",
    "month": "2026-01",
    "police_force_code": "kent",
    "crime_type": "Shoplifting",
    "location_description": "Test location created through API",
    "longitude": "0.500000",
    "latitude": "51.250000",
    "lsoa_code": "we2d",
    "lsoa_name": "fuller ",
    "last_outcome_category": "Under investigation",
    "context": "Created to test the POST endpoint"
}
```

A successful request should return:

```text
HTTP 201 Created
```


## Running Unit Tests

Run the test suite with:
```powershell
python manage.py test