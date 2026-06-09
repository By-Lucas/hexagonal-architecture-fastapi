# hexagonal-fastapi-example

> API didática que demonstra, na prática, **Arquitetura Hexagonal (Ports & Adapters)** com
> **FastAPI**, **PostgreSQL** e **MongoDB**. O mesmo caso de uso roda contra qualquer um dos três
> provedores de persistência (Postgres, MongoDB ou memória) **sem alterar uma linha de regra de
> negócio** — basta trocar uma variável de ambiente.

Este projeto **não é um CRUD genérico**. Ele foi construído para ensinar: cada pasta tem um
propósito arquitetural claro, o domínio é Python puro e os comentários explicam *por que* cada
decisão foi tomada.

---

## Sumário

1. [O que é Arquitetura Hexagonal](#1-o-que-é-arquitetura-hexagonal)
2. [Analogia simples](#2-analogia-simples)
3. [Diagramas](#3-diagramas)
4. [Fluxo de criação de usuário](#4-fluxo-de-criação-de-usuário)
5. [Explicação por camada](#5-explicação-por-camada)
6. [Porta, adaptador e caso de uso](#6-porta-adaptador-e-caso-de-uso)
7. [Regra de domínio × aplicação × infraestrutura](#7-regra-de-domínio--aplicação--infraestrutura)
8. [O que NÃO é Arquitetura Hexagonal](#8-o-que-não-é-arquitetura-hexagonal)
9. [Hexagonal × microserviços × camadas](#9-hexagonal--microserviços--camadas)
10. [Quando usar e quando é exagero](#10-quando-usar-e-quando-é-exagero)
11. [Benefícios e desvantagens](#11-benefícios-e-desvantagens)
12. [Como trocar PostgreSQL por MongoDB](#12-como-trocar-postgresql-por-mongodb)
13. [Teste sem banco](#13-teste-sem-banco)
14. [Estrutura de pastas](#14-estrutura-de-pastas)
15. [Como executar](#15-como-executar)
16. [Swagger / OpenAPI](#16-swagger--openapi)
17. [Exemplos de requisições](#17-exemplos-de-requisições)
18. [Envelope de resposta e erros](#18-envelope-de-resposta-e-erros)
19. [Alembic (migrations)](#19-alembic-migrations)
20. [Testes e qualidade](#20-testes-e-qualidade)
21. [Segurança e LGPD](#21-segurança-e-lgpd)
22. [Decisões arquiteturais](#22-decisões-arquiteturais)
23. [Regras de negócio implementadas](#23-regras-de-negócio-implementadas)

---

## 1. O que é Arquitetura Hexagonal

**Arquitetura Hexagonal** (também chamada **Ports & Adapters**, criada por Alistair Cockburn) é
uma forma de organizar o sistema para manter as **regras de negócio independentes** de frameworks,
bancos de dados e integrações externas.

A ideia central:

> O núcleo da aplicação (domínio + casos de uso) define **contratos** (as *portas*). As tecnologias
> externas (web, banco, fila) são **adaptadores** que se conectam a essas portas. As dependências
> apontam **de fora para dentro** — o núcleo nunca conhece a borda.

```text
Porta      = contrato (interface / classe abstrata)
Adaptador  = implementação concreta de uma porta
Caso de uso = uma ação da aplicação (orquestra o domínio)
Domínio    = as regras centrais (entidades e objetos de valor)
```

---

## 2. Analogia simples

Pense em uma **tomada na parede**:

- A **tomada** define um *formato de conexão* — é a **porta** (o contrato).
- O **aparelho** (a TV) não conhece a usina, os fios nem a concessionária. Ele só sabe o formato da
  tomada. O aparelho é o **núcleo**.
- Um **adaptador de tomada** permite plugar padrões diferentes (americano, europeu) **sem trocar a
  TV**. Os adaptadores são PostgreSQL, MongoDB, memória...

Trocar de PostgreSQL para MongoDB neste projeto é como trocar o adaptador de tomada: o aparelho (o
caso de uso) continua exatamente o mesmo.

---

## 3. Diagramas

### Arquitetura

```mermaid
flowchart LR
    Client[Cliente HTTP] --> API[FastAPI Adapter de entrada]
    API --> UC[Use Case]
    UC --> Domain[Domain<br/>entidades e VOs]
    UC --> Port[Repository Port<br/>contrato de saída]
    Port --> PG[PostgreSQL Adapter]
    Port --> Mongo[MongoDB Adapter]
    Port --> Memory[In-Memory Adapter]
```

### Regra de dependências (tudo aponta para o domínio)

```mermaid
flowchart TD
    Infrastructure --> Application
    Presentation --> Application
    Application --> Domain
    Infrastructure --> Domain
```

> O **domínio não depende de ninguém**. Aplicação depende só do domínio. Infra e apresentação
> dependem das abstrações da aplicação.

### Sequência — criação de usuário

```mermaid
sequenceDiagram
    participant Client
    participant Router as FastAPI Router
    participant UseCase as CreateUserUseCase
    participant Port as UserRepositoryPort
    participant Adapter as Repository Adapter
    participant DB as PostgreSQL/MongoDB

    Client->>Router: POST /api/v1/users
    Router->>UseCase: execute(CreateUserCommand)
    UseCase->>Port: exists_by_email()
    Port->>Adapter: (implementação concreta)
    Adapter->>DB: query
    DB-->>Adapter: resultado
    Adapter-->>UseCase: bool
    UseCase->>Port: save(user)
    Adapter->>DB: insert
    DB-->>Adapter: persistido
    Adapter-->>UseCase: User
    UseCase-->>Router: UserResult (DTO)
    Router-->>Client: 201 Created (envelope)
```

---

## 4. Fluxo de criação de usuário

```text
Cliente HTTP
    ↓  (CreateUserRequest — Pydantic, só na borda)
FastAPI Router  ............... adaptador de ENTRADA
    ↓  (CreateUserCommand — DTO de aplicação)
CreateUserUseCase  ........... caso de uso (regra de aplicação)
    ↓  (entidade User valida a si mesma — regra de domínio)
UserRepositoryPort  .......... porta de SAÍDA (contrato)
    ↓
SQLAlchemyUserRepository | MongoUserRepository | InMemoryUserRepository  ... adaptador de SAÍDA
    ↓
PostgreSQL | MongoDB | dict em memória
```

---

## 5. Explicação por camada

| Camada | Pasta | Responsabilidade | Pode importar |
|---|---|---|---|
| **Domain** | `*/domain/` | Entidades, objetos de valor e regras fundamentais. Python puro. | Apenas a stdlib e o `shared/domain`. |
| **Application** | `*/application/` | Casos de uso e **portas** (contratos de entrada/saída). | Domínio. |
| **Input adapters** | `*/adapters/input/` | Recebem comandos externos (HTTP). Convertem payload → comando e resultado → resposta. | Aplicação. |
| **Output adapters** | `*/adapters/output/` | Conectam o sistema a banco, filas, e-mail... Implementam as portas de saída. | Aplicação + domínio. |
| **Infrastructure** | `shared/infrastructure/` | Tecnologia concreta: conexões, base do ORM, logging. | Config. |
| **Presentation** | `shared/presentation/` | Envelope de resposta, handlers de erro, middleware, DI do FastAPI. | Aplicação. |

> **Regra de ouro:** procure por `import` de `sqlalchemy`, `motor`, `fastapi` ou `pydantic` dentro
> de qualquer pasta `domain/` ou `application/use_cases/`. Você **não vai encontrar**.

---

## 6. Porta, adaptador e caso de uso

### O que é uma porta (de saída)

Define **o que** fazer, não **como**:

```python
class UserRepositoryPort(ABC):
    @abstractmethod
    async def save(self, user: User) -> User: ...
    @abstractmethod
    async def get_by_email(self, email: str) -> User | None: ...
```

`app/users/application/ports/output/user_repository.py`

### O que é um adaptador

Implementações concretas do **mesmo** contrato:

```text
SQLAlchemyUserRepository   (PostgreSQL)
MongoUserRepository        (MongoDB)
InMemoryUserRepository     (memória / testes)
```

### O que é um caso de uso

Orquestra o fluxo da aplicação dependendo apenas da **porta**:

```python
class CreateUserUseCase:
    def __init__(self, user_repository: UserRepositoryPort, ...):
        self._users = user_repository  # uma abstração, não uma tecnologia
```

> **Frase-chave:** o `UserRepositoryPort` **não salva dados** — só define o contrato. O
> `SQLAlchemyUserRepository`, o `MongoUserRepository` e o `InMemoryUserRepository` implementam esse
> contrato. O `CreateUserUseCase` depende apenas do contrato, por isso funciona com qualquer um.

---

## 7. Regra de domínio × aplicação × infraestrutura

| Tipo | Exemplos no projeto | Onde mora |
|---|---|---|
| **Domínio** | CPF/CNPJ válidos; e-mail normalizado; data de nascimento não futura; usuário inativo não muda dados; empresa inativa não recebe usuários. | Entidades e objetos de valor (`*/domain/`). |
| **Aplicação** | E-mail/CPF já existe? Empresa existe e está ativa? Coordenar repositórios, salvar, montar o DTO de resultado. | Casos de uso (`*/application/use_cases/`). |
| **Infraestrutura** | Montar query SQLAlchemy; `insert_one` no Mongo; controlar transação; converter entidade ↔ tabela/documento. | Adaptadores de saída (`*/adapters/output/`). |

---

## 8. O que NÃO é Arquitetura Hexagonal

Não basta:

- separar código em arquivos ou criar pastas com nomes bonitos;
- ter uma classe `Service` ou usar o nome "repository";
- usar microserviços;
- ter classes abstratas espalhadas.

A arquitetura **só é hexagonal** quando **as dependências respeitam o núcleo**: o domínio não conhece
o framework nem o banco, e as tecnologias externas entram por adaptadores que implementam portas.

---

## 9. Hexagonal × microserviços × camadas

- **Hexagonal é organização interna**; **microserviços são uma decisão de distribuição**. São
  ortogonais.
- Um **monólito** (como este projeto) pode ser hexagonal.
- Cada **microserviço** também pode (e geralmente deve) ser hexagonal internamente.
- Diferença para a **arquitetura em camadas** tradicional: na arquitetura em camadas a camada de
  domínio frequentemente depende da camada de dados (de cima para baixo). Na hexagonal, a dependência
  é **invertida**: a infraestrutura depende do domínio através de portas.

---

## 10. Quando usar e quando é exagero

**Vale a pena** em: sistemas financeiros, carteiras digitais, plataformas de pagamento, bancos,
ERPs, saúde, logística, sistemas com muitas integrações, projetos que podem trocar de tecnologia, e
qualquer sistema com **regras de negócio complexas** e alta necessidade de testes.

**É exagero** em: scripts pequenos, protótipos descartáveis, CRUDs triviais sem regra de negócio,
aplicações de vida curta. O custo extra (mais arquivos, mais abstrações) não se paga.

---

## 11. Benefícios e desvantagens

**Benefícios:** baixo acoplamento, testabilidade altíssima (sem banco), troca de banco/framework,
isolamento e clareza das regras, evolução segura.

**Desvantagens:** mais arquivos, curva de aprendizado, risco de over-engineering em projetos
pequenos, exige disciplina arquitetural e tem maior custo inicial.

---

## 12. Como trocar PostgreSQL por MongoDB

Mude **uma** variável de ambiente:

```env
DATABASE_PROVIDER=postgres   # ou: mongodb | memory
```

Nenhum caso de uso muda. A decisão vive **somente** no *composition root*
([app/bootstrap.py](app/bootstrap.py)):

```python
if provider == POSTGRES:
    user_repository = SQLAlchemyUserRepository(session)
elif provider == MONGODB:
    user_repository = MongoUserRepository(database)
elif provider == MEMORY:
    user_repository = InMemoryUserRepository()
```

---

## 13. Teste sem banco

O coração da demonstração — um caso de uso real, **sem PostgreSQL, sem MongoDB, sem FastAPI**:

```python
repository = InMemoryUserRepository()
company_repository = InMemoryCompanyRepository()
use_case = CreateUserUseCase(repository, company_repository, settings)

result = await use_case.execute(
    CreateUserCommand(full_name="Lucas Silva", email="lucas@example.com", cpf="529.982.247-25")
)
assert result.cpf == "52998224725"
```

Veja [app/users/tests/unit/test_create_user_use_case.py](app/users/tests/unit/test_create_user_use_case.py).

---

## 14. Estrutura de pastas

```text
app/
├── main.py                     # cria o FastAPI (adaptador de entrada) e liga o Container
├── bootstrap.py                # COMPOSITION ROOT: escolhe o adaptador por DATABASE_PROVIDER
├── config/settings.py          # configurações (pydantic-settings) — vive na borda
│
├── shared/
│   ├── domain/                 # exceptions e value objects compartilhados (Email, CPF base...)
│   ├── application/            # pagination e result (DTOs base)
│   ├── infrastructure/         # logging, conexões de banco, Base do SQLAlchemy
│   └── presentation/           # envelope, error handlers, middleware, health, DI comum
│
├── users/
│   ├── domain/                 # User (entidade pura), VOs (CPF, Email), exceptions, services
│   ├── application/
│   │   ├── ports/input/        # interfaces dos casos de uso (porta de ENTRADA)
│   │   ├── ports/output/       # UserRepositoryPort (porta de SAÍDA)
│   │   ├── dto/                # commands (entrada) e results (saída)
│   │   └── use_cases/          # CreateUser, GetUser, ... (uma classe por operação)
│   ├── adapters/
│   │   ├── input/http/         # router, schemas Pydantic, dependencies (DI)
│   │   └── output/
│   │       ├── persistence/memory/    # InMemoryUserRepository
│   │       ├── persistence/postgres/  # models, mapper, repository (SQLAlchemy)
│   │       ├── persistence/mongodb/   # documents, mapper, repository (Motor)
│   │       └── events/                # EventPublisherPort + LoggingEventPublisher
│   └── tests/{unit,integration}/
│
├── companies/                  # mesma estrutura de users (Company, CNPJ, Address...)
└── (associação usuário↔empresa vive nos casos de uso de users e companies)

migrations/                     # Alembic (env.py + versão inicial)
Dockerfile, docker-compose.yml  # api + postgres + mongodb (+ pgadmin/mongo-express via profile)
```

---

## 15. Como executar

### Opção A — Docker (recomendada)

```bash
cp .env.example .env
docker compose up --build
```

Sobe `api` + `postgres` + `mongodb`. A API cria as tabelas automaticamente na inicialização
(conveniência didática; em produção use Alembic — ver seção 19).

Ferramentas administrativas opcionais (pgAdmin em `:5050`, mongo-express em `:8081`):

```bash
docker compose --profile tools up
```

Trocar o banco sem editar arquivos:

```bash
DATABASE_PROVIDER=mongodb docker compose up --build
```

### Opção B — Local (memória, sem banco)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"          # núcleo + ferramentas de teste
DATABASE_PROVIDER=memory uvicorn app.main:app --reload
```

Para rodar localmente com banco real, instale os extras:
`pip install -e ".[dev,postgres,mongodb]"`.

---

## 16. Swagger / OpenAPI

Com a API no ar:

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
- Esquema: <http://localhost:8000/openapi.json>

Healthchecks: `GET /health` (liveness) e `GET /ready` (verifica o banco configurado).

---

## 17. Exemplos de requisições

### Criar empresa

```bash
curl -X POST http://localhost:8000/api/v1/companies \
  -H "Content-Type: application/json" \
  -d '{
    "legal_name": "TK Global Technology LTDA",
    "trade_name": "TK Global",
    "cnpj": "11.222.333/0001-81",
    "email": "contato@tkglobal.com.br",
    "address": {
      "street": "Rua Exemplo", "number": "100", "district": "Centro",
      "city": "Jacobina", "state": "BA", "postal_code": "44700-000"
    }
  }'
```

### Criar usuário associado à empresa

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Lucas Silva",
    "email": "lucas@example.com",
    "cpf": "529.982.247-25",
    "phone": "+55 74 99999-9999",
    "birth_date": "1999-05-20",
    "company_id": "<UUID-DA-EMPRESA>"
  }'
```

### Erro — CPF inválido (422)

```json
{
  "success": false,
  "message": "O CPF informado é inválido.",
  "data": null,
  "errors": [{ "code": "INVALID_CPF", "field": "cpf", "message": "O CPF informado é inválido.", "details": null }],
  "meta": { "request_id": "..." }
}
```

> CPFs/CNPJs de exemplo válidos: CPF `529.982.247-25`, `168.995.350-09`; CNPJ `11.222.333/0001-81`.

---

## 18. Envelope de resposta e erros

Toda resposta segue um envelope único ([schemas](app/shared/presentation/schemas.py)):

```json
{ "success": true, "message": "...", "data": {}, "errors": null, "meta": null }
```

Listagens preenchem `meta` com `offset`, `limit` e `total`. Erros preenchem `errors[]` e um
`request_id` em `meta`. Mapeamento de exceções → HTTP
([error_handlers](app/shared/presentation/error_handlers.py)):

| Exceção | HTTP |
|---|---|
| `DomainError` (CPF/CNPJ/e-mail inválido, regra violada) | 422 |
| `NotFoundError` | 404 |
| `ConflictError` (e-mail/CPF/CNPJ duplicado) | 409 |
| `AuthenticationError` / `AuthorizationError` | 401 / 403 |
| `RequestValidationError` (Pydantic) | 422 |
| `InfrastructureError` / inesperado | 500 |

Stack traces e detalhes internos **nunca** são expostos.

---

## 19. Alembic (migrations)

A URL é carregada das `Settings` em [migrations/env.py](migrations/env.py); o `metadata` reúne todos
os modelos via `import_all_models()`.

```bash
alembic upgrade head                                   # aplica a migration inicial
alembic revision --autogenerate -m "minha mudança"     # gera nova migration
alembic downgrade -1                                    # reverte uma
```

A migration inicial está em
[migrations/versions/0001_create_users_and_companies.py](migrations/versions/0001_create_users_and_companies.py)
(índices únicos de e-mail/CPF/CNPJ, FK `users.company_id → companies.id`, campos de auditoria).

---

## 20. Testes e qualidade

```bash
pytest                                   # tudo (unit + integração em memória)
pytest -m unit                           # só unitários
pytest -m integration                    # integração (memória por padrão)
pytest --cov=app --cov-report=term-missing

# integração contra Postgres/Mongo reais (precisam estar no ar):
RUN_DB_TESTS=1 pytest -m integration
```

Os testes unitários **não usam banco** — usam os repositórios em memória. Qualidade:

```bash
ruff check . && ruff format .            # lint + formatação
mypy app                                 # tipagem estática (strict)
pre-commit run --all-files               # tudo de uma vez
```

---

## 21. Segurança e LGPD

Embora didático, o projeto demonstra cuidados reais:

- **CPF e CNPJ são dados sensíveis (LGPD)** — em logs são **mascarados**
  ([logging.mask_document](app/shared/infrastructure/logging.py)); o projeto nunca loga senhas,
  tokens ou documentos completos.
- Segredos ficam em `.env` (**não versionado**; só `.env.example` vai ao repositório).
- Em produção: use **TLS** nas conexões, controle de acesso, auditoria e, para dados financeiros,
  controles adicionais.
- Um módulo de autenticação (JWT) pode ser plugado como mais um adaptador de entrada, sem poluir o
  núcleo — propositalmente fora do escopo central para manter o exemplo claro.

---

## 22. Decisões arquiteturais

- **Domínio puro** — entidades sem Pydantic/ORM; mutação só por métodos de domínio (sem setters).
- **DTOs separados** — `Command` (entrada) e `Result` (saída) isolam a API do domínio.
- **Mappers explícitos** — `UserDomainMapper`, `CompanyDomainMapper`, `UserMongoMapper`... traduzem
  domínio ↔ tecnologia.
- **Portas abstratas** — `UserRepositoryPort` / `CompanyRepositoryPort` como `ABC`.
- **Adaptadores intercambiáveis** — memory/postgres/mongodb implementam a mesma porta.
- **Composition root único** — só `bootstrap.py` conhece todas as implementações.
- **Unit of Work no adaptador** — a sessão e o `commit` do Postgres vivem no `Container`; o caso de
  uso **nunca** faz `commit`.
- **Envelope único + erros centralizados** — respostas e exceções padronizadas.
- **Imports preguiçosos de banco** — `sqlalchemy`/`motor` só são importados quando o provedor é
  selecionado; assim o modo `memory` e os testes unitários rodam sem essas dependências.

---

## 23. Regras de negócio implementadas

**Usuário:** nome obrigatório com ≥ 3 caracteres e não só espaços; e-mail obrigatório, válido e
normalizado; CPF obrigatório, 11 dígitos, dígitos verificadores válidos, rejeita repetidos,
armazenado normalizado; data de nascimento não futura; idade mínima configurável (`USER_MIN_AGE*`);
telefone normalizado; e-mail e CPF únicos; usuário inativo não altera dados; ativar/desativar e
associar/remover empresa por métodos de domínio.

**Empresa:** razão social obrigatória com tamanho mínimo; nome fantasia opcional; CNPJ obrigatório,
14 dígitos, dígitos verificadores válidos, rejeita repetidos, único; e-mail corporativo válido; UF
com 2 letras; CEP normalizado para 8 dígitos; país padrão `Brasil`; empresa inativa não recebe
usuários; ativar/desativar por métodos de domínio; razão social e CNPJ protegidos (CNPJ imutável via
update).

**Associação:** usuário só é associado a empresa **existente e ativa**; uma empresa tem vários
usuários; remoção de associação disponível; listagem de usuários por empresa.

---

🤖 Projeto gerado com [Claude Code](https://claude.com/claude-code).
```
