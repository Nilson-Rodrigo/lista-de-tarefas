# feito. — Estação de Tarefas

Projeto acadêmico de gerenciamento de tarefas, desenvolvido para Programação para Internet II. Este README descreve a lógica da aplicação, o contrato da API e a execução dos testes.

## Regras e operações

Cada tarefa contém identificador, título, descrição opcional, situação de conclusão e data de criação. O título é obrigatório, removendo espaços nas extremidades, e aceita até 120 caracteres. A descrição aceita até 1000 caracteres.

O sistema permite criar, listar, consultar por identificador, editar, concluir ou reabrir e excluir tarefas. A listagem da API oferece filtro por situação e paginação. Tarefas inexistentes retornam 404 e dados inválidos retornam 422.

## Organização

- `backend/app/controllers/tarefas.py`: endpoints HTTP, validação dos parâmetros e encaminhamento das operações.
- `backend/app/services/tarefa_service.py`: regras de negócio e operações de persistência.
- `backend/app/models.py`: modelo persistido com SQLAlchemy.
- `backend/app/schemas.py`: contratos e validação de entrada e saída com Pydantic.
- `backend/app/database.py`: configuração do banco e criação das sessões.
- `backend/tests/`: testes da API, do service e da integração com os arquivos estáticos.

Os controllers dependem do service; o service recebe a sessão de banco injetada. Isso mantém as regras de negócio separadas do transporte HTTP e da configuração da persistência.

## Contrato da API

| Método | Endpoint | Resultado |
|---|---|---|
| POST | `/tarefas/` | Cria tarefa (201) |
| GET | `/tarefas/` | Lista tarefas, com `concluida`, `offset` e `limite` opcionais (200) |
| GET | `/tarefas/{id}` | Consulta tarefa (200) |
| PUT | `/tarefas/{id}` | Atualiza os campos e a situação (200) |
| DELETE | `/tarefas/{id}` | Exclui tarefa (204) |

Swagger: `http://localhost:8000/docs`.

## Execução do backend

Requisitos: Python 3.12.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

Sem configuração adicional, o backend usa SQLite local. Para PostgreSQL, configure `DATABASE_URL` conforme `backend/.env.example`.

## Testes

```bash
cd backend
python -m pytest -v
```

O resultado mais recente nesta cópia: os dois testes isolados do service passaram. A suíte completa foi iniciada, mas ficou bloqueada no primeiro teste de integração neste ambiente; por isso, não há resultado aprovado para a suíte inteira.

## Persistência local do modo de demonstração

O service do modo local implementa o mesmo contrato de operações da API usando `localStorage` do navegador. Os dados permanecem no navegador e não são compartilhados com o banco do backend. A lógica do service local tem dois testes automatizados cobrindo CRUD, persistência entre instâncias e erros de validação.

Validação realizada nesta cópia: os dois testes do service local passaram e os builds frontend nos modos `api` e `local` passaram. A suíte completa do backend e o uso em dispositivo móvel ainda precisam ser validados em ambiente adequado.
