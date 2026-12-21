# feito. — Estação de Tarefas

Aplicação acadêmica de gestão de tarefas com temática espacial, o copiloto **Jivas** e áudio ambiente sintetizado. Desenvolvida para Programação para Internet II.

O frontend React pode ser instalado no celular como PWA. Para a Guara Cloud, um container serve React e FastAPI no mesmo domínio, com PostgreSQL em um serviço separado.

## Funcionalidades

- Criar, consultar, editar, concluir/reabrir e excluir tarefas.
- Busca, filtro de pendências/concluídas e indicadores de progresso.
- Jivas: avatar original, orientação contextual e atalhos para ações reais do CRUD. Não é um chatbot de IA nem depende de chave de API.
- Áudio ambiente espacial gerado pelo Web Audio API, opcional e ajustável. É uma interpretação artística, não uma gravação real de som no vácuo. O áudio não inicia sozinho e é interrompido quando a aba fica oculta.
- Design responsivo com nebulosa e buraco negro, ilustração original e tema escuro.
- PWA com ícones, manifesto, service worker e instalação pelo navegador. No modo `local`, o CRUD funciona sem internet após o carregamento e os dados ficam no armazenamento do navegador. No modo `api`, as tarefas são enviadas ao backend FastAPI e exigem conectividade.

## Arquitetura do projeto

```text
lista-de-tarefas/
├── Dockerfile                     # Build integrado de React + FastAPI
├── .dockerignore
├── .github/workflows/pages.yml     # Deploy alternativo manual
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

**Terminal 2 — Frontend (modo API)**:

```bash
cd frontend
npm ci
npm run dev
```

Acesse http://localhost:5173. O backend deve permanecer em execução. Para alterar o domínio da API, copie `.env.example` para `.env` e ajuste `VITE_API_URL`. Para usar armazenamento local, execute `VITE_DATA_MODE=local npm run dev` (PowerShell: `$env:VITE_DATA_MODE="local"; npm run dev`). O modo padrão é `api`; escolha `local` para demonstração independente do backend.

## Testes

```bash
cd backend
python -m pytest -v
```

O banco dos testes é temporário e isolado da base de desenvolvimento ou de produção. Os testes do service independem de requisições HTTP.

```bash
cd ../frontend
npm ci
npm test
VITE_DATA_MODE=api npm run build
VITE_DATA_MODE=local VITE_BASE_PATH=/lista-de-tarefas/ npm run build
npm run preview
```

Resultados desta entrega: testes do service local **2 aprovados**; builds de produção nos modos `api` e `local` **aprovados**, ambos com manifesto e service worker. A execução da suíte FastAPI foi tentada, mas o primeiro teste de integração ficou bloqueado sem avançar neste ambiente; os testes unitários do service passaram (2). Rode `cd backend && ./.venv/bin/pytest -v` ou instale `requirements-dev.txt` para repetir em um ambiente Python funcional.

## Publicação principal — Guara Cloud

O Dockerfile multi-stage, na raiz, compila o frontend com URLs relativas (mesmo domínio), instala as dependências Python e copia os arquivos compilados para `backend/frontend_dist` no ambiente local equivalente (no container: `/app/frontend_dist`). A aplicação serve tanto a PWA em `/` quanto a API em `/tarefas/` e a documentação em `/docs`. A rota `/healthz` verifica se a aplicação está respondendo após o startup; não executa uma consulta nova a cada chamada.

1. Crie o projeto `lista-de-tarefas` no painel da Guara Cloud.
2. Adicione PostgreSQL pelo catálogo (versão 16, nome do serviço `postgres`, banco `tarefas`, armazenamento inicial de 1 GiB para teste). Aguarde o estado saudável.
3. Crie um Serviço Personalizado do tipo Web chamado `web`, selecione GitHub (Dockerfile), o repositório, branch `main`, diretório raiz `/`. A porta do container e do serviço deve ser 3000.
4. Em Variáveis, defina `DATABASE_URL` com a string **privada** do PostgreSQL criado no mesmo projeto. Não substitua a senha por um valor fictício nem marque Build. O container requer PostgreSQL e falha se a configuração estiver ausente.
5. Faça o deploy e teste o endereço HTTPS público, `/healthz` e `/docs`. Não é necessário configurar CORS para o acesso de mesma origem.
6. No celular, abra o endereço HTTPS público e instale a PWA pelo navegador.

Se preferir reaproveitar o Neon, também pode usar sua string de conexão PostgreSQL no serviço web da Guara, sem criar um novo banco. Para concentrar tudo na Guara, use o PostgreSQL privado do projeto.

Para verificar o container localmente, com Docker disponível:

```bash
docker build -t feito-guara .
# Crie um arquivo .env privado fora da imagem com a DATABASE_URL real de um banco de teste acessível ao container.
docker run --rm -p 3000:3000 --env-file backend/.env feito-guara
```

A URL do PostgreSQL precisa ser acessível **de dentro** do container; localhost aponta para o próprio container. A base é persistente no serviço do banco, não no container web. Use apenas dados fictícios enquanto não houver autenticação.

## Demonstração — GitHub Pages

**Demonstração online:** [https://nilson-rodrigo.github.io/lista-de-tarefas/](https://nilson-rodrigo.github.io/lista-de-tarefas/). O modo demonstração armazena as tarefas no `localStorage` do navegador e não utiliza Guara Cloud, Vercel ou Neon. Os dados não são compartilhados entre dispositivos ou navegadores e podem ser apagados ao limpar os dados do site. O modo `api` usa o backend real e a URL configurada em `VITE_API_URL`.

Para publicar, configure **Settings → Pages → Build and deployment → Source: GitHub Actions**. O workflow `.github/workflows/pages.yml` compila com `VITE_DATA_MODE=local`, usa o base path `/lista-de-tarefas/` e publica os arquivos estáticos. Após o merge da branch `feat/demo-github-pages`, execute o workflow em Actions (ou habilite evento push para publicação automática). Nenhuma variável `VITE_API_URL` é necessária. A demonstração não inclui Swagger porque não executa o backend.

```bash
cd frontend
npm ci
VITE_DATA_MODE=local VITE_BASE_PATH=/lista-de-tarefas/ npm run build
```

Para usar a API real em outro deploy, configure `VITE_DATA_MODE=api` e `VITE_API_URL`. O Swagger fica em `${VITE_API_URL}/docs` (localmente: http://localhost:8000/docs).

## Instalar no celular

Depois de publicar por HTTPS e abrir o site, utilize o botão **Instalar aplicativo** na interface. No Android, também pode usar Chrome → menu ⋮ → Instalar app (ou Adicionar à tela inicial). No iPhone, use Safari → Compartilhar → Adicionar à Tela de Início (e marque a opção de abrir como aplicativo, se aparecer).

O aplicativo é uma PWA, não um APK nativo nem um app da Play Store. A instalação adiciona um ícone à tela inicial e permite abrir a interface em modo independente. No modo demonstração o CRUD funciona offline após o primeiro carregamento; no modo API depende de conexão com o backend.

## Fontes

- [GitHub Pages — configurar GitHub Actions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Vite — deploy estático](https://vite.dev/guide/static-deploy)
- [Vercel — FastAPI](https://vercel.com/docs/frameworks/backend/fastapi)
- [MDN — instalação PWA](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Installing)

## Validação desta versão

- Backend: a suíte total de 20 testes foi iniciada, mas travou no primeiro teste de integração neste ambiente; os 2 testes isolados do service passaram. Não há resultado efetivo de CRUD end-to-end nesta execução.
- Frontend: 2 testes do service LocalStorage passaram; builds `api` e `local` passaram; manifesto e service worker foram gerados. O modo de base `/lista-de-tarefas/` também compilou.
- Não foi possível validar visualmente em navegador real ou dispositivo móvel nesta sessão. A instalação PWA conserva os ativos existentes, mas compatibilidade e uso em aparelhos devem ser conferidos após publicação HTTPS.
