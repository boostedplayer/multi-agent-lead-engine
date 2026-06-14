CREATE TABLE IF NOT EXISTS leads (
    lead_id   SERIAL PRIMARY KEY,
    name      VARCHAR(100),
    email     VARCHAR(100),
    company_name VARCHAR(100) NOT NULL,
    website   TEXT,
    industry  VARCHAR(100),
    status    VARCHAR(50) DEFAULT 'New',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lead_scores (
    score_id  SERIAL PRIMARY KEY,
    lead_id   INT REFERENCES leads(lead_id) ON DELETE CASCADE,
    score     INT,
    category  VARCHAR(50),
    reason    TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ai_emails (
    email_id  SERIAL PRIMARY KEY,
    lead_id   INT REFERENCES leads(lead_id) ON DELETE CASCADE,
    subject   TEXT,
    body      TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS crm_tasks (
    task_id   SERIAL PRIMARY KEY,
    lead_id   INT REFERENCES leads(lead_id) ON DELETE CASCADE,
    task_description TEXT,
    due_date  DATE,
    status    VARCHAR(50) DEFAULT 'Pending'
);

-- Testing ke liye kuch sample leads daal rahe hain
INSERT INTO leads (name, email, company_name, website, industry) VALUES
    ('John Smith',    'john@acme.com',     'Acme Logistics',     'https://acme.com',     'Logistics & Supply Chain'),
    ('Sarah Lee',     'sarah@techcorp.io', 'TechCorp Solutions', 'https://techcorp.io',  'Software Technology'),
    ('Mike Johnson',  'mike@retailco.com', 'RetailCo',           'https://retailco.com', 'Retail & E-commerce');
