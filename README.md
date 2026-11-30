# API de Gestão de Estoque — Almoxarifado

API REST desenvolvida em Python com FastAPI e PostgreSQL para controle de **material de consumo** em almoxarifados, modelada a partir de rotinas reais de controle de estoque, requisições por setor e auditoria de movimentações.

## Regras de Negócio (Escopo V1)

- **Foco em material de consumo:** itens que entram por reposição/compra e saem definitivamente mediante entrega (escritório, elétrica, alvenaria, hidráulica, higiene).
- **Prevenção de duplicidade e auditoria (Soft Delete):** cada material possui um código único (SKU) padronizado. Materiais já movimentados não são apagados fisicamente (`DELETE`), mas inativados (`ativo = False`) para preservar o histórico contábil.
- **Fluxo de solicitações com aprovação parcial:** setores registram pedidos especificando a `quantidade_solicitada`. O administrador pode aprovar total ou parcialmente (`quantidade_aprovada`), seguindo os estados:
  `PENDENTE` → `APROVADA` / `REJEITADA` → `ENTREGUE`.
- **Movimentação como extrato imutável:** toda entrada, saída ou ajuste gera um registro permanente com data, quantidade e responsável. O saldo nunca pode ficar negativo (controle garantido por transação e bloqueio `FOR UPDATE` no banco).
- **Fora de escopo na V1:** cautela/empréstimo de ferramentas, controle financeiro/preço médio, notas fiscais e gestão de fornecedores.

## Stack Técnica

- **Linguagem:** Python 3.10+
- **Framework Web:** FastAPI + Pydantic (validação de dados e documentação Swagger)
- **Banco de Dados:** PostgreSQL (SQL puro com foco em integridade, transações e controle de concorrência)
- **Qualidade e Versionamento:** Pytest, Git, GitHub Actions

## Arquitetura em Camadas

```text
app/
├── routers/       # Rotas HTTP (recebe requisição, devolve resposta e status code)
├── schemas/       # Contratos de entrada/saída e validações (Pydantic / Regex)
├── services/      # Regras de negócio do almoxarifado
├── repositories/  # Consultas SQL e controle de transações no PostgreSQL
├── database.py    # Conexão com o PostgreSQL
├── exceptions.py  # Exceções customizadas mapeadas para status HTTP
└── main.py        # Ponto de entrada da aplicação FastAPI
```

## Roadmap (Desenvolvimento Incremental)

### Incremento 1 — Núcleo do Estoque
- [x] Configuração do ambiente (PostgreSQL, `.env`, estrutura de camadas)
- [x] Modelagem e criação das tabelas `categorias`, `materiais` e `movimentacoes`
- [x] CRUD de categorias e materiais (SKU único + Soft Delete)
- [x] Registro de `ENTRADA` e `SAIDA` com transação e bloqueio contra saldo negativo

### Incremento 2 — Fluxo de Solicitações por Setor
- [x] Criação das tabelas `secoes`, `solicitacoes` e `itens_solicitacao`
- [x] Abertura de pedidos com múltiplos itens por seção
- [x] Aprovação total/parcial e rejeição de solicitações
- [x] Confirmação de entrega com baixa automática de estoque e registro no histórico

### Incremento 3 — Segurança, Testes e Automação
- [ ] Cadastro de `usuarios` com perfis (`SOLICITANTE`, `ADMIN`, `ALMOXARIFE`) e senha com hash
- [ ] Autenticação e bloqueio de permissões por perfil
- [ ] Relatório SQL de consumo por seção e período
- [ ] Testes automatizados das regras críticas (Pytest) e pipeline no GitHub Actions

## Como Executar Localmente

1. Clone o repositório e crie o ambiente virtual:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Copie o arquivo `.env.example` para `.env` e preencha as credenciais do seu PostgreSQL:
   ```powershell
   Copy-Item .env.example .env
   ```

3. Crie o banco de dados `almoxarifado` no PostgreSQL e execute os scripts da pasta `sql/` em ordem:
   - `sql/01_criar_tabelas.sql`
   - `sql/02_criar_tabelas_solicitacoes.sql`

4. Inicie o servidor FastAPI:
   ```powershell
   uvicorn app.main:app --reload
   ```

5. Acesse a documentação interativa (Swagger UI) em `http://127.0.0.1:8000/docs`.