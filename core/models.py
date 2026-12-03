from django.db import models

# Create your models here.

class paciente(models.Model):
    nome = models.CharField(max_length=100)
    idade = models.IntegerField()
    email = models.EmailField()
    telefone = models.CharField(max_length=20, blank=True)
    
paciente.objects.create(
    nome='Sidney',
    idade=15,
    email='sidney@example.com',
    telefone='1234567890'
)