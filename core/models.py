from django.db import models
from django.contrib.auth.models import User
from django.db.models import Q

# Create your models here.

class Paciente(models.Model):
    usuario = models.OneToOneField(
        User, on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name="paciente"
    )
    
    nome = models.CharField(max_length=100)
    idade = models.IntegerField()
    email = models.EmailField()
    telefone = models.CharField(max_length=20, blank=True)
    
class Terapeuta(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="terapeuta"
    )
    
    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20, blank=True)
    registro_profissional = models.CharField(max_length=50, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    
class Vinculo(models.Model):
    terapeuta = models.ForeignKey(
        Terapeuta, 
        on_delete=models.CASCADE, 
        related_name="vinculos"
    )
    
    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.CASCADE,
        related_name="vinculos"
    )
    
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    encerrado_em = models.DateTimeField(null=True, blank=True)
      
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["paciente"],
                condition=Q(ativo=True),
                name="paciente_apenas_um_vinculo_ativo"
            )
        ]
        
class Atendimento(models.Model):
    terapeuta = models.ForeignKey(
        Terapeuta,
        on_delete=models.CASCADE,
        related_name="atendimentos"
    )
    
    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.CASCADE,
        related_name="atendimentos"
    )
    
    data = models.CharField()
    horario = models.CharField()
    duracao = models.PositiveIntegerField(default=60)
    
    status = models.CharField(
        max_length=20,
        default="agendado",
        choices= [
            ("agendado", "Agendado"),
            ("realizado", "Realizado"),
            ("cancelado", "Cancelado"),
        ]
    )
    
    criado_em = models.DateTimeField(auto_now_add=True)