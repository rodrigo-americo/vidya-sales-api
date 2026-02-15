# Vidya - API de Gerenciamento de Vendas

API backend para ingestão, armazenamento e consulta de dados de vendas, construída com FastAPI.

## Tecnologias Utilizadas

- **Python 3.11** — Linguagem principal
- **FastAPI** — Framework web assíncrono
- **SQLAlchemy 2.0** — ORM assíncrono para banco relacional
- **PostgreSQL** — Banco relacional para dados estruturados de vendas
- **MongoDB** — Banco NoSQL para documentos de texto relacionados às vendas
- **Motor** — Driver assíncrono para MongoDB
- **Pydantic** — Validação de dados e schemas
- **Alembic** — Migrações de banco de dados
- **Docker / Docker Compose** — Containerização e orquestração

## Estrutura do Projeto

```
vidya/
├── api/
│   └── routes.py          # Endpoints da API
├── db/
│   ├── postgres.py        # Conexão PostgreSQL
│   └── mongo.py           # Conexão MongoDB
├── models/
│   └── sale.py            # Modelo SQLAlchemy (tabela sales)
├── schemas/
│   └── sale.py            # Schemas Pydantic (request/response)
├── services/
│   └── sale_service.py    # Lógica de negócio
├── settings.py            # Configuração via variáveis de ambiente
└── main.py                # Inicialização do FastAPI
migrations/
├── env.py                 # Configuração async do Alembic
└── versions/              # Arquivos de migração versionados
```

## Endpoints

### CRUD de Vendas
| Método | Rota | Descrição |
|--------|------|-----------|
| `GET` | `/sales` | Listar vendas (com paginação, filtro por categoria e/ou período) |
| `POST` | `/sales` | Criar uma venda |
| `GET` | `/sales/{id}` | Buscar venda por ID |
| `PUT` | `/sales/{id}` | Atualizar uma venda |
| `DELETE` | `/sales/{id}` | Deletar venda por ID |

### Endpoint Analítico
| Método | Rota | Descrição |
|--------|------|-----------|
| `GET` | `/sales/analytics/total-revenue` | Faturamento total (com filtros opcionais de período e categoria) |

### Textos (MongoDB)
| Método | Rota | Descrição |
|--------|------|-----------|
| `POST` | `/sales/text/{id}` | Adicionar texto a uma venda |
| `GET` | `/sales/{id}/texts` | Listar textos de uma venda |
| `GET` | `/sales/texts/search?q=termo` | Busca textual por regex nos textos |
| `GET` | `/sales/texts/search/sales?q=termo` | Busca textual retornando as vendas relacionadas |

## Como Executar

### Com Docker (recomendado)

```bash
docker compose up --build
```

A API estará disponível em `http://localhost:8000`.

A documentação interativa (Swagger) fica em `http://localhost:8000/docs`.

### Localmente

**Pré-requisitos:** Python 3.11+, Poetry, PostgreSQL e MongoDB rodando localmente.

1. Instale as dependências:
```bash
poetry install
```

2. Configure as variáveis de ambiente criando um arquivo `.env`:
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/vidya
MONGO_URL=mongodb://localhost:27017
```

3. Aplique as migrações:
```bash
poetry run task migrate
```

4. Inicie o servidor:
```bash
poetry run task run
```

A API estará disponível em `http://localhost:8000/docs`.

## Decisões Técnicas

- **Async em toda a stack**: FastAPI + SQLAlchemy async + Motor para melhor performance com I/O concorrente.
- **Dois bancos de dados**: PostgreSQL para dados estruturados (vendas) e MongoDB para dados textuais não estruturados, conforme requisito do desafio.
- **Busca textual via regex**: A busca no MongoDB usa `$regex` com flag case-insensitive, permitindo buscas parciais nos textos.
- **Pydantic Settings**: Configuração centralizada via variáveis de ambiente, sem credenciais hardcoded no código.
- **Alembic**: Migrações versionadas para controle do schema do banco, com suporte a upgrade e downgrade.
- **Paginação**: Endpoint de listagem com `limit` e `offset` para evitar sobrecarga.
- **Testes**: 44 testes automatizados com **100% de cobertura**, organizados em 3 camadas:
  - **Integração** (`test_sales.py`): 20 testes via HTTP client cobrindo todos os endpoints
  - **Serviço** (`test_service.py`): 16 testes das funções de negócio diretamente
  - **Rotas** (`test_routes_direct.py`): 8 testes das funções de rota com validação de erros
  - Banco de testes: SQLite em memória (sem dependência de banco externo)
  - MongoDB mockado com `unittest.mock` para isolamento total

### Rodar os testes
```bash
poetry run pytest --cov=vidya --cov-report=term-missing
```
