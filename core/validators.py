from django.core.validators import MaxValueValidator, MinValueValidator

# Largest integer the database can compare against an ID.
MAX_ID = 2**63 - 1

ID_VALIDATORS = [MinValueValidator(-MAX_ID), MaxValueValidator(MAX_ID)]
