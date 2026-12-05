from django.shortcuts import redirect, render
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

def editar_paciente(request, id):
    paciente = Paciente.objects.get(id=id)
    
    if request.method == "POST":
        paciente.nome = request.POST["nome"]
        paciente.idade = request.POST["idade"]
        paciente.email = request.POST["email"]
        paciente.telefone = request.POST["telefone"]
        
        paciente.save()
        
        return redirect("pacientes")
    
    return render(request, "core/editar_paciente.html", {"paciente": paciente})