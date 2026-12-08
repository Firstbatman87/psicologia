from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from .models import Paciente
from django.contrib import messages
from django.db.models import Q

def inicio(request):
    paciente = Paciente.objects.filter(id=2)
    
    return render(request, "core/inicio.html", {"pessoa": paciente})

def pacientes(request):
    pacientes = Paciente.objects.all()
    
    return render(request, "core/pacientes.html", {'pacientes': pacientes})

def procurar(request):
    if request.method == "GET":
        termo = request.GET.get("search", "").strip()
        
        if not termo:
            messages.error(request, "O campo de pesquisa não pode estar vazio.")
            return redirect("pacientes")
        
        pacientes = Paciente.objects.filter(Q(nome__icontains=termo) | Q(email__icontains=termo) | Q(telefone__icontains=termo))
        
        if not pacientes.exists():
            messages.info(request, "Nenhum paciente encontrado com o termo pesquisado.")
        
        return render(request, "core/pacientes.html", {"pacientes": pacientes, "termo": termo})
    
    return redirect("pacientes")

def editar_paciente(request, id):
    paciente = Paciente.objects.get(id=id)
    
    if request.method == "POST":
        paciente.nome = request.POST["nome"].strip()
        paciente.idade = request.POST["idade"]
        paciente.email = request.POST["email"]
        paciente.telefone = request.POST["telefone"]
    
        dados = {
            "paciente": paciente,
            "nome": paciente.nome,
            "idade": paciente.idade,
            "email": paciente.email,
            "telefone": paciente.telefone
        }
        
        if not paciente.nome or paciente.nome.isnumeric():
            messages.error(request, "O campo nome é obrigatório.")
            return render(request, "core/editar_paciente.html", dados)
        
        if not paciente.idade.isdigit() or int(paciente.idade) <= 0:
            messages.error(request, "O campo idade deve ser um número positivo.")
            return render(request, "core/editar_paciente.html", dados)
        
        try:
            validate_email(paciente.email)
        except ValidationError:
            messages.error(request, "O campo email deve ser um endereço de email válido.")
            return render(request, "core/editar_paciente.html", dados)
        
        paciente.save()
        
        return redirect("pacientes")
    
    return render(request, "core/editar_paciente.html", {"paciente": paciente})

def deletar_paciente(request, id):
    paciente = Paciente.objects.get(id=id)
    
    if request.method == "POST":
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
        
        dados = {
            "nome": paciente.nome,
            "idade": paciente.idade,
            "email": paciente.email,
            "telefone": paciente.telefone
        }
        
        if not paciente.nome or paciente.nome.isnumeric():
            messages.error(request, "O campo nome é obrigatório.")
            return render(request, "core/cadastrar.html", dados)
        
        if not paciente.idade.isdigit() or int(paciente.idade) <= 0:
            messages.error(request, "O campo idade deve ser um número positivo.")
            return render(request, "core/cadastrar.html", dados)
        
        try:
            validate_email(paciente.email)
        except ValidationError:
            messages.error(request, "O campo email deve ser um endereço de email válido.")
            return render(request, "core/cadastrar.html", dados)
        
        paciente.save()
        
        return redirect("pacientes")
    
    return render(request, "core/cadastrar.html")