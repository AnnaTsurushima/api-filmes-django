import json

from django.contrib import admin
from django.test import TestCase

from .models import Filme


class FilmeApiTests(TestCase):
    """Testes para a API e página web do catálogo de filmes."""

    def setUp(self):
        self.filme = Filme.objects.create(
            titulo="Cidade de Deus",
            diretor="Fernando Meirelles",
            ano=2002,
            assistido=False,
        )

    def test_str_retorna_titulo(self):
        self.assertEqual(str(self.filme), "Cidade de Deus")

    def test_model_registrado_no_admin(self):
        self.assertIn(Filme, admin.site._registry)

    def test_pagina_inicial(self):
        resposta = self.client.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Catálogo de Filmes")

    def test_listar_filmes(self):
        Filme.objects.create(
            titulo="A Viagem de Chihiro",
            diretor="Hayao Miyazaki",
            ano=2001,
            assistido=True,
        )
        resposta = self.client.get("/api/filmes/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertEqual(len(dados["filmes"]), 2)
        self.assertEqual(dados["filmes"][0]["titulo"], "A Viagem de Chihiro")

    def test_criar_filme_sucesso(self):
        resposta = self.client.post(
            "/api/filmes/",
            data=json.dumps({
                "titulo": "Parasita",
                "diretor": "Bong Joon-ho",
                "ano": 2019,
            }),
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 201)
        dados = resposta.json()
        self.assertEqual(dados["titulo"], "Parasita")
        self.assertFalse(dados["assistido"])

    def test_criar_filme_json_invalido(self):
        resposta = self.client.post(
            "/api/filmes/",
            data="{invalido",
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.json(), {"erro": "JSON inválido."})

    def test_criar_filme_campo_obrigatorio(self):
        resposta = self.client.post(
            "/api/filmes/",
            data=json.dumps({"titulo": "Matrix", "ano": 1999}),
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(
            resposta.json(), {"erro": "O campo diretor é obrigatório."}
        )

    def test_criar_filme_ano_invalido(self):
        resposta = self.client.post(
            "/api/filmes/",
            data=json.dumps({
                "titulo": "Matrix",
                "diretor": "Wachowski",
                "ano": "abc",
            }),
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_buscar_filme_por_id(self):
        resposta = self.client.get(f"/api/filmes/{self.filme.id}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["titulo"], "Cidade de Deus")

    def test_buscar_filme_inexistente(self):
        resposta = self.client.get("/api/filmes/999/")
        self.assertEqual(resposta.status_code, 404)
        self.assertEqual(resposta.json(), {"erro": "Filme não encontrado."})

    def test_atualizar_filme_parcial(self):
        resposta = self.client.put(
            f"/api/filmes/{self.filme.id}/",
            data=json.dumps({"assistido": True}),
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertTrue(dados["assistido"])
        self.assertEqual(dados["titulo"], "Cidade de Deus")

    def test_atualizar_filme_json_invalido_e_inexistente(self):
        resp_400 = self.client.put(
            f"/api/filmes/{self.filme.id}/",
            data="nao-json",
            content_type="application/json",
        )
        self.assertEqual(resp_400.status_code, 400)
        self.assertEqual(resp_400.json(), {"erro": "JSON inválido."})

        resp_404 = self.client.put(
            "/api/filmes/999/",
            data=json.dumps({"assistido": True}),
            content_type="application/json",
        )
        self.assertEqual(resp_404.status_code, 404)

    def test_excluir_filme(self):
        resposta = self.client.delete(f"/api/filmes/{self.filme.id}/")
        self.assertEqual(resposta.status_code, 204)
        self.assertEqual(resposta.content, b"")

        resp_404 = self.client.delete(f"/api/filmes/{self.filme.id}/")
        self.assertEqual(resp_404.status_code, 404)

    def test_metodos_nao_permitidos(self):
        resp_colecao = self.client.delete("/api/filmes/")
        self.assertEqual(resp_colecao.status_code, 405)
        self.assertEqual(
            resp_colecao.json(), {"erro": "Método não permitido."}
        )

        resp_item = self.client.post(f"/api/filmes/{self.filme.id}/")
        self.assertEqual(resp_item.status_code, 405)
        self.assertEqual(
            resp_item.json(), {"erro": "Método não permitido."}
        )
