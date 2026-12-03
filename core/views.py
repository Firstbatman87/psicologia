from django.shortcuts import render


def inicio(request):
    return render(request, "core/inicio.html", {'nome': ''})

def pacientes(request):
    pacientes = [
        {"nome": "Sidney", "idade": 15},
        {"nome": "Maria", "idade": 30},
        {"nome": "João", "idade": 20},
    ]
    
    return render(request, "core/pacientes.html", {'pacientes': pacientes})