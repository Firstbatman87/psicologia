from django.shortcuts import render


def inicio(request):
    return render(request, "core/inicio.html", {"pessoas": [
        "Maria", "Pedro", "Allana",
    ]})