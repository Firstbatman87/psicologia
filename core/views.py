from django.shortcuts import render


def inicio(request):
    return render(request, "core/inicio.html", {"usuario": 'paciente', "nome": 'João da Silva'})