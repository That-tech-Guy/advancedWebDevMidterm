from django.urls import path
# import the views from the crime_api app so that they can be connected to URL patterns
from . import views


# These URL patterns connect each API endpoint to its view function
urlpatterns = [
    path("crimes/", views.crime_list, name="crime-list"),
    path("crimes/create/", views.crime_create, name ="crime-create"),
    path("crimes/<int:pk>/", views.crime_detail, name="crime-detail"),
    path("forces/compare/", views.compare_forces, name="compare-forces"),
    path("crimes/category-breakdown/", views.category_breakdown, name="category-breakdown"),
    path("crimes/outcome-summary/", views.outcome_summary, name = "outcome-summary"),
    path("crimes/top-locations/", views.top_locations, name="top-locations"),
]