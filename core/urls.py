from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("pacientes/", views.pacientes, name="pacientes"),
    path("pacientes/editar/<int:id>/", views.editar_paciente, name="editar_paciente"),
    path("pacientes/desvincular/<int:id>/", views.desvincular, name="desvincular"),
    path("cadastrar/paciente", views.cadastrar_paciente, name="cadastrar_paciente"),
    path("pacientes/procurar/", views.procurar, name="procurar"),
    path("cadastro/terapeuta/", views.cadastrar_terapeuta, name="cadastrar_terapeuta"),
    path("login/", views.entrar, name="login"),
    path("sair/", views.sair, name="sair"),
    path("conta/", views.escolher_cadastro, name="escolher_cadastro"),
    path("cadastro/paciente", views.cadastro_paciente, name="cadastro"),
    path("agenda/", views.agenda, name="agenda"),
    path("agendar/atendimento", views.agendar_atendimento, name="agendar_atendimento"),
    path("cancelar/atendimento/<int:id>", views.cancelar_atendimento, name="cancelar_atendimento"),
    path("editar/atendimento/<int:id>", views.editar_atendimento, name="editar_atendimento"),
    path("realizado/atendimento/<int:id>", views.realizado_atendimento, name="atendimento_realizado"),
    path("atividades/", views.atividades, name="atividades"),
    path("cadastrar/atividade/", views.cadastrar_atividade, name="cadastrar_atividade"),
    path("editar/atividade/<int:id>", views.editar_atividade, name="editar_atividade"),
    path("excluir/atividade/<int:id>", views.excluir_atividade, name="excluir_atividade"),
    path("concluir/atividade/<int:id>", views.concluir_atividade, name="concluir_atividade"),
    path("aprovar/atividade/<int:id>", views.aprovar_atividade, name="aprovar_atividade"),
    path("recusar/atividade/<int:id>", views.recusar_atividade, name="recusar_atividade"),
    path("atividades/concluídas", views.atividades_concluidas, name="atividades_concluidas"),
]