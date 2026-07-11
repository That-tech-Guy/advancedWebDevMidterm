from django.contrib import admin
# import the models to register with the Django admin site
from .models import CrimeCategory, CrimeLocation, CrimeRecord, PoliceForce


# make the models manageable in the Django admin interface by registering them with custom admin classes
@admin.register(PoliceForce)
class PoliceForceAdmin(admin.ModelAdmin):

    # display the id, name, and code fields in the list view of the admin site
    list_display = ("id", "name", "code")
    search_fields = ("name", "code")


@admin.register(CrimeCategory)
class CrimeCategoryAdmin(admin.ModelAdmin):
    # display the id and name fields in the list view of the admin site
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(CrimeLocation)
class CrimeLocationAdmin(admin.ModelAdmin):

    # display the id, location_description, lsoa_name, longitude, and latitude 
    # fields in the list view of the admin site
    list_display = (
        "id",
        "location_description",
        "lsoa_name",
        "longitude",
        "latitude",
    )
    search_fields = (
        "location_description",
        "lsoa_name",
        "lsoa_code",
    )


@admin.register(CrimeRecord)
class CrimeRecordAdmin(admin.ModelAdmin):
    # display the id, month, police_force, crime_category, and last_outcome_category fields in the list view of the admin site
    list_display = (
        "id",
        "month",
        "police_force",
        "crime_category",
        "last_outcome_category",
    )
    list_filter = (
        "month",
        "police_force",
        "crime_category",
    )
    search_fields = (
        "crime_id",
        "reported_by",
        "falls_within",
        "location__lsoa_name",
        "location__location_description",
    )