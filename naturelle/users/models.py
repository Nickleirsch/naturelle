from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib import admin

class User(AbstractUser):
    phone_num = models.CharField(max_length=15)
    age = models.IntegerField(default=18)
