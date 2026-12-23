from django.conf import settings
from django.db import models


class Company(models.Model):
    name = models.CharField(max_length=100, unique=True)


class Application(models.Model):
    STATUSES = [(s, s) for s in ["Applied", "Interview", "Offer", "Rejected"]]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUSES, default="Applied")
    created_at = models.DateTimeField(auto_now_add=True)


class InterviewRound(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="rounds")
    name = models.CharField(max_length=100)
    date = models.DateField()
