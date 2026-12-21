# Estação de Tarefas — API

Projeto acadêmico de gerenciamento de tarefas, desenvolvido para a disciplina de Programação para Internet II. A aplicação é construída com FastAPI e organiza as operações em controllers, services, modelos e schemas.

## Funcionalidades

- Criar, listar e consultar tarefas.
- Editar tarefas, marcar como concluídas ou reabri-las.
- Excluir tarefas.
- Filtrar a listagem pela situação de conclusão e paginar os resultados.

Cada tarefa contém identificador, título, descrição opcional, situação de conclusão e data de criação. O título é obrigatório, tem espaços externos removidos e aceita até 120 caracteres. A descrição aceita até 1000 caracteres.

## Organização do código

- `backend/app/controllers/tarefas.py`: endpoints HTTP e encaminhamento das operações.
- `backend/app/services/tarefa_service.py`: regras de negócio e operações de persistência.
- `backend/app/models.py`: modelo de tarefa com SQLAlchemy.
- `backend/app/schemas.py`: validação dos dados e contratos de entrada e saída.
- `backend/app/database.py`: configuração do banco e criação das sessões.
- `backend/tests/`: testes automatizados da API e do service.

O controller recebe e valida as requisições e delega as operações ao service. O service recebe a sessão do banco por injeção, mantendo as regras de negócio separadas do transporte HTTP.

## Endpoints

| Método | Endpoint | Descrição | Resposta de sucesso |
|---|---|---|---|
| POST | `/tarefas/` | Cria uma tarefa | 201 |
| GET | `/tarefas/` | Lista tarefas; aceita `concluida`, `offset` e `limite` | 200 |
| GET | `/tarefas/{tarefa_id}` | Consulta uma tarefa pelo identificador | 200 |
| PUT | `/tarefas/{tarefa_id}` | Atualiza uma tarefa, inclusive sua situação | 200 |
| DELETE | `/tarefas/{tarefa_id}` | Exclui uma tarefa | 204 |

Dados inválidos retornam `422`; identificadores sem tarefa correspondente retornam `404`.

## Executar localmente

Requisitos: Python 3.12.

No Linux, na pasta raiz do projeto:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

Por padrão, a API usa SQLite local. Para usar PostgreSQL, configure `DATABASE_URL` conforme `backend/.env.example` e inicie o banco definido em `backend/compose.yaml`.

## Documentação interativa

Com a API em execução, acesse o Swagger em [http://localhost:8000/docs](http://localhost:8000/docs). Nele é possível consultar os schemas, executar as requisições e verificar as respostas dos endpoints.

## Executar os testes

Com o ambiente virtual ativado, dentro da pasta `backend`:

```bash
python -m pytest -v
```
