from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
class Department(models.Model):
    deptId = models.CharField(max_length=20, blank=True)
    deptName = models.CharField(unique=True, max_length=20)
    def __str__(self):
        return self.deptName
class Team(models.Model):
    teamId = models.CharField(max_length=20, blank=True)
    teamName = models.CharField(unique=True, max_length=20)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    def __str__(self):
        return self.teamName
class Staff(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    staffId = models.CharField(max_length=20, blank=True)
    staffName = models.CharField(max_length=50, blank=True)
    contactNumber = models.CharField(max_length=20, blank=True, null=True)
    staffRole = models.CharField(max_length=20, default="Engineer") 
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self):
        return self.user.username if self.user else self.staffName or f"Staff {self.id}"
class HealthSession(models.Model):
    name = models.CharField(max_length=100, unique=True)
    date_created = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True) 
    def __str__(self):
        return f"{self.name} ({self.date_created.strftime('%Y-%m-%d')})"
class Health_Check_Card(models.Model):
    cardId = models.CharField(max_length=20, blank=True)
    cardTitle = models.CharField(max_length=50)
    cardDescGreen = models.TextField(null=True, blank=True)
    cardDescRed = models.TextField(null=True, blank=True)
    cardImage = models.ImageField(upload_to="card_images/", null=True, blank=True)
    cardStatus = models.BooleanField(default=True) 
    def __str__(self):
        return self.cardTitle
class Vote(models.Model):
    VOTE_CHOICES = [
        ("Green", "Green"),
        ("Yellow", "Yellow"), 
        ("Red", "Red"),
    ]
    PROGRESS_CHOICES = [
        ("I", "Improving"),
        ("S", "Stable"),
        ("W", "Getting Worse"),
    ]
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    card = models.ForeignKey(Health_Check_Card, on_delete=models.CASCADE)
    session = models.ForeignKey(HealthSession, on_delete=models.CASCADE, related_name="votes", null=True, blank=True)
    voteValue = models.CharField(max_length=10, choices=VOTE_CHOICES)
    progress = models.CharField(max_length=10, choices=PROGRESS_CHOICES, blank=True, null=True)
    voteDateTime = models.DateTimeField(auto_now=True)
    class Meta:
        unique_together = ("staff", "card", "session") 
    def __str__(self):
        session_name = self.session.name if self.session else "No Session"
        return f"{self.staff} - {self.card.cardTitle} in {session_name} - {self.voteValue}"