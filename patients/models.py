from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Patient(models.Model):
    class GENDER_CHOICES(models.TextChoices):
        MALE = 'M', 'Male'
        FEMALE = 'F', 'Female'
        OTHER = 'O', 'Other'
        PREFER_NOT_TO_SAY = 'NX', 'Prefer not to say'
    name=models.CharField(max_length=120)
    age=models.PositiveIntegerField()
    gender=models.CharField(max_length=10, choices=GENDER_CHOICES)
    doctor=models.ForeignKey(User, on_delete=models.CASCADE, related_name='patients')
    admission_date=models.DateTimeField(auto_now_add=True)
    is_active=models.BooleanField(default=True)

    def __str__(self):
        return self.name
    
class ClinicalRecord(models.Model):
    patient=models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='records')
    heart_rate=models.PositiveIntegerField()
    map=models.FloatField()
    spo2=models.FloatField()
    temp=models.FloatField()
    respiratory_rate=models.PositiveIntegerField(null=True, blank=True)
    timestamp=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.patient.name
    
class CriticalEvent(models.Model):
    class RISK_CHOICES(models.TextChoices):
        LOW='low'
        MODERATE='moderate'
        HIGH='high'
    patient=models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='critical_events')
    risk_score=models.FloatField()
    risk_category=models.CharField(max_length=20, choices=RISK_CHOICES)
    recommended_action=models.CharField(max_length=50)
    reason=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.patient.name

# Vinayak pqlr08voj
# admin:user 2005