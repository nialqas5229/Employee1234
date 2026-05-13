-- ════════════════════════════════════════════════════════════
-- EMS — PostgreSQL Setup Script
-- Run this in pgAdmin4 Query Tool or psql
-- Database: ems_db  (create it first in pgAdmin if needed)
-- ════════════════════════════════════════════════════════════

-- ─── USERS TABLE ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    user_id    SERIAL PRIMARY KEY,
    full_name  VARCHAR(100)  NOT NULL,
    username   VARCHAR(50)   NOT NULL UNIQUE,
    email      VARCHAR(150)  NOT NULL UNIQUE,
    password   VARCHAR(255)  NOT NULL,
    role       VARCHAR(10)   NOT NULL DEFAULT 'USER'
                             CHECK (role IN ('ADMIN','USER')),
    created_at TIMESTAMP     DEFAULT NOW()
);

-- ─── EMPLOYEES TABLE (Employees_1) ──────────────────────────
CREATE TABLE IF NOT EXISTS employees_1 (
    emp_id     INTEGER        PRIMARY KEY,
    name       VARCHAR(100)   NOT NULL,
    department VARCHAR(50)    NOT NULL,
    salary     NUMERIC(10,2)  NOT NULL CHECK (salary >= 0),
    contact    VARCHAR(20)    NOT NULL UNIQUE,
    gender     VARCHAR(10)    NOT NULL,
    email      VARCHAR(100),
    address    TEXT
);

-- ─── INDEXES ────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_emp_name       ON employees_1 (UPPER(name));
CREATE INDEX IF NOT EXISTS idx_emp_department ON employees_1 (UPPER(department));
CREATE INDEX IF NOT EXISTS idx_emp_salary     ON employees_1 (salary);

-- ─── SEED: ADMIN USER ───────────────────────────────────────
INSERT INTO users (full_name, username, email, password, role)
VALUES ('Administrator', 'admin', 'admin@ems.local', 'admin123', 'ADMIN')
ON CONFLICT (username) DO NOTHING;

INSERT INTO users (full_name, username, email, password, role)
VALUES ('Test User', 'user1', 'user1@ems.local', 'admin123', 'USER')
ON CONFLICT (username) DO NOTHING;

-- ─── SEED: 20 EMPLOYEE RECORDS ──────────────────────────────
INSERT INTO employees_1 VALUES (1001,'Alice Johnson',   'Engineering',  95000.00,'03001234567','Female','alice.johnson@ems.local',  'House 12, Islamabad')   ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1002,'Bob Smith',       'Marketing',    62000.00,'03011234568','Male',  'bob.smith@ems.local',       'Flat 5, Lahore')         ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1003,'Carol Williams',  'HR',           48000.00,'03021234569','Female','carol.williams@ems.local',  'Block B, Karachi')       ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1004,'David Brown',     'Engineering', 105000.00,'03031234570','Male',  'david.brown@ems.local',     'Street 3, Peshawar')     ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1005,'Eva Martinez',    'Finance',      72000.00,'03041234571','Female','eva.martinez@ems.local',    'Sector G, Islamabad')    ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1006,'Frank Lee',       'Marketing',    55000.00,'03051234572','Male',  'frank.lee@ems.local',       'Model Town, Lahore')     ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1007,'Grace Kim',       'HR',           39000.00,'03061234573','Female','grace.kim@ems.local',       'Clifton, Karachi')       ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1008,'Henry Wilson',    'Engineering',  88000.00,'03071234574','Male',  'henry.wilson@ems.local',    'Hayatabad, Peshawar')    ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1009,'Iris Chen',       'Finance',      93000.00,'03081234575','Female','iris.chen@ems.local',       'DHA Phase 6, Karachi')  ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1010,'James Taylor',    'Operations',   45000.00,'03091234576','Male',  'james.taylor@ems.local',    'Faisalabad City')        ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1011,'Karen White',     'Engineering', 115000.00,'03101234577','Female','karen.white@ems.local',     'F-7, Islamabad')         ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1012,'Liam Harris',     'Operations',   41000.00,'03111234578','Male',  'liam.harris@ems.local',     'Gulberg, Lahore')        ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1013,'Mia Thompson',    'Finance',      78000.00,'03121234579','Female','mia.thompson@ems.local',    'Saddar, Rawalpindi')     ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1014,'Noah Garcia',     'Marketing',    66000.00,'03131234580','Male',  'noah.garcia@ems.local',     'Johar Town, Lahore')     ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1015,'Olivia Davis',    'HR',           52000.00,'03141234581','Female','olivia.davis@ems.local',    'North Nazimabad, Karachi') ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1016,'Paul Martinez',   'Engineering',  99000.00,'03151234582','Male',  'paul.martinez@ems.local',   'I-8, Islamabad')         ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1017,'Quinn Robinson',  'Operations',   37000.00,'03161234583','Female','quinn.robinson@ems.local',  'Cantt, Multan')          ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1018,'Ryan Lewis',      'Finance',      85000.00,'03171234584','Male',  'ryan.lewis@ems.local',      'Bahria Town, Islamabad') ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1019,'Sophia Walker',   'Marketing',    59000.00,'03181234585','Female','sophia.walker@ems.local',   'Township, Lahore')       ON CONFLICT DO NOTHING;
INSERT INTO employees_1 VALUES (1020,'Tyler Hall',      'Engineering',  74000.00,'03191234586','Male',  'tyler.hall@ems.local',      'University Road, Peshawar') ON CONFLICT DO NOTHING;

-- ─── VERIFY ─────────────────────────────────────────────────
SELECT 'Users: '     || COUNT(*) FROM users;
SELECT 'Employees: ' || COUNT(*) FROM employees_1;
