from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("pacientes/", views.pacientes, name="pacientes"),
    path("pacientes/editar/<int:id>/", views.editar_paciente, name="editar_paciente"),
    path("pacientes/deletar/<int:id>/", views.deletar_paciente, name="deletar_paciente"),
    path("pacientes/cadastrar/", views.cadastrar, name="cadastrar"),
    path("pacientes/procurar/", views.procurar, name="procurar"),
]