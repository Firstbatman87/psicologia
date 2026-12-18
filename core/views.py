from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import login, logout
from django.db import IntegrityError, transaction
from .models import Paciente, Terapeuta, Vinculo, Atendimento, Atividade
from django.contrib.auth import authenticate
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_time
from datetime import datetime, timedelta

def escolher_cadastro(request):
    return render(request, "core/escolher_cadastro.html")

def cadastrar_terapeuta(request):
    if request.method == "POST":
        nome = (request.POST.get("nome") or "").strip()
        email = (request.POST.get("email") or "").strip().lower()
        senha = request.POST.get("senha") or ""
        confirmar_senha = request.POST.get("confirmar_senha")
        
        dados = {
            "nome": nome,
            "email": email
        }
        
        if not nome:
            messages.error(request, "O nome é obrigatório.")
            return render(request, "core/cadastro_terapeuta.html", dados)

        if not email:
            messages.error(request, "O e-mail é obrigatório.")
            return render(request, "core/cadastro_terapeuta.html", dados)

        if not senha or not confirmar_senha:
            messages.error(request, "Preencha os dois campos de senha.")
            return render(request, "core/cadastro_terapeuta.html", dados)

        if senha != confirmar_senha:
            messages.error(request, "As senhas não coincidem.")
            return render(request, "core/cadastro_terapeuta.html", dados)
        
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Informe um e-mail válido.")
            return render(request, "core/cadastro_terapeuta.html", dados)
            
        if User.objects.filter(email__iexact=email).exists():
            usuario = authenticate(
                request,
                username=email,
                password=senha,
            )
            
            if usuario is not None:
                messages.success(request, "Entrando na conta.")
                login(request, usuario)
                return redirect("inicio")
            
            messages.error(request, "Este e-mail já está cadastrado.")
            return render(request, "core/cadastro_terapeuta.html", dados)
        
        try:
            validate_password(senha)
        except ValidationError as erros:
            for erro in erros:
                messages.error(request, erro)
            return render(request, "core/cadastro_terapeuta.html", dados)
        
        try:
            with transaction.atomic():
                usuario = User.objects.create_user(
                    username=email,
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
            return render(request, "core/cadastro_terapeuta.html", dados)
        
        usuario = authenticate(
            request,
            username=email,
            password=senha,
        )
        
        if usuario is not None:
            messages.success(request, "Conta criada com sucesso!")
            login(request, usuario)
            return redirect("inicio")
    
    return render(request, "core/cadastro_terapeuta.html")

def cadastro_paciente(request):
    terapeutas = Terapeuta.objects.all()
    
    if request.method == "POST":
        nome = (request.POST.get("nome") or "").strip()
        idade = request.POST.get("idade", "").strip()
        email = (request.POST.get("email") or "").strip().lower()
        terapeuta = request.POST.get("terapeuta")
        senha = request.POST.get("senha") or ""
        confirmar_senha = request.POST.get("confirmar_senha")
        
        dados = {
            "nome": nome,
            "email": email,
            "idade": idade,
            "terapeutas": terapeutas,
        }
            
        if not terapeuta or not nome or not idade or not email or not senha or not confirmar_senha:
            messages.error(request, "Preencha todos os campos.")
            return render(request, "core/cadastro_paciente.html", dados)
        
        if not idade.isdigit() or int(idade) <= 0:
            messages.error(request, "Digite uma idade válida.")
            return render(request, "core/cadastro_paciente.html", dados)

        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Digite um e-mail válido.")
            return render(request, "core/cadastro_paciente.html", dados)
            
        if User.objects.filter(email__iexact=email).exists():
            usuario = authenticate(
                request,
                username=email,
                password=senha,
            )
            
            if usuario is not None:
                messages.success(request, "Entrando na conta.")
                login(request, usuario)
                return redirect("inicio")
            
            messages.error(request, "Este e-mail já está cadastrado.")
            return render(request, "core/cadastro_paciente.html", dados)
        
        if senha != confirmar_senha:
            messages.error(request, "As senhas não coincidem.")
            return render(request, "core/cadastro_paciente.html", dados)
        
        try:
            validate_password(senha)
        except ValidationError as erro:
            for mensagem in erro.messages:
                messages.error(request, mensagem)
            return render(request, "core/cadastro_paciente.html", dados)
        
        try:
            with transaction.atomic():
                terapeuta_obj = Terapeuta.objects.get(id=terapeuta)
                
                usuario = User.objects.create_user(
                    username=email,
                    email=email,
                    password=senha,
                    first_name=nome
                )
                
                paciente = Paciente.objects.create(
                    usuario=usuario,
                    nome=nome,
                    idade=int(idade),
                    email=email,
                )
                
                vinculos = Vinculo.objects.create(
                    terapeuta=terapeuta_obj,
                    paciente=paciente,
                )
                
        except IntegrityError:
            messages.error(request, "Não foi possível criar a conta. Verifique os dados.")
            return render(request, "core/cadastro_paciente.html", dados)
        except ValueError:
            messages.error(request, "Selecione um terapeuta.")
            return render(request, "core/cadastro_paciente.html", dados)
            
        usuario = authenticate(
            request,
            username=email,
            password=senha,
        )
            
        if usuario is not None:
            messages.success(request, "Conta criada com sucesso!")
            login(request, usuario)
            return redirect("inicio")
    
    return render(request, "core/cadastro_paciente.html", {"terapeutas": terapeutas})

def entrar(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        senha = request.POST.get("senha", "")

        usuario = authenticate(
            request,
            username=email,
            password=senha,
        )

        if usuario is not None:
            login(request, usuario)
            return redirect("inicio")

        messages.error(request, "E-mail ou senha incorretos.")

    return render(request, "core/login.html")

@login_required(login_url="login")
def sair(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")
    
    return redirect("inicio")

@login_required(login_url="login")
def inicio(request):
    usuario = request.user
    
    if usuario.is_superuser:
        tipo = "admin"
        
        return render(request, "core/inicio.html", {
            "nome": usuario.first_name,
            "tipo": tipo
        })
        
    elif hasattr(usuario, "terapeuta"):
        tipo = "terapeuta"
        
        terapeuta = usuario.terapeuta
        
        total_pacientes = Paciente.objects.filter(
            vinculos__terapeuta=terapeuta,
            vinculos__ativo=True,
        ).count()
        
        return render(request, "core/inicio.html", {
            "nome": usuario.first_name,
            "tipo": tipo,
            "total": total_pacientes,
        })
        
    elif hasattr(usuario, "paciente"):
        paciente = usuario.paciente

        hoje = timezone.localdate()
        hora_hoje = timezone.localtime()

        terapeuta = Terapeuta.objects.filter(
            vinculos__paciente=paciente,
            vinculos__ativo=True,
        ).first()

        atendimento = Atendimento.objects.filter(
            paciente=paciente,
            status="agendado",
            horario__gte=hora_hoje,
            data__gte=hoje,
            terapeuta__vinculos__paciente=paciente,
            terapeuta__vinculos__ativo=True,
        ).order_by("data", "horario").first()
        
        dados = {
            "tipo": "paciente",
            "terapeuta": terapeuta,
            "paciente": paciente,
            "atendimento": atendimento,
            "nome": paciente.nome,
        }
        
        return render(request, "core/inicio.html", dados)

    else:
        tipo = "indefinido"
        
    return render(request, "core/inicio.html", {
        "nome": usuario.first_name,
        "tipo": tipo,
        "total": total_pacientes,
        })

@login_required(login_url="login")
def pacientes(request):
    if not hasattr(request.user, "terapeuta"):
        return redirect("inicio")
    
    terapeuta = request.user.terapeuta
    tipo = "terapeuta"
    
    pacientes = Paciente.objects.filter(
        vinculos__terapeuta=terapeuta,
        vinculos__ativo=True
    )
    
    return render(request, "core/pacientes.html", {
        'pacientes': pacientes,
        "tipo": tipo,
        })

@login_required(login_url="login")
def agenda(request):
    usuario = request.user
    
    if hasattr(usuario, "terapeuta"):
        terapeuta = usuario.terapeuta
        tipo = "terapeuta"
        
        atendimentos = Atendimento.objects.filter(
            terapeuta=terapeuta,
            paciente__vinculos__terapeuta=terapeuta,
            paciente__vinculos__ativo=True,
        ).distinct().exclude(status="cancelado")
        
    elif hasattr(usuario, "paciente"):
        paciente = usuario.paciente
        tipo = "paciente"
        
        atendimentos = Atendimento.objects.filter(
            paciente=paciente,
            terapeuta__vinculos__paciente=paciente,
            terapeuta__vinculos__ativo=True,
        ).distinct().exclude(status="cancelado")
        
    else:
        atendimentos = Atendimento.objects.none()
        tipo = "admin"
        
    return render(request, "core/agenda.html", {
        "atendimentos": atendimentos,
        "tipo": tipo,
    })
    
@login_required(login_url="login")
def agendar_atendimento(request):
    usuario = request.user
    
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem agendar atendimentos.")
        return redirect("agenda")
    
    terapeuta = usuario.terapeuta
    
    pacientes = Paciente.objects.filter(
        vinculos__terapeuta=terapeuta,
        vinculos__ativo=True,
    ).distinct()
    
    if request.method == "POST":
        paciente_id = request.POST.get("paciente")
        data = request.POST.get("data")
        horario = request.POST.get("horario")
        duracao = request.POST.get("duracao")
        
        paciente = get_object_or_404(
            Paciente,
            id=paciente_id,
            vinculos__terapeuta=terapeuta,
            vinculos__ativo=True,
        )
        
        data_obj = parse_date(data)
        horario_obj = parse_time(horario)
        
        if data_obj is None or horario_obj is None:
            messages.error(request, "Informe uma data e um horário válidos.")
            return render(request, "core/agendar_atendimento.html", {
                "pacientes": pacientes
            })
            
        if not duracao.isdigit() or int(duracao) <= 0:
            messages.error(request, "Informe uma duração válida.")
            return render(request, "core/agendar_atendimento.html", {
                "pacientes": pacientes
            })
        
        if not paciente_id or not data or not horario or not duracao:
            messages.error(request, "Preencha todos os campos.")
            return render(request, "core/agendar_atendimento.html", {
                "pacientes": pacientes,
            })
            
        inicio_novo = datetime.combine(data_obj, horario_obj)
        fim_novo = inicio_novo + timedelta(minutes=int(duracao))

        atendimentos_existentes = Atendimento.objects.filter(
            data=data_obj,
            status="agendado"
        ).filter(
            Q(terapeuta=terapeuta) | Q(paciente=paciente)
        )

        for atendimento in atendimentos_existentes:
            inicio_existente = datetime.combine(
                atendimento.data,
                atendimento.horario,
            )

            fim_existente = inicio_existente + timedelta(
                minutes=atendimento.duracao
            )

            if inicio_novo < fim_existente and fim_novo > inicio_existente:
                messages.error(request, "Já existe um atendimento nesse horário.")
                return render(request, "core/agendar_atendimento.html", {
                    "pacientes": pacientes
                })
                
        Atendimento.objects.create(
            terapeuta=terapeuta,
            paciente=paciente,
            data=data_obj,
            horario=horario_obj,
            duracao=int(duracao),
            status="agendado"
        )

        messages.success(request, "Atendimento agendado com sucesso!")
        return redirect("agenda")
    
    return render(request, "core/agendar_atendimento.html", {
        "pacientes": pacientes,
    })
    
@login_required(login_url="login")
def editar_atendimento(request, id):
    usuario = request.user
        
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem editar atendimentos.")
        return redirect("agenda")
        
    terapeuta = usuario.terapeuta
        
    atendimento = get_object_or_404(
        Atendimento,
        id=id,
        terapeuta=terapeuta,
    )

    paciente = atendimento.paciente
        
    if request.method == "POST":
        paciente_id = request.POST.get("paciente")
        data = request.POST.get("data")
        horario = request.POST.get("horario")
        duracao = request.POST.get("duracao")
            
        paciente = get_object_or_404(
            Paciente,
            id=paciente_id,
            vinculos__terapeuta=terapeuta,
            vinculos__ativo=True,
        )
            
        data_obj = parse_date(data)
        horario_obj = parse_time(horario)
            
        if data_obj is None or horario_obj is None:
            messages.error(request, "Informe uma data e um horário válidos.")
            return render(request, "core/editar_atendimento.html", {
                "paciente": paciente
            })
                
        if not duracao.isdigit() or int(duracao) <= 0:
            messages.error(request, "Informe uma duração válida.")
            return render(request, "core/editar_atendimento.html", {
                "paciente": paciente
            })
            
        if not data or not horario or not duracao:
            messages.error(request, "Preencha todos os campos.")
            return render(request, "core/editar_atendimento.html", {
                "paciente": paciente,
            })
                
        inicio_novo = datetime.combine(data_obj, horario_obj)
        fim_novo = inicio_novo + timedelta(minutes=int(duracao))
    
        atendimentos_existentes = Atendimento.objects.filter(
            data=data_obj,
            status="agendado"
        ).filter(
            Q(terapeuta=terapeuta) | Q(paciente=paciente)
        ).exclude(id=id)
    
        for atendimento in atendimentos_existentes:
            inicio_existente = datetime.combine(
                atendimento.data,
                atendimento.horario,
            )
    
            fim_existente = inicio_existente + timedelta(
                minutes=atendimento.duracao
            )
    
            if inicio_novo < fim_existente and fim_novo > inicio_existente:
                messages.error(request, "Já existe um atendimento nesse horário.")
                return render(request, "core/editar_atendimento.html", {
                    "paciente": paciente
                })
                
        atendimento = get_object_or_404(
            Atendimento,
            id=id,
            terapeuta=usuario.terapeuta,
        )
            
        atendimento.terapeuta = terapeuta
        atendimento.paciente = paciente
        atendimento.data = data_obj
        atendimento.horario = horario_obj
        atendimento.duracao = int(duracao)
        atendimento.status = "agendado"
            
        atendimento.save()
    
        messages.success(request, "Atendimento editado com sucesso!")
        return redirect("agenda")
        
    return render(request, "core/editar_atendimento.html", {
        "paciente": paciente,
    }) 
    
@login_required(login_url="login")
def realizado_atendimento(request, id):
    usuario = request.user
    
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem realizar atendimentos.")
        return redirect("agenda")
    
    if request.method == "POST":
        atendimento = get_object_or_404(
            Atendimento,
            id=id,
            terapeuta=usuario.terapeuta,
        )
            
        if atendimento.status == "realizado" or atendimento.status == "cancelado":
            messages.error(request, "Esse atendimento não pode ser realizado.")
            return redirect("agenda")
            
        atendimento.status = "realizado"
        atendimento.save()
            
        messages.success(request, "Atendimento realizado com sucesso.")
        return redirect("agenda")
    
    return redirect("agenda")
    
@login_required(login_url="login")
def cancelar_atendimento(request, id):
    usuario = request.user
    
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem cancelar atendimentos.")
        return redirect("agenda")
    
    if request.method == "POST":
        atendimento = get_object_or_404(
            Atendimento,
            id=id,
            terapeuta=usuario.terapeuta,
        )
            
        if atendimento.status == "cancelado" or atendimento.status == "realizado":
            messages.error(request, "Esse atendimento não pode ser cancelado.")
            return redirect("agenda")
            
        atendimento.status = "cancelado"
        atendimento.save()
            
        messages.success(request, "Atendimento cancelado com sucesso.")
        return redirect("agenda")
    
    return redirect("agenda")

    
@login_required(login_url="login")
def procurar(request):
    if not hasattr(request.user, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem pesquisar pacientes.")
        return redirect("inicio")
    
    if request.method == "GET":
        termo = request.GET.get("search").strip()
        
        if not termo:
            messages.error(request, "O campo de pesquisa não pode estar vazio.")
            return redirect("pacientes")
        
        pacientes = Paciente.objects.filter(
            Q(nome__icontains=termo) | 
            Q(email__icontains=termo) | 
            Q(telefone__icontains=termo),
            vinculos__terapeuta=request.user.terapeuta,
            vinculos__ativo=True
        ).distinct()
        
        if not pacientes.exists():
            messages.info(request, "Nenhum paciente encontrado com o termo pesquisado.")
        
        return render(request, "core/pacientes.html", {"pacientes": pacientes, "termo": termo})
    
    return redirect("pacientes")

@login_required(login_url="login")
def editar_paciente(request, id):
    paciente = get_object_or_404(
        Paciente,
        id=id,
        vinculos__terapeuta=request.user.terapeuta,
        vinculos__ativo=True,
    )
    
    usuario = User.objects.get(email=paciente.email)
    
    if not hasattr(request.user, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem editar pacientes.")
        return redirect("inicio")
    
    if request.method == "POST":
        paciente.nome = request.POST.get("nome").strip()
        paciente.idade = request.POST.get("idade")
        paciente.telefone = request.POST.get("telefone")
    
        dados = {
            "paciente": paciente,
            "nome": paciente.nome,
            "idade": paciente.idade,
            "telefone": paciente.telefone
        }
        
        if not paciente.nome or paciente.nome.isnumeric():
            messages.error(request, "O campo nome é obrigatório.")
            return render(request, "core/editar_paciente.html", dados)
        
        if not paciente.idade.isdigit() or int(paciente.idade) <= 0:
            messages.error(request, "O campo idade deve ser um número positivo.")
            return render(request, "core/editar_paciente.html", dados)
        
        paciente.save()
        usuario.first_name = paciente.nome
        usuario.save()
        
        return redirect("pacientes")
    
    return render(request, "core/editar_paciente.html", {"paciente": paciente})

@login_required(login_url="login")
def desvincular(request, id):
    paciente = get_object_or_404(
        Paciente,
        id=id,
        vinculos__terapeuta=request.user.terapeuta,
        vinculos__ativo=True
    )
    
    if not hasattr(request.user, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem deletar pacientes.")
        return redirect("inicio")
    
    vinculo = get_object_or_404(
        Vinculo,
        paciente_id=id,
        terapeuta=request.user.terapeuta,
        ativo=True
    )
    
    if request.method == "POST":
        vinculo.ativo=False
        vinculo.encerrado_em=timezone.now()
        vinculo.save()
        return redirect("pacientes")
    
    return render(request, "core/confirmar_desvinculo.html", {"paciente": paciente})

@login_required(login_url="login")
def cadastrar_paciente(request):
    if not hasattr(request.user, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem cadastrar pacientes.")
        return redirect("inicio")
    
    if request.method == "POST":
        nome = request.POST.get("nome").strip()
        idade = request.POST.get("idade")
        email = request.POST.get("email")
        telefone = request.POST.get("telefone")
        
        dados = {
            "nome": nome,
            "idade": idade,
            "email": email,
            "telefone": telefone
        }
        
        if not nome or nome.isnumeric():
            messages.error(request, "O campo nome é obrigatório.")
            return render(request, "core/cadastrar_paciente.html", dados)
        
        if not idade.isdigit() or int(idade) <= 0:
            messages.error(request, "O campo idade deve ser um número positivo.")
            return render(request, "core/cadastrar_paciente.html", dados)
        
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "O campo email deve ser um endereço de email válido.")
            return render(request, "core/cadastrar_paciente.html", dados)
        
        terapeuta = request.user.terapeuta
        
        with transaction.atomic():
            paciente = Paciente.objects.create(
                nome=nome,
                idade=int(idade),
                email=email,
                telefone=telefone,
            )
            
            vinculo = Vinculo.objects.create(
                terapeuta=terapeuta,
                paciente=paciente,
            )
        
        return redirect("pacientes")
    
    return render(request, "core/cadastrar_paciente.html")

@login_required(login_url="login")
def atividades(request):
    usuario = request.user
    
    if hasattr(usuario, "terapeuta"):
        terapeuta = usuario.terapeuta
        tipo = "terapeuta"
        
        atividades = Atividade.objects.filter(
            terapeuta=terapeuta,
            paciente__vinculos__terapeuta=terapeuta,
            paciente__vinculos__ativo=True,
        ).exclude(status="concluída")
        
    elif hasattr(usuario, "paciente"):
        paciente = usuario.paciente
        tipo = "paciente"
        
        atividades = Atividade.objects.filter(
            paciente=paciente,
            terapeuta__vinculos__paciente=paciente,
            terapeuta__vinculos__ativo=True,
        ).exclude(status="concluída")
        
    else:
        atividades = Atividade.objects.none()
        tipo = "admin"
        
    return render(request, "core/atividades.html", {
        "atividades": atividades,
        "tipo": tipo,
    })
    
@login_required(login_url="login")
def cadastrar_atividade(request):
    usuario = request.user

    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem criar atividades.")
        return redirect("inicio")

    terapeuta = usuario.terapeuta

    pacientes = Paciente.objects.filter(
        vinculos__terapeuta=terapeuta,
        vinculos__ativo=True,
    )

    if request.method == "POST":
        paciente_id = request.POST.get("paciente")
        titulo = request.POST.get("titulo", "").strip()
        descricao = request.POST.get("descricao", "").strip()
        prazo = request.POST.get("prazo", "").strip()
        print("PRAZO RECEBIDO:", repr(prazo))

        dados = {
            "paciente": paciente_id,
            "titulo": titulo,
            "descricao": descricao,
            "prazo": prazo,
            "pacientes": pacientes,
        }

        if not paciente_id or not titulo or not descricao:
            messages.error(request, "Preencha todos os campos.")
            return render(request, "core/cadastrar_atividade.html", dados)

        paciente_obj = get_object_or_404(
            Paciente,
            id=paciente_id,
            vinculos__terapeuta=terapeuta,
            vinculos__ativo=True,
        )

        if prazo:
            prazo_obj = parse_date(prazo)

            if prazo_obj is None:
                messages.error(request, "Informe uma data válida.")
                return render(request, "core/cadastrar_atividade.html", dados)
        else:
            prazo_obj = None

        Atividade.objects.create(
            terapeuta=terapeuta,
            paciente=paciente_obj,
            titulo=titulo,
            descricao=descricao,
            prazo=prazo_obj,
        )

        return redirect("atividades")

    return render(request, "core/cadastrar_atividade.html", {
        "pacientes": pacientes,
    })
    
@login_required(login_url="login")
def editar_atividade(request, id):
    usuario = request.user
    
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem editar atividades.")
        return redirect("inicio")

    terapeuta = usuario.terapeuta

    atividade = get_object_or_404(
        Atividade,
        id=id,
        terapeuta=terapeuta,
    )
    
    paciente = atividade.paciente

    if request.method == "POST":
        paciente_id = request.POST.get("paciente")
        titulo = request.POST.get("titulo", "").strip()
        descricao = request.POST.get("descricao", "").strip()
        prazo = request.POST.get("prazo", "").strip()
        print("PRAZO RECEBIDO:", repr(prazo))

        dados = {
            "paciente": paciente_id,
            "titulo": titulo,
            "descricao": descricao,
            "prazo": prazo,
        }

        if not titulo or not descricao:
            messages.error(request, "Preencha todos os campos.")
            return render(request, "core/editar_atividade.html", dados)

        paciente_obj = get_object_or_404(
            Paciente,
            id=paciente.id,
            vinculos__terapeuta=terapeuta,
            vinculos__ativo=True,
        )

        if prazo:
            prazo_obj = parse_date(prazo)

            if prazo_obj is None:
                messages.error(request, "Informe uma data válida.")
                return render(request, "core/editar_atividade.html", dados)
        else:
            prazo_obj = None
        
        atividade.terapeuta = terapeuta
        atividade.paciente = paciente_obj
        atividade.titulo = titulo
        atividade.descricao = descricao
        atividade.prazo = prazo_obj
        
        messages.success(request, "Atividade editada com sucesso!")
        atividade.save()

        return redirect("atividades")

    return render(request, "core/editar_atividade.html", {
        "paciente": paciente,
    })
    
@login_required(login_url="login")
def excluir_atividade(request, id):
    usuario = request.user
    
    atividade = get_object_or_404(
        Atividade,
        id=id,
        terapeuta=usuario.terapeuta,
    )
    
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem excluir uma atividade")
        return render(request, "core/atividades.html")
    
    if request.method == "POST":
        atividade.delete()
        messages.success(request, "Atividade excluida com sucesso!")
        return redirect("atividades")

    return render(request, "core/excluir_atividade.html")

@login_required(login_url="login")
def concluir_atividade(request, id):
    usuario = request.user
    
    if not hasattr(usuario, "paciente"):
        messages.error(request, "Apenas pacientes podem concluir uma atividade")
        return redirect("atividades")
    
    paciente = usuario.paciente
    
    if request.method == "POST":
        atividade = get_object_or_404(
            Atividade,
            id=id,
            paciente=paciente,
        )
        
        if atividade.status == "aguardando" or atividade.status == "concluída":
            messages.error(request, "Você não pode concluir esta atividade.")
            return redirect("atividades")
    
        atividade.status = "aguardando"
        atividade.data_conclusao = timezone.now()
        atividade.save()
        
    return redirect("atividades")

@login_required(login_url="login")
def aprovar_atividade(request, id):
    usuario = request.user
    
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem aprovar uma atividade")
        return redirect("atividades")
    
    terapeuta = usuario.terapeuta
    
    if request.method == "POST":
        atividade = get_object_or_404(
            Atividade,
            id=id,
            terapeuta=terapeuta,
        )
    
        atividade.status = "concluída"
        atividade.save()
        
    return redirect("atividades")

@login_required(login_url="login")
def recusar_atividade(request, id):
    usuario = request.user
    
    if not hasattr(usuario, "terapeuta"):
        messages.error(request, "Apenas terapeutas podem recusar uma atividade")
        return redirect("atividades")
    
    terapeuta = usuario.terapeuta
    
    if request.method == "POST":
        atividade = get_object_or_404(
            Atividade,
            id=id,
            terapeuta=terapeuta,
        )
    
        atividade.status = "recusada"
        atividade.save()
        
    return redirect("atividades")

@login_required(login_url="login")
def atividades_concluidas(request):
    usuario = request.user
    
    if hasattr(usuario, "terapeuta"):
        tipo = "terapeuta"
        
        atividades = Atividade.objects.filter(
            terapeuta=usuario.terapeuta,
            status="concluída",
            paciente__vinculos__terapeuta=usuario.terapeuta,
            paciente__vinculos__ativo=True,
        )
        
        return render(request, "core/atividades_concluidas.html", {
            "tipo": tipo,
            "atividades": atividades,
        })
        
    elif hasattr(usuario, "paciente"):
        tipo = "paciente"
        
        atividades = Atividade.objects.filter(
            paciente=usuario.paciente,
            status="concluída",
            terapeuta__vinculos__paciente=usuario.paciente,
            terapeuta__vinculos__ativo=True,
        )
        
        return render(request, "core/atividades_concluidas.html", {
            "tipo": tipo,
            "atividades": atividades,
        })
    
    return redirect("atividades_concluidas")