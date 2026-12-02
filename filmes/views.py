import json

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .models import Filme


def filme_para_dict(filme):
    """Converte uma instância de Filme em dicionário serializável para JSON."""
    return {
        "id": filme.id,
        "titulo": filme.titulo,
        "diretor": filme.diretor,
        "ano": filme.ano,
        "assistido": filme.assistido,
    }


def _ler_json(request):
    """Lê e valida o corpo JSON da requisição como dicionário."""
    try:
        dados = json.loads(request.body)
    except json.JSONDecodeError:
        return None, JsonResponse({"erro": "JSON inválido."}, status=400)

    if not isinstance(dados, dict):
        return None, JsonResponse({"erro": "JSON inválido."}, status=400)

    return dados, None


def _converter_ano(valor):
    """Converte o valor do ano para inteiro ou retorna None se inválido."""
    if isinstance(valor, bool):
        return None
    try:
        return int(valor)
    except (ValueError, TypeError):
        return None


# TODO(security): @csrf_exempt é exigido pela especificação didática da disciplina
# para permitir testes diretos sem token CSRF; em produção, usar autenticação por token e CSRF.
@csrf_exempt
def filmes(request):
    """Lista todos os filmes (GET) ou cadastra um novo filme (POST)."""
    if request.method == "GET":
        lista = [
            filme_para_dict(filme)
            for filme in Filme.objects.all().order_by("titulo")
        ]
        return JsonResponse({"filmes": lista})

    if request.method == "POST":
        dados, erro = _ler_json(request)
        if erro:
            return erro

        for campo in ["titulo", "diretor", "ano"]:
            valor = dados.get(campo)
            if not valor or (isinstance(valor, str) and not valor.strip()):
                return JsonResponse(
                    {"erro": f"O campo {campo} é obrigatório."}, status=400
                )

        ano = _converter_ano(dados["ano"])
        if ano is None or ano <= 0:
            return JsonResponse(
                {"erro": "O campo ano deve ser um número inteiro válido."},
                status=400,
            )

        assistido = dados.get("assistido", False)
        if not isinstance(assistido, bool):
            return JsonResponse(
                {"erro": "O campo assistido deve ser booleano."}, status=400
            )

        filme = Filme.objects.create(
            titulo=str(dados["titulo"]).strip(),
            diretor=str(dados["diretor"]).strip(),
            ano=ano,
            assistido=assistido,
        )
        return JsonResponse(filme_para_dict(filme), status=201)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


# TODO(security): @csrf_exempt é exigido pela especificação didática da disciplina
# para permitir testes diretos sem token CSRF; em produção, usar autenticação por token e CSRF.
@csrf_exempt
def filme_detalhe(request, id):
    """Busca (GET), altera (PUT) ou exclui (DELETE) um filme pelo id."""
    try:
        filme = Filme.objects.get(id=id)
    except Filme.DoesNotExist:
        return JsonResponse({"erro": "Filme não encontrado."}, status=404)

    if request.method == "GET":
        return JsonResponse(filme_para_dict(filme))

    if request.method == "PUT":
        dados, erro = _ler_json(request)
        if erro:
            return erro

        titulo = dados.get("titulo", filme.titulo)
        diretor = dados.get("diretor", filme.diretor)
        if not titulo or (isinstance(titulo, str) and not titulo.strip()):
            return JsonResponse(
                {"erro": "O campo titulo é obrigatório."}, status=400
            )
        if not diretor or (isinstance(diretor, str) and not diretor.strip()):
            return JsonResponse(
                {"erro": "O campo diretor é obrigatório."}, status=400
            )

        if "ano" in dados:
            ano = _converter_ano(dados["ano"])
            if ano is None or ano <= 0:
                return JsonResponse(
                    {"erro": "O campo ano deve ser um número inteiro válido."},
                    status=400,
                )
        else:
            ano = filme.ano

        assistido = dados.get("assistido", filme.assistido)
        if not isinstance(assistido, bool):
            return JsonResponse(
                {"erro": "O campo assistido deve ser booleano."}, status=400
            )

        filme.titulo = str(titulo).strip()
        filme.diretor = str(diretor).strip()
        filme.ano = ano
        filme.assistido = assistido
        filme.save()
        return JsonResponse(filme_para_dict(filme))

    if request.method == "DELETE":
        filme.delete()
        return HttpResponse(status=204)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


def pagina(request):
    """Renderiza a página principal que consome a API de filmes."""
    return render(request, "filmes/index.html")
