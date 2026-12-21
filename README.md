# Estação de Tarefas — API 3.0

Projeto acadêmico de gerenciamento de tarefas — Programação para Internet II, IFPI. Evolução da API original de Lista de Tarefas com arquitetura em camadas, autenticação, autorização, persistência e testes.

O backend funciona localmente e pode ser demonstrado pelo Swagger, sem depender de Guara Cloud, Vercel, GitHub Pages ou frontend React. O SQLite é o banco padrão para uma demonstração rápida; PostgreSQL 16 também está previsto.

## Funcionalidades

- Cadastro de conta, consulta, alteração de e-mail/senha e exclusão da própria conta.
- Login com e-mail e senha; hash Argon2id, token JWT assinado e sessões revogáveis.
- CRUD completo: criar, listar, consultar, editar, concluir, reabrir e excluir tarefas.
- Cada usuário enxerga e modifica apenas as próprias tarefas.
- Tags por tarefa, filtros de título, status, tag e período, ordenação e paginação.
- Persistência assíncrona com SQLAlchemy; migrações versionadas com Alembic.
- Schemas Pydantic, documentação OpenAPI e testes de integração com pytest.
- CI com testes em SQLite e PostgreSQL 16.

## Arquitetura

```text
Cliente HTTP / Swagger
        |
        v
routers/        contrato HTTP, schemas, status e dependências
        |
        v
controllers/    coordenação dos casos de uso
        |
        v
services/       regras de negócio, autorização e persistência
        |
        v
models.py       entidades SQLAlchemy
        |
        v
SQLite / PostgreSQL
```

```text
lista-de-tarefas/
├── .github/workflows/ci.yml
├── backend/
│   ├── app/
│   │   ├── routers/             # Rotas HTTP
│   │   ├── controllers/         # Orquestração das operações
│   │   ├── services/            # Regras de negócio
│   │   ├── auth.py              # Dependência para autenticar
│   │   ├── security.py          # Senhas e JWT
│   │   ├── database.py          # Configuração e sessões async
│   │   ├── models.py            # Entidades do banco
│   │   ├── schemas.py           # Contratos Pydantic
│   │   └── main.py              # Composição do FastAPI
│   ├── migrations/              # Migrações Alembic
│   ├── scripts/                 # Atribuição administrativa de tarefas antigas
│   ├── tests/
│   ├── compose.yaml             # PostgreSQL 16 local opcional
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── pyproject.toml           # Taskipy e Ruff
└── README.md
```

Os routers recebem requisições, o controller prepara os casos de uso e os services executam as regras. As operações de tarefas sempre recebem o identificador do usuário autenticado, não um proprietário escolhido pelo cliente. Os models representam tabelas; os schemas validam requisições e serializam respostas. As sessões do SQLAlchemy são criadas por requisição.

### Banco de dados

| Tabela | Função |
|---|---|
| `usuarios` | Conta e hash de senha |
| `sessoes` | Sessões revogáveis vinculadas aos usuários |
| `tarefas` | Identificador, proprietário, título, descrição, conclusão e datas |
| `tarefa_tags` | Tags e ordem associadas à tarefa |

Usuário 1:N tarefas e 1:N sessões; tarefa 1:N tags. As tags têm unicidade por tarefa. Os identificadores inteiros das tarefas antigas foram preservados.

## 1. Executar localmente (SQLite)

Requisitos: Git e Python 3.12. No Linux, a partir da raiz do projeto:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Se já houver um arquivo `.env`, mantenha-o e confira se aponta para o banco correto. Faça backup do banco existente antes da migração. Para uma instalação nova, crie `.env` com segredo aleatório (não publique esse arquivo):

```bash
python - <<'PY'
from pathlib import Path
import secrets

p = Path(".env")
if not p.exists():
    p.write_text(Path(".env.example").read_text().replace(
        "JWT_SECRET=\n", "JWT_SECRET=" + secrets.token_hex(32) + "\n"
    ))
    print(".env criado.")
else:
    print(".env já existe. Revise DATABASE_URL e JWT_SECRET sem compartilhar os valores.")
PY
```

Se a chave estiver ausente no seu `.env` existente, gere um valor com `python -c "import secrets; print(secrets.token_hex(32))"` e configure a variável `JWT_SECRET` localmente.

```bash
alembic upgrade head
task run
```

Abra **http://localhost:8000/docs** para demonstrar o sistema. Para encerrar o servidor, pressione Ctrl+C. O banco padrão é `backend/tarefas.db`, persistente entre execuções.

Alternativa ao Taskipy: `python -m uvicorn app.main:app --reload --port 8000`.

## 2. PostgreSQL local (opcional)

O SQLite basta para executar a API, mas o PostgreSQL é indicado quando a disciplina exige esse SGBD. É necessário Docker com Compose ou uma instalação de PostgreSQL acessível.

Dentro de `backend`:

```bash
docker compose up -d postgres
docker compose ps
```

No `.env`, altere **apenas** `DATABASE_URL` para o endereço do banco de desenvolvimento definido em `compose.yaml`:

```dotenv
DATABASE_URL=postgresql+psycopg://tarefas:tarefas_local@127.0.0.1:5432/tarefas
```

Essa senha pertence exclusivamente ao ambiente local de exemplo. Se a porta 5432 estiver ocupada, ajuste o mapeamento do Compose e a URL. Em seguida, com a venv ativa:

```bash
alembic upgrade head
task run
```

Não use `docker compose down -v` se deseja conservar os dados. A troca da URL seleciona outro banco: não transfere automaticamente registros do SQLite para PostgreSQL.

## 3. Apresentar pelo Swagger

1. Em `POST /usuarios/`, crie uma conta de demonstração:
   ```json
   {"email":"aluno@example.com","senha":"senha-demo-12345"}
   ```
2. Clique em **Authorize** e preencha username com o e-mail e password com a senha da conta. Deixe client_id e client_secret vazios.
3. Em `POST /tarefas/`, crie uma tarefa:
   ```json
   {"titulo":"Estudar FastAPI","descricao":"Revisar controllers e services","concluida":false,"tags":["estudo","ifpi"]}
   ```
4. Liste pelo GET. Copie o ID retornado. Em `PUT /tarefas/{tarefa_id}`, envie o título, descrição, tags e `"concluida":true`.
5. Experimente os filtros na listagem e a exclusão com DELETE (204).
6. Use outra conta de demonstração para mostrar que a primeira tarefa não aparece para ela (consulta por ID retorna 404).
7. Mostre um erro 422 com título vazio, e um erro 401 sem autenticação ou após logout.

O botão Authorize envia credenciais para `/auth/token`; o Swagger transmite o JWT no cabeçalho `Authorization: Bearer <token>`.

## Endpoints

| Método | Rota | Finalidade | Sucesso |
|---|---|---|---|
| GET | `/` | Informações da API | 200 |
| GET | `/healthz` | Estado do servidor | 200 |
| POST | `/usuarios/` | Cadastro público | 201 |
| POST | `/auth/token` | Login (formulário OAuth2) | 200 |
| POST | `/auth/refresh_token` | Renova o token ainda válido | 200 |
| POST | `/auth/logout` | Encerra a sessão | 204 |
| GET | `/usuarios/me` | Consultar própria conta | 200 |
| PUT | `/usuarios/me` | Alterar e-mail e/ou senha | 200 |
| DELETE | `/usuarios/me` | Excluir própria conta e suas tarefas | 204 |
| POST | `/tarefas/` | Criar tarefa | 201 |
| GET | `/tarefas/` | Listar e filtrar tarefas | 200 |
| GET | `/tarefas/{tarefa_id}` | Consultar tarefa | 200 |
| PUT | `/tarefas/{tarefa_id}` | Substituir dados da tarefa | 200 |
| DELETE | `/tarefas/{tarefa_id}` | Excluir tarefa | 204 |

Exceto a raiz, healthz, cadastro e login, as operações da API exigem token. Alterar conta exige `senha_atual`; excluir conta exige JSON com `senha`. Alterar e-mail ou senha revoga todas as sessões da conta; faça novo login. PUT de tarefa representa atualização completa: preserve os campos e tags que desejar manter.

### Filtros de tarefas

| Parâmetro | Valores |
|---|---|
| `concluida` | true / false |
| `titulo` | Trecho do título |
| `tag` | Nome exato da tag (normalizada em minúsculas) |
| `data_inicio`, `data_fim` | YYYY-MM-DD, intervalo inclusivo em UTC |
| `ordenar_por` | id, titulo, criada_em, atualizada_em |
| `ordem` | asc / desc |
| `offset` | 0 até 1.000.000 |
| `limite` | 1 a 100, padrão 50 |

Exemplo: `GET /tarefas/?concluida=false&tag=estudo&ordenar_por=titulo&ordem=asc&limite=10`.

Títulos aceitam 1 a 120 caracteres; descrições até 1000; até 20 tags de 50 caracteres. Requisições inválidas: 422; credenciais inválidas: 401; tarefa inexistente ou alheia: 404; e-mail em uso: 409.

## Autenticação e autorização

Senhas são armazenadas apenas como hashes Argon2id. O JWT usa HS256 e contém ID do usuário e referências da sessão, sem senha. A API valida assinatura, expiração, emissor, audiência e a sessão persistida. O acesso expira por padrão em 30 minutos; a sessão tem limite absoluto de 8 horas. A renovação exige um token ainda válido e invalida o anterior; depois de expirar, é necessário entrar novamente. Não há emissão de refresh token de longa duração.

O projeto é acadêmico e local. Não inclui recuperação de senha, verificação de e-mail, login social, proteção distribuída contra tentativas de login ou infraestrutura HTTPS de produção.

## Testes automatizados

Na pasta `backend`, ambiente virtual ativado:

```bash
task lint
task test
```

Ou diretamente:

```bash
python -m pytest -v --cov=app --cov-report=term-missing --cov-fail-under=80
```

Testes verificam CRUD, erros HTTP, filtros, persistência, validação, isolamento, conta, autenticação e migrações. Cada teste usa um banco de teste independente, não sua lista real.

Para executar também no PostgreSQL usando Testcontainers (Docker disponível):

```bash
python -m pip install -r requirements-postgres-test.txt
TEST_POSTGRES=1 task test
```

Ou use uma instância **dedicada a testes**, configurando `TEST_DATABASE_URL` junto com `TEST_POSTGRES=1`. Os testes criam e removem schemas descartáveis. Nunca forneça a URL de produção. O workflow GitHub Actions provisiona um PostgreSQL 16 próprio. O teste específico de migração legada usa SQLite em ambos os jobs.

## Migração de um banco da versão anterior

Antes de iniciar, pare a API antiga e faça backup da base (arquivo SQLite ou dump PostgreSQL). A migração inicial reconhece a tabela de tarefas original com as cinco colunas esperadas. A segunda adiciona contas, sessões, tags, titularidade e data de atualização.

Registros anteriores sem proprietário permanecem no banco, com IDs e conteúdo preservados. Por segurança, não são exibidos na conta recém-criada nem atribuídos automaticamente.

Após cadastrar a conta correta, consulte o ID em `GET /usuarios/me`. Um administrador local pode vincular **somente** tarefas cujo proprietário legítimo seja conhecido. Exemplo com conta 1 e tarefas 5 e 6:

```bash
python -m scripts.atribuir_legado --usuario 1 --tarefas 5 6
# Confira os IDs e a titularidade antes de efetivar:
python -m scripts.atribuir_legado --usuario 1 --tarefas 5 6 --confirmar
```

A primeira execução apenas simula. A segunda verifica se todos os IDs ainda estão disponíveis e só então altera a titularidade. Por envolver dados persistidos, o downgrade automático é bloqueado; para voltar à versão antiga, restaure o backup em conjunto com o código anterior.

## Publicação e entrega

O repositório contém a API e os testes; não é obrigatório instalar ou publicar um frontend. O GitHub exibe os arquivos, e o professor pode clonar o projeto e executar localmente com os passos acima. Não compartilhe `.env`, chaves, bancos de dados reais ou senhas no GitHub.
