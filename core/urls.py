from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("pacientes/", views.pacientes, name="pacientes"),
    path("pacientes/editar/<int:id>/", views.editar_paciente, name="editar_paciente"),
]