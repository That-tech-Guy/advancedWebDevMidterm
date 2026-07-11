import re
# import the Django REST Framework serializers module and the models defined in the current app
from rest_framework import serializers
from .models import CrimeCategory, CrimeLocation, CrimeRecord, PoliceForce


# Serializer for basic police force details like    Kent Police and Essex Police
class PoliceForceSerializer(serializers.ModelSerializer):
    class Meta:
        model = PoliceForce
        # Only expose basic identifying fields to the frontend
        fields = ["id", "name", "code"]


# Serializer for crime categories
class CrimeCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CrimeCategory
        #send both ID and readable name so UI doesn't have to map numeric IDs
        fields = ["id", "name"]


# Serializer for geographical location data tied to a crime
class CrimeLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CrimeLocation
        # Include LSOA   details for regional mapping
        fields = [
            "id",
            "location_description",
            "longitude",
            "latitude",
            "lsoa_code",
            "lsoa_name",
        ]


# ,ain read-only serializer used when querying/viewing crime records
class CrimeRecordSerializer(serializers.ModelSerializer):


    # Embed full nested JSON objects instead of just returning database foreign key IDs
    police_force = PoliceForceSerializer(read_only= True)
    crime_category = CrimeCategorySerializer(read_only =True)
    location = CrimeLocationSerializer(read_only = True)

    class Meta:
        model = CrimeRecord
        #explicitly list all fields returned in the API GET response
        fields=[
            "id",
            "crime_id",
            "month",
            "reported_by",
            "falls_within",
            "police_force",
            "crime_category",
            "location",
            "last_outcome_category",
            "context",
            "created_at",
        ]


# Dedicated serializer for POST requests to create new crime records
class CrimeRecordCreateSerializer(serializers.Serializer):
    #crime ID from the external data source
    crime_id = serializers.CharField(required=False, allow_blank=True, max_length=100)
    # expected month format  YYYY-MM
    month = serializers.CharField(max_length = 7)
    # Accept simple string codes 
    police_force_code = serializers.CharField(max_length=50)
    # sccept the raw category name 
    crime_type = serializers.CharField(max_length=100)
    # Street or area description where the crime occurred
    location_description = serializers.CharField(max_length=255)

    # Coordinates are optional 
    longitude = serializers.DecimalField(
        max_digits=9,
        decimal_places = 6,
        required=False,
        allow_null=True
    )

    latitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        required=False,
        allow_null=True
    )

    #optional regional census data fields
    lsoa_code = serializers.CharField(required=False, 
                                      allow_blank=True, max_length=50)
    lsoa_name = serializers.CharField(required=False, 
                                      allow_blank=True, 
                                      max_length=150)


    # Status of the investigation 
    last_outcome_category = serializers.CharField(required=False, allow_blank=True, max_length=255)
    # extra context or notes about the incident
    context = serializers.CharField(required=False, allow_blank=True)

    def validate_month(self, value):


        # regex to  enforce YYYY-MM format 
        if not re.match(r"^\d{4}-\d{2}$", value):
            raise serializers.ValidationError("Month must use the format YYYY-MM")

        return value

    def validate_police_force_code(self, value):
        cleaned_value = value.strip().lower()
        # Ensure the submitted police force code actually exists in our database before saving
        if not PoliceForce.objects.filter(code=cleaned_value).exists():
            raise serializers.ValidationError(
                "Police force code must already exist, for example 'kent' or 'essex'"
            )

        return cleaned_value

    def create(self, validated_data):
        # Fetch the verified PoliceForce model instance from the database
        police_force = PoliceForce.objects.get(
            code=validated_data["police_force_code"]
        )

        # Look up the category by name, or insert a new one if it not exist yet
        crime_category, _ = CrimeCategory.objects.get_or_create(
            name=validated_data["crime_type"]
        )

        # Look up the location footprint, or create a new location record if unique
        crime_location, _ = CrimeLocation.objects.get_or_create(
            location_description=validated_data["location_description"],
            longitude=validated_data.get("longitude"),
            latitude=validated_data.get("latitude"),
            lsoa_code=validated_data.get("lsoa_code") or None,
            lsoa_name=validated_data.get("lsoa_name") or None,
        )

        # Assemble and save the master CrimeRecord linking all related models together
        return CrimeRecord.objects.create(
            crime_id=validated_data.get("crime_id") or None,
            month=validated_data["month"],
            reported_by=police_force.name,
            falls_within=police_force.name,
            police_force=police_force,
            crime_category=crime_category,
            location=crime_location,
            last_outcome_category=validated_data.get("last_outcome_category") or None,
            context=validated_data.get("context") or None,
        )