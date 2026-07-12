import sys
#import libraries for Django and REST framework
import django
from django.db.models import Count
from django.http import HttpResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

#import the models and serializers defined in the current app
from .models import CrimeRecord, PoliceForce
from .serializers import CrimeRecordCreateSerializer, CrimeRecordSerializer


def home(request):
    
    #Main  homepage

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
        <head>
            <meta charset="UTF-8">
            <title>Crime API</title>

            <style>
                /*
                 Bootstrap-inspired layout
                */

                body {{
                    margin: 0;
                    font-family: Arial, Helvetica, sans-serif;
                    background-color: #f4f6f9;
                    color: #212529;
                }}

                .navbar {{
                    background-color: #1f2937;
                    color: white;
                    padding: 18px 40px;
                }}

                .navbar h1{{
                    margin: 0;
                    font-size: 24px;
                }}

                .container{{
                    max-width: 1100px;
                    margin: 30px auto;
                    padding: 0 20px;
                }}

                .hero{{
                    background: white;
                    border-radius: 10px;
                    padding: 30px;
                    margin-bottom: 25px;
                    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
                }}

                .hero h2 {{
                    margin-top: 0;
                    font-size: 28px;
                }}

                .hero p {{
                    font-size: 16px;
                    color: #555;
                    line-height: 1.6;
                }}

                .grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
                    gap: 20px;
                }}

                .card {{
                    background: white;
                    border-radius: 10px;
                    padding: 22px;
                    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
                }}

                .card h3 {{
                    margin-top: 0;
                    border-bottom: 1px solid #e5e7eb;
                    padding-bottom: 10px;
                }}

                ul {{
                    padding-left: 20px;
                    line-height: 1.9;
                }}

                a {{
                    color: #0d6efd;
                    text-decoration: none;
                    font-weight: 500;
                }}

                a:hover {{
                    text-decoration: underline;
                }}

                code {{
                    background-color: #eef2f7;
                    padding: 3px 6px;
                    border-radius: 4px;
                    font-size: 14px;
                }}

                .badge {{
                    display: inline-block;
                    padding: 4px 8px;
                    border-radius: 999px;
                    background-color: #e7f1ff;
                    color: #084298;
                    font-size: 13px;
                    margin-right: 5px;
                }}

                .footer {{
                    text-align: center;
                    color: #666;
                    margin: 30px 0;
                    font-size: 14px;
                }}
            </style>
        </head>

        <body>
            <div class="navbar">
                <h1> Advanced Web Development - Crime API Midterm Project</h1>
            </div>

            <main class="container">
                <section class="hero">
                    <h2>Kent and Essex Crime Data REST API</h2>

                    <p>
                        My Django REST API compares January 2026 street-level crime records for Kent Police and Essex Police, both UK police forces. 
                        The dataset contains 8,000 processed records that were sampled evenly from the raw records of the two police forces
                    </p>
                    <p>key tools include:</p>
                    <span class="badge">Django</span>
                    <span class="badge">Django REST Framework</span>
                    <span class="badge">SQLite3</span>
                    <span class="badge">Police.uk CSV data</span>
                </section>

                <section class="grid">
                    <div class="card">
                        <h3>Project Details</h3>
                        <ul>
                            <li>Python version: <code>{sys.version.split()[0]}</code></li>
                            <li>Django version: <code>{django.get_version()}</code></li>
                            <li>Database: <code>SQLite3</code></li>
                            <li>Dataset size: <code>8,000 records</code></li>
                            <li>Admin site: <a href="/admin/">/admin/</a></li>
                            <li>Admin username: <code>admin</code></li>
                            <li>Admin password:  <code>adminuser123</code> </li>
                        </ul>
                    </div>

                    <div class="card">
                        <h3>Main REST Endpoints</h3>
                        <ul>
                            <li><a href="/api/crimes/">GET /api/crimes/</a></li>
                            <li><a href="/api/crimes/1/">GET /api/crimes/1/</a></li>
                            <li><a href="/api/forces/compare/">GET /api/forces/compare/</a></li>
                            <li><a href="/api/crimes/category-breakdown/">GET /api/crimes/category-breakdown/</a></li>
                            <li><a href="/api/crimes/outcome-summary/">GET /api/crimes/outcome-summary/</a></li>
                            <li><a href="/api/crimes/top-locations/">GET /api/crimes/top-locations/</a></li>
                            <li><a href="/api/crimes/create/">Open POST create endpoint</a> -- create a new crime record</li>
                        </ul>
                    </div>

                    <div class="card">
                        <h3>Example Queries</h3>
                        <ul>
                            <li><a href="/api/crimes/?force=kent">Kent records</a></li>
                            <li><a href="/api/crimes/?force=essex">Essex records</a></li>
                            <li><a href="/api/crimes/?category=Shoplifting">Shoplifting records</a></li>
                            <li><a href="/api/crimes/?outcome=investigation">Investigation outcomes</a></li>
                            <li><a href="/api/crimes/top-locations/?limit=20">Top 20 locations</a></li>
                        </ul>
                    </div>
                </section>

                <div class="footer">
                    Advanced Web Development courserwork Police force comparison
                </div>
            </main>
        </body>
    </html>
    """


    return HttpResponse(html)


@api_view(["GET"])
def crime_list(request):
    #Return a list of crime records
    crimes = CrimeRecord.objects.select_related(
        "police_force",
        "crime_category",
        "location"
    )
    # Filter by query parameters if provided
    force_code = request.GET.get("force")
    category = request.GET.get("category")
    outcome = request.GET.get("outcome")

    if force_code:
        crimes = crimes.filter(police_force__code__iexact=force_code)

    if category:
        crimes = crimes.filter(crime_category__name__icontains=category)

    if outcome:
        crimes = crimes.filter(last_outcome_category__icontains=outcome)


    # This keeps the browser/API response quick while still allowing testing
    limit = int(request.GET.get("limit", 50))
    limit = min(limit, 200)
    # Serialize the queryset with the read-only serializer for GET requests
    serializer = CrimeRecordSerializer(crimes[:limit], many=True)
    # Return a structured JSON response with the count of returned records, the maximum limit, and the serialized results
    return Response({
        "count_returned": len(serializer.data),
        "maximum_limit": 200,
        "results": serializer.data
    })

# here define the view function for retrieving a single crime record by its primary key (ID)
@api_view(["GET"])
def crime_detail(request, pk):

    #Return one crime record by database ID


    try:
        crime = CrimeRecord.objects.select_related(
            "police_force",
            "crime_category",
            "location"
        ).get(pk=pk)
        #if the record is found, serialize it using the read-only serializer for GET requests
    except CrimeRecord.DoesNotExist:
        return Response(
            {"error": "Crime record not found"},
            #set the HTTP status code to 404 Not Found if the record does not exist
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = CrimeRecordSerializer(crime)
    #return the serialized data in the response with a 200 OK status code
    return Response(serializer.data)


@api_view(["GET", "POST"])
def crime_create(request):
    
    #Create a new crime record using serializer validation.

    if request.method == "GET":
        # help message for users who access the endpoint with a GET request instead of POST
        return Response({
            "message": "Use POST to create a new crime record example on how below",
            "endpoint": "/api/crimes/create/",
            "method": "POST",
            "example_json": {
                "crime_id": "TEST-POST-001",
                "month": "2026-01",
                "police_force_code": "kent",
                "crime_type": "Shoplifting",
                "location_description": "Test location created through API",
                "longitude": "0.500000",
                "latitude": "51.250000",
                "lsoa_code": "TEST001",
                "lsoa_name": "Test Area",
                "last_outcome_category": "Under investigation",
                "context": "Created to test the POST endpoint"
            }
        })

    # This serializer checks that the submitted JSON has valid data before anything is saved into the database
    serializer = CrimeRecordCreateSerializer(data=request.data)

    if serializer.is_valid():
        # save() calls the create() method inside CrimeRecordCreateSerializer, which handles linking the new record
        crime = serializer.save()

        #return the newly created record using the normal read serializer so
        # the response matches the structure used by the other GET endpoints
        read_serializer = CrimeRecordSerializer(crime)

        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED
        )

    # If validation fails, return clear error messages 
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )






@api_view(["GET"])
def compare_forces(request):

    #Compare two police forces by total records and most common crime types requested via query parameters

    force1_code = request.GET.get("force1", "kent")
    force2_code = request.GET.get("force2", "essex")
    # Query the database for the two specified police forces
    forces = PoliceForce.objects.filter(code__in=[force1_code, force2_code])
    #if either of the specified police forces does not exist, return a 400 Bad Request response with an error message
    if forces.count() != 2:
        return Response(
            {"error": "Both force codes must exist. Try force1=kent&force2=essex."},
            status=status.HTTP_400_BAD_REQUEST
        )
    # Initialize an empty list to hold the comparison data for each police force
    response_data = []
    # Loop through each police force and calculate the total number of crime records and the top 5 most common crime categories for that force
    for force in forces:
        total = CrimeRecord.objects.filter(police_force=force).count()

        category_counts = (
            CrimeRecord.objects
            .filter(police_force=force)
            .values("crime_category__name")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        response_data.append({
            "force": force.name,
            "force_code": force.code,
            "total_records": total,
            "top_crime_categories": list(category_counts[:5]),
        })
    # Return the comparison data as a JSON response with a 200 OK status code
    return Response({
        "comparison": response_data
    })

# get request for crime category breakdown by police force
@api_view(["GET"])
def category_breakdown(request):
    # Summarise records by crime category for each police force
    breakdown = (
        CrimeRecord.objects
        .values("police_force__name", "crime_category__name")
        .annotate(total=Count("id"))
        .order_by("police_force__name", "-total")
    )

    return Response({
        "category_breakdown": list(breakdown)
    })

#get request for outcome summary by police force
@api_view(["GET"])
def outcome_summary(request):
  
    #summerize records by last outcome category

    # Query the database to group crime records by police force and last outcome category, counting the total number of records in each group
    records = (
        CrimeRecord.objects
        .values("police_force__name", "last_outcome_category")
        .annotate(total=Count("id"))
        .order_by("police_force__name", "-total")
    )
    # Clean the results to replace any null or empty outcome categories with a more user-friendly message
    cleaned_results= []
    # Loop through the grouped records and create a new list of dictionaries with cleaned data
    for item in records:
        cleaned_results.append({
            "police_force": item["police_force__name"],
            "outcome": item["last_outcome_category"] or "No outcome recorded",
            "total": item["total"],
        })
    # Return the cleaned results as a JSON response with a 200 OK status code
    return Response({
        "outcome_summary": cleaned_results
    })


@api_view(["GET"])
def top_locations(request):
    
    #Show the locations with the highest number of crime records
    # Limit the number of results returned based on a query parameter, with a default of 10 and a maximum of 50
    limit = int(request.GET.get("limit", 10))
    limit = min(limit, 50)
    #
    locations = (
        CrimeRecord.objects
        .values(
            "police_force__name",
            "location__location_description",
            "location__lsoa_name"
        )
        .annotate(total=Count("id"))
        .order_by("-total")[:limit]
    )
    # Return the top locations as a JSON response with a 200 OK status code
    return Response({
        "top_locations": list(locations)
    })
