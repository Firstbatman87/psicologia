from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import login
from django.db import IntegrityError, transaction
from .models import Paciente, Terapeuta

def cadastrar_terapeuta(request):
    if request.method == "POST":
        nome = request.POST.get("nome").strip()
        email = request.POST.get("email").strip().lower()
        senha = request.POST.get("senha")
        confirmar_senha = request.POST.get("confirmar_senha")
        
        dados = {
            "nome": nome,
            "email": email,
            "senha": senha,
            "confirmar_senha": confirmar_senha
        }
        
        if not nome:
            messages.error(request, "O nome é obrigatório.")
            return render(request, "core/cadastrar_terapeuta.html", dados)

        if not email:
            messages.error(request, "O e-mail é obrigatório.")
            return render(request, "core/cadastrar_terapeuta.html", dados)

        if not senha or not confirmar_senha:
            messages.error(request, "Preencha os dois campos de senha.")
            return render(request, "core/cadastrar_terapeuta.html", dados)

        if senha != confirmar_senha:
            messages.error(request, "As senhas não coincidem.")
            return render(request, "core/cadastrar_terapeuta.html", dados)
        
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Informe um e-mail válido.")
            return render(request, "core/cadastrar_terapeuta.html")
            
        if User.objects.filter(email_iexact=email).exists():
            messages.error(request, "Este e-mail já está cadastrado.")
            return render(request, "core/cadastrar_terapeuta.html")
        
        try:
            validate_password(senha)
        except ValidationError as erros:
            for erro in erros:
                messages.error(request, erro)
            return render(request, "core/cadastrar_terapeuta.html")
        
        try:
            with transaction.atomic():
                usuario = User.objects.create_user(
                    username=nome,
                    email=email,
                    password=senha,
                    first_name=nome
                )
                
                Terapeuta.objects.create(
                    usuario=usuario,
                    nome=nome
                )
                
        except IntegrityError:
            messages.error(request, "Não foi possível criar a conta. Verifique os dados.")
            return render(request, "core/cadastrar_terapeuta.html")
        
        messages.success(request, "Conta de terapeuta criada com sucesso!")
        return redirect("login")
    
    return render(request, "core/cadastrar_terapeuta.html")

def inicio(request):
    paciente = Paciente.objects.filter(id=2)
    
    return render(request, "core/inicio.html", {"pessoa": paciente})

def pacientes(request):
    pacientes = Paciente.objects.all()
    
    return render(request, "core/pacientes.html", {'pacientes': pacientes})

def procurar(request):
    if request.method == "GET":
        termo = request.GET.get("search").strip()
        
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
        paciente.nome = request.POST.get("nome").strip()
        paciente.idade = request.POST.get("idade")
        paciente.email = request.POST.get("email")
        paciente.telefone = request.POST.get("telefone")
    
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

def cadastrar_paciente(request):
    paciente = Paciente()
    
    if request.method == "POST":
        paciente.nome = request.POST.get("nome").strip()
        paciente.idade = request.POST.get("idade")
        paciente.email = request.POST.get("email")
        paciente.telefone = request.POST.get("telefone")
        
        dados = {
            "nome": paciente.nome,
            "idade": paciente.idade,
            "email": paciente.email,
            "telefone": paciente.telefone
        }
        
        if not paciente.nome or paciente.nome.isnumeric():
            messages.error(request, "O campo nome é obrigatório.")
            return render(request, "core/cadastrar_paciente.html", dados)
        
        if not paciente.idade.isdigit() or int(paciente.idade) <= 0:
            messages.error(request, "O campo idade deve ser um número positivo.")
            return render(request, "core/cadastrar_paciente.html", dados)
        
        try:
            validate_email(paciente.email)
        except ValidationError:
            messages.error(request, "O campo email deve ser um endereço de email válido.")
            return render(request, "core/cadastrar_paciente.html", dados)
        
        paciente.save()
        
        return redirect("pacientes")
    
    return render(request, "core/cadastrar_paciente.html")