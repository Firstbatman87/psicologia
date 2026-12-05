import email

from django.shortcuts import redirect, render
from .models import Paciente
from django.contrib import messages

def inicio(request):
    paciente = Paciente.objects.filter(id=2)
    
    return render(request, "core/inicio.html", {"pessoa": paciente})

def pacientes(request):
    pacientes = Paciente.objects.all()
    
    return render(request, "core/pacientes.html", {'pacientes': pacientes})

def editar_paciente(request, id):
    paciente = Paciente.objects.get(id=id)
    
    if request.method == "POST":
        nome = request.POST["nome"].strip()
        idade = request.POST["idade"]
        email = request.POST["email"]
        telefone = request.POST["telefone"]
        
        if not nome:
            messages.error(request, "O campo nome é obrigatório.")
            return redirect("editar_paciente", id=id)
        
        if not idade.isdigit() or int(idade) <= 0:
            messages.error(request, "O campo idade deve ser um número positivo.")
            return redirect("editar_paciente", id=id)
        
        if not email:
            messages.error(request, "O campo email é obrigatório.")
            return redirect("editar_paciente", id=id)
        
        paciente.save()
        
        return redirect("pacientes")
    
    return render(request, "core/editar_paciente.html", {"paciente": paciente})

def deletar_paciente(request, id):
    paciente = Paciente.objects.get(id=id)
    
    if request.method == "POST":
        paciente = Paciente.objects.get(id=id)
        paciente.delete()
        
        return redirect("pacientes")
    
    return render(request, "core/confirmar_exclusao.html", {"paciente": paciente})

def cadastrar(request):
    paciente = Paciente()
    
    if request.method == "POST":
        paciente.nome = request.POST["nome"].strip()
        paciente.idade = request.POST["idade"]
        paciente.email = request.POST["email"]
        paciente.telefone = request.POST["telefone"]
        
        if not paciente.nome or paciente.nome.isnumeric():
            messages.error(request, "O campo nome é obrigatório.")
            return render(request, "core/cadastrar.html", {
                "nome": paciente.nome,
                "idade": paciente.idade,
                "email": paciente.email,
                "telefone": paciente.telefone
            })
        
        if not paciente.idade.isdigit() or int(paciente.idade) <= 0:
            messages.error(request, "O campo idade deve ser um número positivo.")
            return render(request, "core/cadastrar.html", {
                "nome": paciente.nome,
                "idade": paciente.idade,
                "email": paciente.email,
                "telefone": paciente.telefone
            })
        
        if not paciente.email:
            messages.error(request, "O campo email é obrigatório.")
            return render(request, "core/cadastrar.html", {
                "nome": paciente.nome,
                "idade": paciente.idade,
                "email": paciente.email,
                "telefone": paciente.telefone
            })
        
        paciente.save()
        
        return redirect("pacientes")
    
    return render(request, "core/cadastrar.html")