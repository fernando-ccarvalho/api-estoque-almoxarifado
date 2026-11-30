CREATE TABLE IF NOT EXISTS secoes (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE,
    descricao TEXT,
    ativo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS solicitacoes (
    id SERIAL PRIMARY KEY,
    secao_id INTEGER NOT NULL REFERENCES secoes(id),
    solicitante VARCHAR(120) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDENTE'
        CHECK (status IN ('PENDENTE', 'APROVADA', 'REJEITADA', 'ENTREGUE')),
    observacao TEXT,
    criada_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    avaliada_em TIMESTAMP,
    entregue_em TIMESTAMP
);

CREATE TABLE IF NOT EXISTS itens_solicitacao (
    id SERIAL PRIMARY KEY,
    solicitacao_id INTEGER NOT NULL REFERENCES solicitacoes(id) ON DELETE CASCADE,
    material_id INTEGER NOT NULL REFERENCES materiais(id),
    quantidade_solicitada INTEGER NOT NULL CHECK (quantidade_solicitada > 0),
    quantidade_aprovada INTEGER
        CHECK (quantidade_aprovada >= 0 AND quantidade_aprovada <= quantidade_solicitada),
    UNIQUE (solicitacao_id, material_id)
);

-- Índices únicos case-insensitive para alinhar o banco às buscas com LOWER()
CREATE UNIQUE INDEX IF NOT EXISTS uq_categorias_nome_lower
    ON categorias (LOWER(nome));

CREATE UNIQUE INDEX IF NOT EXISTS uq_materiais_sku_lower
    ON materiais (LOWER(sku));

CREATE UNIQUE INDEX IF NOT EXISTS uq_secoes_nome_lower
    ON secoes (LOWER(nome));