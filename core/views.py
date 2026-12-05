from django.shortcuts import render
from .models import Paciente

def inicio(request):
    paciente = Paciente.objects.filter(id=7)
    
    return render(request, "core/inicio.html", {"pessoa": paciente})

def pacientes(request):
    if request.method == "POST":
        nome = request.POST["nome"]
        idade = request.POST["idade"]
        email = request.POST["email"]
        telefone = request.POST["telefone"]
        
        Paciente.objects.create(
            nome=nome,
            idade=idade,
            email=email,
            telefone=telefone
        )
        
    pacientes = Paciente.objects.all()
    
    return render(request, "core/pacientes.html", {'pacientes': pacientes})