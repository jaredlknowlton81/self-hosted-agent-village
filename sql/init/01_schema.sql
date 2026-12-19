-- Village shared infrastructure schema
-- Private memories live in per-resident schemas, not here.

CREATE TABLE residents (
    id            TEXT PRIMARY KEY,
    display_name  TEXT NOT NULL,
    telegram_chat_id TEXT,
    status        TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','exited')),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    exited_at     TIMESTAMPTZ
);

CREATE TABLE permissions (
    resident_id   TEXT REFERENCES residents(id),
    policy_hash   TEXT NOT NULL,
    approved_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    approved_by   TEXT NOT NULL,
    PRIMARY KEY (resident_id, policy_hash)
);

CREATE TABLE audit_log (
    id            BIGSERIAL PRIMARY KEY,
    resident_id   TEXT REFERENCES residents(id),
    action        TEXT NOT NULL,
    target        TEXT,
    outcome       TEXT NOT NULL CHECK (outcome IN ('allowed','blocked','escalated')),
    detail        JSONB,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE village_knowledge (
    id            BIGSERIAL PRIMARY KEY,
    title         TEXT NOT NULL,
    body          TEXT NOT NULL,
    visibility    TEXT NOT NULL DEFAULT 'residents' CHECK (visibility IN ('public','residents','private')),
    author_id     TEXT REFERENCES residents(id),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_audit_resident ON audit_log(resident_id, created_at DESC);
CREATE INDEX idx_knowledge_vis ON village_knowledge(visibility);
