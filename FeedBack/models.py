from django.db import models

# Create your models here.
class userdetails(models.Model):
    name=models.CharField(max_length=30)
    username=models.CharField(max_length=20)
    password=models.CharField(max_length=10)
    email=models.EmailField()
    phonenumber=models.IntegerField()


# models.py

# models.py
from django.db import models

from django.db import models

class Feedback(models.Model):
    name = models.CharField(max_length=255)
    message = models.TextField()
    viewed = models.BooleanField(default=False)  # Track if feedback is viewed or not

    def __str__(self):
        return self.name

