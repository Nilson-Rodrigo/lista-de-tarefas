# feito. — Estação de Tarefas

Aplicação acadêmica de gestão de tarefas com temática espacial, o copiloto **Jivas** e áudio ambiente sintetizado. Desenvolvida para Programação para Internet II.

O frontend React pode ser instalado no celular como PWA e publicado no GitHub Pages. A API FastAPI é um serviço separado, com persistência PostgreSQL em produção.

## Funcionalidades

- Criar, consultar, editar, concluir/reabrir e excluir tarefas.
- Busca, filtro de pendências/concluídas e indicadores de progresso.
- Jivas: avatar original, orientação contextual e atalhos para ações reais do CRUD. Não é um chatbot de IA nem depende de chave de API.
- Áudio ambiente espacial gerado pelo Web Audio API, opcional e ajustável. É uma interpretação artística, não uma gravação real de som no vácuo. O áudio não inicia sozinho e é interrompido quando a aba fica oculta.
- Design responsivo com nebulosa e buraco negro, ilustração original e tema escuro.
- PWA com ícones, manifesto, service worker e instalação pelo navegador. A interface pode abrir offline após uma visita bem-sucedida; consultar/salvar tarefas exige internet e uma API disponível. Não existe fila de sincronização offline.

## Arquitetura do projeto

```text
lista-de-tarefas/
├── .github/workflows/pages.yml     # CI/deploy do frontend
├── backend/
│   ├── main.py                     # Entrypoint Vercel
│   ├── app/
│   │   ├── main.py                 # App, CORS e tratamento de exceções
│   │   ├── database.py             # Conexões e sessões SQLAlchemy
│   │   ├── models.py               # Modelo Tarefa
│   │   ├── schemas.py              # Contratos Pydantic
│   │   ├── controllers/
│   │   │   └── tarefas.py          # Endpoints HTTP e injeção do service
│   │   └── services/
│   │       └── tarefa_service.py   # Regras e operações no banco
│   ├── tests/
│   │   ├── test_tarefas.py
│   │   └── test_tarefa_service.py
│   ├── compose.yaml                # PostgreSQL local opcional
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── components/
    │   │   ├── InstallApp.jsx
    │   │   └── SpaceSound.jsx
    │   ├── services/api.js
    │   ├── assets/jivas-space.webp
    │   ├── styles.css
    │   └── space.css
    ├── public/                     # Ícones instaláveis
    ├── vite.config.js              # PWA e base path configurável
    └── package.json
```

### Por que controllers e services?

O controller recebe a requisição, aplica a validação de entrada, injeta o service e devolve a resposta HTTP. O service contém as operações de negócio e persistência, sem importar FastAPI. O model SQLAlchemy descreve a tabela; os schemas Pydantic descrevem os dados recebidos e devolvidos. A sessão de banco é injetada no service, não criada dentro de cada operação. O projeto não usa repositories nem microsserviços, para manter o CRUD simples.

| Método | Endpoint | Sucesso |
|---|---|---|
| POST | /tarefas/ | 201 |
| GET | /tarefas/ | 200 |
| GET | /tarefas/{id} | 200 |
| PUT | /tarefas/{id} | 200 |
| DELETE | /tarefas/{id} | 204 |

O contrato REST anterior foi preservado. Título vazio retorna 422; tarefa inexistente retorna 404. PUT permite marcar como concluída/reaberta.

**Escopo acadêmico:** não há cadastro, autenticação ou listas individuais. Qualquer pessoa com acesso à API pode consultar e modificar as tarefas. Use exclusivamente dados fictícios em uma implantação pública. CORS não substitui autenticação.

## Execução local

Requisitos: Python 3.12, Node.js 22.12+ (24 recomendado), npm.

**Terminal 1 — Backend**:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

No PowerShell: `py -m venv .venv` e `.venv\Scripts\Activate.ps1`.

Sem `.env`, o backend usa SQLite persistente local (`tarefas.db`). Swagger: http://localhost:8000/docs.

Para PostgreSQL local, dentro de `backend`:

```bash
cp .env.example .env
docker compose up -d postgres
docker compose ps
```

Depois inicie o backend. Se a porta 5432 já estiver em uso, altere o mapeamento da porta e a URL em .env.

**Terminal 2 — Frontend**:

```bash
cd frontend
npm ci
npm run dev
```

Acesse http://localhost:5173. O backend deve permanecer em execução. Para alterar o domínio da API, copie `.env.example` para `.env` e ajuste `VITE_API_URL`. Teste a instalação PWA usando um build de produção, não o servidor Vite em desenvolvimento.

## Testes

```bash
cd backend
python -m pytest -v
```

O banco dos testes é temporário e isolado da base de desenvolvimento ou de produção. Os testes do service independem de requisições HTTP.

```bash
cd ../frontend
npm ci
npm run build
npm run preview
```

## GitHub Pages + Vercel — publicação

> GitHub Pages publica arquivos estáticos. Não executa FastAPI/Python ou PostgreSQL. Neste projeto, o frontend fica no GitHub Pages; o backend na Vercel; e o banco PostgreSQL em um provedor persistente (por exemplo, Neon).

### 1. Enviar a atualização ao GitHub

Repositório: https://github.com/Nilson-Rodrigo/lista-de-tarefas

Se ainda não houver código no repositório, abra a pasta raiz desta versão no VS Code e faça:

```bash
git init
git add .
git commit -m "feat: lista de tarefas espacial com Jivas e PWA"
git branch -M main
git remote add origin https://github.com/Nilson-Rodrigo/lista-de-tarefas.git
git push -u origin main
```

Se já enviou a primeira versão, mantenha a pasta `.git` da cópia local. Crie a branch `feat/jivas-pwa`, copie os arquivos novos (inclusive `.github`) e remova apenas a pasta obsoleta `backend/app/routers`, que foi substituída por `controllers`. Preserve `.env` e dados locais. Confira as alterações com `git status` e `git diff`, faça commit/push e abra um pull request para main. Não force push.

### 2. Criar banco persistente e implantar a API

1. Crie um banco PostgreSQL no [Neon](https://console.neon.tech/) e copie sua URL de conexão (preferencialmente pooled e com SSL).
2. No [Dashboard da Vercel](https://vercel.com/dashboard), crie um projeto importando o repositório. Escolha **Root Directory: backend** e preset FastAPI.
3. Cadastre duas variáveis no projeto backend, em Settings → Environment Variables:

   | Variável | Valor |
   |---|---|
   | DATABASE_URL | URL real e secreta do PostgreSQL |
   | CORS_ORIGINS | https://nilson-rodrigo.github.io |

   A origem é somente o domínio, sem o caminho /lista-de-tarefas/. Caso queira permitir o ambiente local, acrescente `,http://localhost:5173`. Não use `*` por conveniência. Nunca publique a senha no GitHub ou frontend.
4. Faça deploy e copie o domínio HTTPS real gerado para a API.
5. Abra o domínio seguido de `/docs` para verificar o Swagger. A tabela de tarefas é criada no startup. A aplicação recusa SQLite no ambiente Vercel, para evitar perda de dados.

### 3. Configurar GitHub Pages

1. Abra o repositório no GitHub.
2. Em **Settings → Pages**, seção **Build and deployment**, selecione **GitHub Actions** em Source.
3. Em **Settings → Secrets and variables → Actions → Variables**, clique em **New repository variable** e defina:
   - Name: `VITE_API_URL`
   - Value: URL HTTPS real da API Vercel (sem /docs ou /tarefas/)
4. Abra a aba **Actions**, escolha o workflow **Publicar frontend no GitHub Pages**, clique em **Run workflow** na main.
5. Aguarde até o deploy ficar concluído. A URL esperada (se o nome e dono permanecerem os mesmos) é:

   https://nilson-rodrigo.github.io/lista-de-tarefas/

O workflow incluído instala as dependências, compila React com a base adequada ao nome do repositório e envia o conteúdo de frontend/dist ao GitHub Pages. Ele não envia o backend nem credenciais. A URL só funcionará depois de um deploy bem-sucedido e da configuração da API.

Se o build falhar ou mostrar erro de conexão, revise a variável VITE_API_URL, a disponibilidade do backend Vercel, os logs e a configuração CORS. Alterar uma variável de build exige novo build/deploy. Não é preciso hospedar o frontend na Vercel quando o GitHub Pages é utilizado.

## Instalar no celular

Depois de publicar por HTTPS e abrir o site, utilize o botão **Instalar aplicativo** na interface. No Android, também pode usar Chrome → menu ⋮ → Instalar app (ou Adicionar à tela inicial). No iPhone, use Safari → Compartilhar → Adicionar à Tela de Início (e marque a opção de abrir como aplicativo, se aparecer).

O aplicativo é uma PWA, não um APK nativo nem um app da Play Store. A instalação adiciona um ícone à tela inicial e permite abrir a interface em modo independente. O CRUD precisa de conexão com a API.

## Fontes

- [GitHub Pages — configurar GitHub Actions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Vite — deploy estático](https://vite.dev/guide/static-deploy)
- [Vercel — FastAPI](https://vercel.com/docs/frameworks/backend/fastapi)
- [MDN — instalação PWA](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Installing)

## Validação desta versão

- Backend: 17 testes automatizados aprovados em SQLite temporário, incluindo testes diretos do service e testes de API.
- Frontend: build de produção bem-sucedido com base /lista-de-tarefas/; manifesto e service worker gerados.
- Teste manual automatizado no navegador Chromium: CRUD completo com API real local, busca, filtro, orientações Jivas, som ativado/desativado, layout móvel de 390 px, service worker ativo e abertura do shell offline.
- PostgreSQL remoto, GitHub Pages e Vercel deverão ser configurados e validados na conta da equipe.
