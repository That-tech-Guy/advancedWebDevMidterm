from django.db import models


class PoliceForce(models.Model):
    """
    Store each police force once instead of repeating the force name
    thousands of times across the crime records
    """
    # Store each police force once instead of repeating the force name
    name =models.CharField(max_length= 100, unique = True)
    code= models.CharField(max_length=50, unique= True)

    def __str__(self):
        return self.name


class CrimeCategory(models.Model):
    
    # Stores each crime type 

    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class CrimeLocation(models.Model):

    #store the location description from the CSV, e.g. "On or near High Street
    location_description = models.CharField(max_length=255)
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )
    lsoa_code = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )
    lsoa_name = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    def __str__(self):
        if self.lsoa_name:
            # If the LSOA name is present, return a string that combines the location description and the LSOA name
            return f"{self.location_description} - {self.lsoa_name}"
        # If the LSOA name is missing, just return the location description
        return self.location_description


class CrimeRecord(models.Model):
    #store the crime record data from the CSV, with foreign keys to the other models for normalization
    crime_id = models.CharField(
        max_length=100,
        blank =True,
        null= True
    )

    month = models.CharField(
        max_length=7,
        help_text="Month of the crime record in YYYY-MM format"
    )

    # here we use a CharField for the crime type instead of a ForeignKey to CrimeCategory
    reported_by = models.CharField(max_length =100)
    falls_within = models.CharField(max_length=100)

    police_force = models.ForeignKey(
        PoliceForce,
        on_delete=models.CASCADE,
        related_name="crime_records"
    )

    crime_category = models.ForeignKey(
        CrimeCategory,
        on_delete=models.CASCADE,
        related_name="crime_records"
    )

    location = models.ForeignKey(
        CrimeLocation,
        on_delete=models.CASCADE,
        related_name="crime_records"
    )

    last_outcome_category = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Outcome category is missing for anti-social behaviour records"
    )

    context = models.TextField(
        blank=True,
        null=True
    )

    # automatically set the created_at field to the current date and time when a new CrimeRecord instance is created
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        ordering = ["police_force__name", "crime_category__name", "id"]


    def __str__(self):
        return f"{self.police_force.name} - {self.crime_category.name} - {self.month}"