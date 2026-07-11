from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
# Import the models so we can create test data for the API endpoints
from .models import CrimeCategory, CrimeLocation, CrimeRecord, PoliceForce


#unit tests for crime API endpoints
class CrimeAPITests(APITestCase):

    # Set up test data for the API endpoints
    def setUp(self):
        # Create test police forces so the tests do not depend on the real loaded database
        self.kent_force = PoliceForce.objects.create(
            name="Kent Police",
            code="kent"
        )

        self.essex_force = PoliceForce.objects.create(
            name="Essex Police",
            code="essex"
        )

        # Create test crime categories used by the sample crime records
        self.shoplifting_category = CrimeCategory.objects.create(
            name="Shoplifting"
        )

        self.violence_category = CrimeCategory.objects.create(
            name="Violence and sexual offences"
        )

        # Create test locations so each crime record has a valid linked location
        self.kent_location =CrimeLocation.objects.create(
            location_description="On or near Kent Test Street",
            longitude=0.500000,
            latitude= 51.250000,
            lsoa_code ="KENT001",
            lsoa_name="Kent Test Area"
        )
        # Create a second location for the Essex test record
        self.essex_location = CrimeLocation.objects.create(
            location_description="On or near Essex Test Road",
            longitude=0.700000,
            latitude=51.750000,
            lsoa_code="ESSEX001",
            lsoa_name="Essex Test Area"
        )

        # Create one Kent record and one Essex record for testing GET endpoints
        self.kent_crime = CrimeRecord.objects.create(
            crime_id="KENT-TEST-001",
            month="2026-01",
            reported_by="Kent Police",
            falls_within="Kent Police",
            police_force=self.kent_force,
            crime_category=self.shoplifting_category,
            location=self.kent_location,
            last_outcome_category="Under investigation",
            context="Test Kent record"
        )
        # Create a second record for Essex Police to test the comparison endpoint
        self.essex_crime = CrimeRecord.objects.create(
            crime_id="ESSEX-TEST-001",
            month="2026-01",
            reported_by="Essex Police",
            falls_within="Essex Police",
            police_force=self.essex_force,
            crime_category=self.violence_category,
            location=self.essex_location,
            last_outcome_category="Unable to prosecute suspect",
            context="Test Essex record"
        )

    def test_homepage_loads_successfully(self):
        # Test that the homepage opens without error and contains the word "Crime"
        response = self.client.get("/")
        # Check that the response is 200 OK and contains the word "Crime"
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check that the response contains the word "Crime" in the content
        self.assertContains(response, "Crime")

    def test_crime_list_endpoint_returns_records(self):
        # Test that the main crime list endpoint returns crime data
        url = reverse("crime-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        # Check that at least two records are returned (Kent and Essex)
        self.assertGreaterEqual(response.data["count_returned"], 2)

    def test_crime_list_can_filter_by_force(self):
        # Test that the crime list endpoint can filter records by police force code
        url =reverse("crime-list")
        response =self.client.get(url, {"force": "kent"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
    # Check that only one record is returned for Kent Police
        first_result = response.data["results"][0]
        self.assertEqual(first_result["police_force"]["code"], "kent")

    def test_crime_detail_endpoint_returns_single_record(self):
        # Test that one individual crime record can be retrieved by its database ID
        url = reverse("crime-detail", kwargs={"pk": self.kent_crime.id})
        response = self.client.get(url)

# Check that the response is 200 OK and contains the expected crime ID and category name
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["crime_id"], "KENT-TEST-001")
        self.assertEqual(response.data["crime_category"]["name"], "Shoplifting")




    # Check that the response contains the expected location description
    def test_crime_detail_returns_404_for_missing_record(self):
        # Test that the API returns a proper 404 response when the record does not exist
        url = reverse("crime-detail", kwargs={"pk": 99999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("error", response.data)


    # Test the custom endpoints that provide aggregated data for the frontend
    def test_compare_forces_endpoint_returns_comparison(self):
        # Test the endpoint that compares Kent Police and Essex Police
        url = reverse("compare-forces")
        response = self.client.get(url, {"force1": "kent", "force2": "essex"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("comparison", response.data)
        # Check that the comparison data contains two entries, one for each force
        self.assertEqual(len(response.data["comparison"]), 2)

    def test_category_breakdown_endpoint_returns_grouped_data(self):
        # Test that the category breakdown endpoint returns grouped crime category totals
        url = reverse("category-breakdown")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("category_breakdown", response.data)
        # Check that at least two categories are returned in the breakdown
        self.assertGreaterEqual(len(response.data["category_breakdown"]), 2)

    def test_outcome_summary_endpoint_returns_grouped_data(self):
        # Test that the outcome endpoint returns grouped last outcome category totals
        url = reverse("outcome-summary")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("outcome_summary", response.data)
        self.assertGreaterEqual(len(response.data["outcome_summary"]), 2)


    # Test that the top locations endpoint returns location-based grouped results
    def test_top_locations_endpoint_returns_locations(self):
        # Test that the top locations endpoint returns location-based grouped results
        url = reverse("top-locations")
        response = self.client.get(url, {"limit": 5})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("top_locations", response.data)
        self.assertGreaterEqual(len(response.data["top_locations"]), 1)


    # Test that the POST endpoint can create a new crime record with valid data
    def test_create_crime_record_with_valid_post_data(self):
        # Test that the POST endpoint can create a new crime record
        url = reverse("crime-create")

        # This test data follows the same structure as the example JSON in the README
        post_data = {
            "crime_id": "POST-TEST-001",
            "month": "2026-01",
            "police_force_code": "kent",
            "crime_type": "Shoplifting",
            "location_description": "Test location created by unit test",
            "longitude": "0.600000",
            "latitude": "51.300000",
            "lsoa_code": "POST001",
            "lsoa_name": "Post Test Area",
            "last_outcome_category": "Under investigation",
            "context": "Created during unit testing"
        }

        response = self.client.post(url, post_data, format="json")


        # Check that the response is 201 Created and that the new record exists in the database
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CrimeRecord.objects.count(), 3)
        self.assertTrue(
            CrimeRecord.objects.filter(crime_id="POST-TEST-001").exists()
        )

    def test_create_crime_record_rejects_invalid_month(self):
        # Test that serializer validation rejects a month that is not in YYYY-MM format
        url = reverse("crime-create")


        # This test data uses an invalid month format to trigger the validation error
        post_data = {
            "crime_id": "BAD-MONTH-001",
            "month": "January 2026",
            "police_force_code": "kent",
            "crime_type": "Shoplifting",
            "location_description": "Invalid month test location"
        }
        # Send the POST request to the API endpoint with the invalid month data
        response = self.client.post(url, post_data, format="json")
        # Check that the response is 400 Bad Request and that the error message mentions the "month" field
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("month", response.data)

    def test_create_crime_record_rejects_unknown_force(self):
        # Test that serializer validation rejects a police force code that is not in the database
        url = reverse("crime-create")
        # This test data uses an unknown police force code to trigger the validation error
        post_data = {
            "crime_id": "BAD-FORCE-001",
            "month": "2026-01",
            "police_force_code": "unknown-force",
            "crime_type": "Shoplifting",
            "location_description": "Invalid force test location"
        }
        # Send the POST request to the API endpoint with the invalid police force code
        response = self.client.post(url, post_data, format="json")
            # Check that the response is 400 Bad Request and that the error message mentions the "police_force_code" field
        self.assertEqual( response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("police_force_code", response.data)