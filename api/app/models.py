from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class UserSelection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    year = models.IntegerField()
    race = models.CharField(max_length=100)
    driver_1 = models.CharField(max_length=3)
    driver_2 = models.CharField(max_length=3)
    created_at = models.DateTimeField(auto_now_add=True)