from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('STAFF', 'Funcionário'),
        ('DRIVER', 'Motorista'),
    )

    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    phone = models.CharField(max_length=20, blank=True, null=True)

class Driver(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    cnh = models.CharField(max_length=20)
    vehicle_info = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.user.get_full_name()

class Route(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pendente'),
        ('IN_PROGRESS', 'Em andamento'),
        ('COMPLETED', 'Finalizada'),
        ('PROBLEM', 'Problema'),
    )

    title = models.CharField(max_length=255)
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_routes')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    start_time = models.DateTimeField()
    end_time = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class RouteStop(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='stops')

    name = models.CharField(max_length=255)
    address = models.TextField()

    order = models.IntegerField()  # ordem da parada
    completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.route.title} - {self.name}"

class Message(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)

    content = models.TextField()
    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

class Occurrence(models.Model):
    TYPE_CHOICES = (
        ('DELAY', 'Atraso'),
        ('BREAKDOWN', 'Problema mecânico'),
        ('TRAFFIC', 'Trânsito'),
        ('OTHER', 'Outro'),
    )

    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='occurrences')
    reported_by = models.ForeignKey(User, on_delete=models.CASCADE)

    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

class DriverLocation(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE)

    latitude = models.FloatField()
    longitude = models.FloatField()

    created_at = models.DateTimeField(auto_now_add=True)