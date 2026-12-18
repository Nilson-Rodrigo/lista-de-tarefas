# feito. — Lista de Tarefas

Aplicação web acadêmica de CRUD desenvolvida com **React + Vite** (frontend) e **FastAPI + SQLAlchemy + Pydantic** (backend). Disciplina: Programação para Internet II — IFPI.

A proposta é permitir que uma pessoa organize seus afazeres: cadastrar tarefas, consultar, editar, marcar como concluída/reabrir e excluir. A interface inclui busca, filtros e indicadores de progresso. Os registros são armazenados no banco de dados, não no navegador.

## Estrutura do projeto

```text
lista-de-tarefas/
├── backend/
│   ├── main.py             # Entrypoint Vercel
│   ├── app/
│   │   ├── main.py         # Aplicação e configurações
│   │   ├── database.py     # Conexão e sessões SQLAlchemy
│   │   ├── models.py       # Modelo persistente Tarefa
│   │   ├── schemas.py      # Validação de entradas e saídas
│   │   └── routers/
│   │       └── tarefas.py  # Endpoints do CRUD
│   ├── tests/
│   │   └── test_tarefas.py
│   ├── .env.example
│   ├── compose.yaml        # PostgreSQL local opcional
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx         # Interface e estado React
    │   ├── api.js          # Chamadas HTTP ao backend
    │   └── styles.css      # Interface responsiva
    ├── .env.example
    ├── package.json
    └── vercel.json
```

## Funcionalidades e endpoints

| Método | Endpoint | Finalidade | Sucesso |
|---|---|---|---|
| POST | /tarefas/ | Criar tarefa | 201 |
| GET | /tarefas/ | Listar; filtrar por `concluida`; paginar por `offset` e `limite` | 200 |
| GET | /tarefas/{id} | Consultar uma tarefa | 200 |
| PUT | /tarefas/{id} | Editar título, descrição e situação | 200 |
| DELETE | /tarefas/{id} | Excluir tarefa | 204 |

O schema limita o título a 120 caracteres não vazios e a descrição a 1.000 caracteres. O modelo tem ID, título, descrição opcional, estado de conclusão e data de criação. Para recursos inexistentes, a API retorna 404; para entradas inválidas, 422.

**Escopo:** CRUD de uma lista compartilhada, sem cadastro, autenticação ou isolamento entre usuários. É uma demonstração acadêmica. Se publicada, qualquer pessoa que tenha acesso à API poderá consultar e alterar as tarefas. Use dados fictícios; autenticação e autorização são necessárias antes de armazenar informações privadas ou disponibilizar listas pessoais.

## 1. Rodar localmente (rápido, sem Docker)

Requisitos: Python 3.12, Node.js 22.12+ ou 24 e npm. Abra a pasta do projeto no VS Code.

### Terminal 1 — Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

No Windows PowerShell, use `py -m venv .venv` e `.venv\Scripts\Activate.ps1`.

Sem arquivo `.env`, será usado automaticamente o arquivo SQLite `backend/tarefas.db`, persistente na máquina. A tabela é criada na inicialização.

- API: http://localhost:8000/
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Terminal 2 — Frontend

```bash
cd frontend
npm ci
npm run dev
```

Abra http://localhost:5173/. Mantenha o terminal do backend aberto. Caso use outra porta no backend, crie `frontend/.env` baseado em `.env.example` e altere `VITE_API_URL`. Reinicie o Vite.

## 2. Rodar localmente com PostgreSQL

Se quiser demonstrar PostgreSQL, instale Docker/Compose. A partir de `backend/`:

```bash
cp .env.example .env
docker compose up -d postgres
docker compose ps
```

A configuração do exemplo aponta para o PostgreSQL da máquina, na porta 5432. Se a porta estiver em uso por outro projeto, altere o mapeamento de porta no Compose e o endereço em `.env`. Não é necessário mudar o código. Aguarde o banco ficar saudável e execute o backend como no passo 1.

No Windows, copie o arquivo usando `Copy-Item .env.example .env`. O volume preserva os dados ao desligar com `docker compose down`; não utilize `down -v` se quiser preservá-los.

## 3. Testes

```bash
cd backend
python -m pytest -v
```

Os 15 casos foram executados com SQLite temporário, cobrindo operações do CRUD, filtro, paginação, 404, validação 422 e persistência após reinicialização.

```bash
cd ../frontend
npm ci
npm run build
```

A compilação da interface foi validada. Um teste de ponta a ponta no Chromium, com os dois serviços executando localmente e SQLite, confirmou criação, conclusão, edição, busca, exclusão e persistência após recarregar a página. O layout foi conferido em desktop (1440 px) e celular (390 px). O teste da API incluiu a configuração de CORS local.

A integração PostgreSQL remoto e a execução na Vercel dependem da configuração do ambiente e não foram validadas online.

## 4. Publicar na Vercel (dois projetos separados)

A Vercel suporta FastAPI e Vite. Use dois projetos Vercel vinculados ao mesmo repositório GitHub, com diretórios raiz diferentes.

### Publicar no GitHub

Na pasta raiz (que contém `backend/` e `frontend/`), crie um repositório vazio no GitHub e execute:

```bash
git init
git add .
git commit -m "feat: implementa CRUD de tarefas com FastAPI e React"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/lista-de-tarefas.git
git push -u origin main
```

Substitua SEU-USUARIO pelo seu login. O `.gitignore` evita versionar bancos SQLite, credenciais, dependências e artefatos gerados.

### Projeto 1 — backend

1. Crie um banco PostgreSQL hospedado, por exemplo no [Neon](https://console.neon.tech/). Obtenha a URL de conexão de um usuário com senha e permissão de criar tabelas. Prefira a URL indicada como pooled pelo provedor para funções serverless.
2. Abra [Vercel](https://vercel.com/dashboard) → **Add New → Project**. Importe seu repositório GitHub.
3. Nome sugerido: `lista-tarefas-api`. Escolha **Root Directory: backend** e preset **FastAPI** (ou detecção automática). O `main.py` exporta o objeto `app`.
4. Em Environment Variables, adicione `DATABASE_URL` com a URL real do PostgreSQL (com SSL conforme o provedor). Adicione `CORS_ORIGINS` inicialmente com `http://localhost:5173,http://127.0.0.1:5173`.
5. Faça Deploy. Acesse a URL gerada e acrescente `/docs`. A tabela será criada quando a aplicação iniciar. Se o PostgreSQL não estiver configurado, a API recusa SQLite no ambiente da Vercel para evitar perda de registros.

**Não use SQLite no deploy:** o sistema de arquivos da função não é armazenamento persistente. Não coloque a senha do banco no GitHub ou na configuração do frontend.

### Projeto 2 — frontend

1. Crie outro projeto na Vercel e importe o mesmo repositório.
2. Nome sugerido: `lista-tarefas-web`. Escolha **Root Directory: frontend**, preset **Vite**, instalação `npm ci`, build `npm run build` e saída `dist`.
3. Defina `VITE_API_URL` para a URL HTTPS do projeto backend, **sem** `/docs` ou `/tarefas`. Exemplo ilustrativo: `https://lista-tarefas-api.vercel.app`.
4. Faça Deploy. Copie o domínio HTTPS efetivamente gerado para o frontend.
5. No projeto backend, altere `CORS_ORIGINS` para a origem do frontend (por exemplo, `https://lista-tarefas-web.vercel.app`). Caso queira manter acesso local, adicione as origens localhost separadas por vírgula. Faça redeploy do backend para aplicar as variáveis.
6. Abra o frontend, crie uma tarefa e recarregue a página. Consulte no Swagger, edite, conclua e exclua. Se houver erro de conexão no frontend, confira as URLs, permissões de deploy e CORS.

As URLs acima são apenas exemplos: use os domínios que a Vercel realmente gerar. Se o projeto backend estiver protegido por Deployment Protection, configure o acesso conforme o plano da sua conta, pois o navegador precisa alcançar a API.

Documentação oficial: [FastAPI na Vercel](https://vercel.com/docs/frameworks/backend/fastapi), [Vite na Vercel](https://vercel.com/docs/frameworks/frontend/vite), [PostgreSQL na Vercel](https://vercel.com/docs/postgres).

## 5. Demonstrar ao professor

1. Criar uma tarefa pela interface.
2. Acessar o Swagger e executar GET /tarefas/ para demonstrar que a API persistiu o registro.
3. Alterar a tarefa e marcar como concluída no frontend.
4. Consultar e filtrar as tarefas.
5. Excluir a tarefa e confirmar que o GET pelo ID retorna 404.
6. Enviar um título vazio no POST pelo Swagger para demonstrar erro 422.
7. Mostrar os arquivos `models.py`, `schemas.py`, `routers/tarefas.py`, o resultado dos testes e as duas aplicações na Vercel.

## Decisões de implementação

Separação do frontend e backend dá independência de execução e publicação. A API usa SQLAlchemy síncrono e cria o esquema inicial automaticamente com `create_all`, adequado a este CRUD pequeno. Em um sistema que evolua o schema, use migrações Alembic. O CORS restringe as origens reconhecidas pelo navegador, mas não substitui autenticação nem autorização.
