# API de Filmes

Projeto web simples desenvolvido com Django, contendo uma API para gerenciamento de um catálogo de filmes e uma página HTML/CSS/JavaScript que consome essa API com `fetch`.

## Como rodar

1. Clone o repositório e entre na pasta do projeto.
2. Crie e ative o ambiente virtual:

   **Windows (CMD / PowerShell):**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

   **Linux / macOS:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Aplique as migrações (opcional caso já use o banco incluído):
   ```bash
   python manage.py migrate
   ```

5. Inicie o servidor de desenvolvimento:
   ```bash
   python manage.py runserver
   ```

6. Acesse no navegador:
   - Página web: http://127.0.0.1:8000/
   - Painel administrativo: http://127.0.0.1:8000/admin/

> **Observação:** Os registros iniciais de teste já estão salvos no arquivo `db.sqlite3` incluído neste repositório.

## Admin

- **Usuário:** `admin`
- **Senha:** `admin123`

## Rotas da API

| Método | URL | Descrição | Respostas |
|--------|---------------------|--------------------------|---------------|
| GET | `/api/filmes/` | Lista todos os filmes | `200` |
| POST | `/api/filmes/` | Cadastra um filme | `201, 400` |
| GET | `/api/filmes/<id>/` | Busca um filme pelo id | `200, 404` |
| PUT | `/api/filmes/<id>/` | Altera um filme | `200, 400, 404` |
| DELETE | `/api/filmes/<id>/` | Exclui um filme | `204, 404` |
