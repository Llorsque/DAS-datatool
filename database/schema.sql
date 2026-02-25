-- Sport Fryslân Database Schema
-- PostgreSQL 14+
-- Created: February 25, 2026
-- Purpose: Club Management & Analytics System

-- ============================================================
-- 1. CLUBS - Master Table (Central Entity)
-- ============================================================

CREATE TABLE clubs (
    -- Primary Key
    club_id SERIAL PRIMARY KEY,
    
    -- Basic Information
    club_name VARCHAR(255) NOT NULL,
    club_name_short VARCHAR(100),
    kvk_number VARCHAR(20) UNIQUE,
    afas_id VARCHAR(50),
    
    -- Sport & Association
    sport_type VARCHAR(100) NOT NULL,
    sport_bond VARCHAR(100),
    
    -- Location
    gemeente VARCHAR(100) NOT NULL,
    plaats VARCHAR(100) NOT NULL,
    straat VARCHAR(200),
    huisnummer VARCHAR(20),
    postcode VARCHAR(10),
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    
    -- Contact
    email VARCHAR(255),
    telefoon VARCHAR(20),
    website VARCHAR(255),
    
    -- Membership
    totaal_leden INTEGER DEFAULT 0,
    jeugd_leden INTEGER DEFAULT 0,
    senior_leden INTEGER DEFAULT 0,
    
    -- Facilities
    accommodatie_type VARCHAR(100),
    eigen_accommodatie BOOLEAN DEFAULT FALSE,
    
    -- Administrative
    jaar_opgericht INTEGER,
    iban VARCHAR(50),
    subsidie_gemeente VARCHAR(50),
    vrijwilligers INTEGER DEFAULT 0,
    
    -- Status & Risk
    status VARCHAR(50) DEFAULT 'Actief',
    risk_level VARCHAR(20),
    risk_score INTEGER DEFAULT 0,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_contact_date DATE,
    
    -- Soft Delete
    deleted_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Notes
    notes TEXT,
    
    -- Constraints
    CONSTRAINT check_status CHECK (status IN ('Actief', 'Inactief', 'Opgeheven', 'Gefuseerd')),
    CONSTRAINT check_risk_level CHECK (risk_level IN ('Low', 'Medium', 'High', 'Critical', NULL)),
    CONSTRAINT check_risk_score CHECK (risk_score >= 0 AND risk_score <= 100),
    CONSTRAINT check_leden CHECK (totaal_leden >= 0 AND jeugd_leden >= 0 AND senior_leden >= 0),
    CONSTRAINT check_coordinates CHECK (
        (latitude IS NULL AND longitude IS NULL) OR
        (latitude BETWEEN 52.7 AND 53.6 AND longitude BETWEEN 5.0 AND 6.5)
    )
);

-- Indexes for performance
CREATE INDEX idx_clubs_gemeente ON clubs(gemeente);
CREATE INDEX idx_clubs_sport ON clubs(sport_type);
CREATE INDEX idx_clubs_status ON clubs(status);
CREATE INDEX idx_clubs_risk ON clubs(risk_level);
CREATE INDEX idx_clubs_active ON clubs(is_active);
CREATE INDEX idx_clubs_location ON clubs(latitude, longitude);

-- Full-text search index
CREATE INDEX idx_clubs_search ON clubs USING gin(to_tsvector('dutch', club_name || ' ' || COALESCE(plaats, '')));

-- ============================================================
-- 2. TRAJECTEN - Support Processes
-- ============================================================

CREATE TABLE trajecten (
    -- Primary Key
    traject_id SERIAL PRIMARY KEY,
    
    -- Link to Club
    club_id INTEGER NOT NULL REFERENCES clubs(club_id) ON DELETE RESTRICT,
    
    -- Traject Details
    traject_naam VARCHAR(200) NOT NULL,
    traject_type VARCHAR(100) NOT NULL,
    categorie VARCHAR(100),
    
    -- Status & Timeline
    status VARCHAR(50) DEFAULT 'Actief',
    start_datum DATE NOT NULL,
    geplande_eind_datum DATE,
    werkelijke_eind_datum DATE,
    
    -- Resources
    verantwoordelijke VARCHAR(200),
    budget DECIMAL(10,2),
    uren_geschat INTEGER,
    uren_werkelijk INTEGER,
    
    -- Goals & Outcomes
    doelstelling TEXT,
    verwacht_resultaat TEXT,
    werkelijk_resultaat TEXT,
    succes_indicator VARCHAR(50),
    
    -- Progress Tracking
    voortgang_percentage INTEGER DEFAULT 0,
    laatste_update DATE,
    volgende_actie TEXT,
    volgende_actie_datum DATE,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Notes
    opmerkingen TEXT,
    
    -- Constraints
    CONSTRAINT check_traject_status CHECK (status IN ('Actief', 'Afgerond', 'Gepauzeerd', 'Geannuleerd')),
    CONSTRAINT check_voortgang CHECK (voortgang_percentage >= 0 AND voortgang_percentage <= 100),
    CONSTRAINT check_datum_volgorde CHECK (
        geplande_eind_datum IS NULL OR start_datum <= geplande_eind_datum
    )
);

CREATE INDEX idx_trajecten_club ON trajecten(club_id);
CREATE INDEX idx_trajecten_status ON trajecten(status);
CREATE INDEX idx_trajecten_type ON trajecten(traject_type);
CREATE INDEX idx_trajecten_datum ON trajecten(start_datum, geplande_eind_datum);
CREATE INDEX idx_trajecten_verantwoordelijke ON trajecten(verantwoordelijke);

-- ============================================================
-- 3. EVENTS - Meetings, Sessions, Activities
-- ============================================================

CREATE TABLE events (
    -- Primary Key
    event_id SERIAL PRIMARY KEY,
    
    -- Event Details
    event_naam VARCHAR(200) NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    omschrijving TEXT,
    
    -- When & Where
    event_datum DATE NOT NULL,
    start_tijd TIME,
    eind_tijd TIME,
    locatie VARCHAR(200),
    gemeente VARCHAR(100),
    
    -- Capacity
    max_deelnemers INTEGER,
    aantal_registraties INTEGER DEFAULT 0,
    aantal_aanwezig INTEGER DEFAULT 0,
    
    -- Organization
    organisator VARCHAR(200),
    contactpersoon VARCHAR(200),
    kosten DECIMAL(10,2),
    
    -- Status
    status VARCHAR(50) DEFAULT 'Gepland',
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Notes
    notes TEXT,
    
    -- Constraints
    CONSTRAINT check_event_status CHECK (status IN ('Gepland', 'Bevestigd', 'Afgerond', 'Geannuleerd')),
    CONSTRAINT check_event_tijd CHECK (eind_tijd IS NULL OR start_tijd < eind_tijd),
    CONSTRAINT check_event_aantallen CHECK (
        aantal_registraties >= 0 AND 
        aantal_aanwezig >= 0 AND 
        aantal_aanwezig <= aantal_registraties
    )
);

CREATE INDEX idx_events_datum ON events(event_datum);
CREATE INDEX idx_events_type ON events(event_type);
CREATE INDEX idx_events_status ON events(status);
CREATE INDEX idx_events_gemeente ON events(gemeente);

-- ============================================================
-- 4. EVENT_REGISTRATIONS - Club Participation
-- ============================================================

CREATE TABLE event_registrations (
    -- Primary Key
    registration_id SERIAL PRIMARY KEY,
    
    -- Foreign Keys
    event_id INTEGER NOT NULL REFERENCES events(event_id) ON DELETE CASCADE,
    club_id INTEGER NOT NULL REFERENCES clubs(club_id) ON DELETE CASCADE,
    
    -- Registration Details
    registratie_datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    aantal_personen INTEGER DEFAULT 1,
    contactpersoon_naam VARCHAR(200),
    contactpersoon_email VARCHAR(255),
    contactpersoon_telefoon VARCHAR(20),
    
    -- Attendance
    aanwezig BOOLEAN DEFAULT FALSE,
    aanwezigheid_geregistreerd_op TIMESTAMP,
    
    -- Evaluation
    evaluatie_score INTEGER,
    evaluatie_opmerkingen TEXT,
    
    -- Status
    status VARCHAR(50) DEFAULT 'Geregistreerd',
    annulering_reden TEXT,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT check_registration_status CHECK (status IN ('Geregistreerd', 'Bevestigd', 'Geannuleerd', 'Aanwezig')),
    CONSTRAINT check_evaluatie_score CHECK (evaluatie_score IS NULL OR (evaluatie_score >= 1 AND evaluatie_score <= 5)),
    CONSTRAINT unique_event_club UNIQUE(event_id, club_id)
);

CREATE INDEX idx_registrations_event ON event_registrations(event_id);
CREATE INDEX idx_registrations_club ON event_registrations(club_id);
CREATE INDEX idx_registrations_aanwezig ON event_registrations(aanwezig);
CREATE INDEX idx_registrations_status ON event_registrations(status);

-- ============================================================
-- 5. ACTIVITIES - Timeline / History Log
-- ============================================================

CREATE TABLE activities (
    -- Primary Key
    activity_id SERIAL PRIMARY KEY,
    
    -- Link to Club
    club_id INTEGER NOT NULL REFERENCES clubs(club_id) ON DELETE CASCADE,
    
    -- Activity Details
    activity_type VARCHAR(100) NOT NULL,
    activity_datum DATE NOT NULL,
    activity_tijd TIME,
    
    -- Description
    titel VARCHAR(200) NOT NULL,
    beschrijving TEXT,
    
    -- Links to Other Entities
    event_id INTEGER REFERENCES events(event_id) ON DELETE SET NULL,
    traject_id INTEGER REFERENCES trajecten(traject_id) ON DELETE SET NULL,
    
    -- Staff
    medewerker VARCHAR(200),
    
    -- Follow-up
    follow_up_nodig BOOLEAN DEFAULT FALSE,
    follow_up_datum DATE,
    follow_up_beschrijving TEXT,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(200)
);

CREATE INDEX idx_activities_club ON activities(club_id);
CREATE INDEX idx_activities_datum ON activities(activity_datum);
CREATE INDEX idx_activities_type ON activities(activity_type);
CREATE INDEX idx_activities_follow_up ON activities(follow_up_nodig, follow_up_datum);
CREATE INDEX idx_activities_medewerker ON activities(medewerker);

-- ============================================================
-- 6. DEMOGRAPHICS - External Data
-- ============================================================

CREATE TABLE demographics (
    -- Primary Key
    demo_id SERIAL PRIMARY KEY,
    
    -- Location
    gemeente VARCHAR(100) NOT NULL,
    jaar INTEGER NOT NULL,
    
    -- Population
    totale_bevolking INTEGER,
    bevolking_0_18 INTEGER,
    bevolking_19_64 INTEGER,
    bevolking_65_plus INTEGER,
    
    -- Socio-Economic
    gemiddeld_inkomen DECIMAL(10,2),
    werkloosheid_percentage DECIMAL(5,2),
    koopkracht_index DECIMAL(6,2),
    
    -- Sports Participation
    sportdeelname_percentage DECIMAL(5,2),
    aantal_sportverenigingen INTEGER,
    
    -- Timestamps
    data_datum DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    bron VARCHAR(200),
    
    -- Constraints
    CONSTRAINT unique_gemeente_jaar UNIQUE(gemeente, jaar)
);

CREATE INDEX idx_demographics_gemeente ON demographics(gemeente);
CREATE INDEX idx_demographics_jaar ON demographics(jaar);

-- ============================================================
-- 7. KPI_DEFINITIONS - Metric Definitions
-- ============================================================

CREATE TABLE kpi_definitions (
    -- Primary Key
    kpi_id SERIAL PRIMARY KEY,
    
    -- KPI Details
    kpi_code VARCHAR(50) UNIQUE NOT NULL,
    kpi_naam VARCHAR(200) NOT NULL,
    kpi_categorie VARCHAR(100),
    
    -- Calculation
    berekening_methode TEXT,
    eenheid VARCHAR(50),
    
    -- Targets
    doel_waarde DECIMAL(10,2),
    minimum_waarde DECIMAL(10,2),
    maximum_waarde DECIMAL(10,2),
    
    -- Thresholds
    groen_threshold DECIMAL(10,2),
    geel_threshold DECIMAL(10,2),
    rood_threshold DECIMAL(10,2),
    
    -- Metadata
    actief BOOLEAN DEFAULT TRUE,
    frequentie VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- 8. KPI_VALUES - Calculated KPI Values
-- ============================================================

CREATE TABLE kpi_values (
    -- Primary Key
    value_id SERIAL PRIMARY KEY,
    
    -- Links
    kpi_id INTEGER NOT NULL REFERENCES kpi_definitions(kpi_id) ON DELETE CASCADE,
    club_id INTEGER REFERENCES clubs(club_id) ON DELETE CASCADE,
    gemeente VARCHAR(100),
    
    -- Value
    waarde DECIMAL(10,2) NOT NULL,
    status VARCHAR(20),
    
    -- Period
    periode_start DATE NOT NULL,
    periode_eind DATE NOT NULL,
    
    -- Calculation
    berekend_op TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    berekening_details JSONB,
    
    -- Constraints
    CONSTRAINT check_kpi_status CHECK (status IN ('Groen', 'Geel', 'Rood', NULL)),
    CONSTRAINT unique_kpi_measurement UNIQUE(kpi_id, club_id, gemeente, periode_start)
);

CREATE INDEX idx_kpi_values_kpi ON kpi_values(kpi_id);
CREATE INDEX idx_kpi_values_club ON kpi_values(club_id);
CREATE INDEX idx_kpi_values_gemeente ON kpi_values(gemeente);
CREATE INDEX idx_kpi_values_periode ON kpi_values(periode_start);
CREATE INDEX idx_kpi_values_status ON kpi_values(status);

-- ============================================================
-- 9. USERS - System Users
-- ============================================================

CREATE TABLE users (
    -- Primary Key
    user_id SERIAL PRIMARY KEY,
    
    -- Credentials
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    
    -- Personal Info
    voornaam VARCHAR(100),
    achternaam VARCHAR(100),
    functie VARCHAR(100),
    
    -- Permissions
    role VARCHAR(50) DEFAULT 'user',
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    laatste_login TIMESTAMP,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT check_user_role CHECK (role IN ('admin', 'manager', 'user', 'readonly'))
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_active ON users(is_active);

-- ============================================================
-- 10. AUDIT_LOG - Change Tracking
-- ============================================================

CREATE TABLE audit_log (
    -- Primary Key
    log_id SERIAL PRIMARY KEY,
    
    -- What Changed
    table_name VARCHAR(100) NOT NULL,
    record_id INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,
    
    -- Changes
    oude_waarden JSONB,
    nieuwe_waarden JSONB,
    
    -- Who & When
    user_id INTEGER REFERENCES users(user_id) ON DELETE SET NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Context
    ip_address VARCHAR(50),
    user_agent TEXT,
    
    -- Constraints
    CONSTRAINT check_action CHECK (action IN ('INSERT', 'UPDATE', 'DELETE'))
);

CREATE INDEX idx_audit_table ON audit_log(table_name, record_id);
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp);
CREATE INDEX idx_audit_user ON audit_log(user_id);
CREATE INDEX idx_audit_action ON audit_log(action);

-- ============================================================
-- TRIGGERS - Automatic Timestamp Updates
-- ============================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply to all tables with updated_at
CREATE TRIGGER update_clubs_updated_at BEFORE UPDATE ON clubs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_trajecten_updated_at BEFORE UPDATE ON trajecten
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_events_updated_at BEFORE UPDATE ON events
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_registrations_updated_at BEFORE UPDATE ON event_registrations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================
-- VIEWS - Useful Pre-calculated Queries
-- ============================================================

-- Complete club overview with counts
CREATE VIEW vw_club_overview AS
SELECT 
    c.*,
    COUNT(DISTINCT t.traject_id) FILTER (WHERE t.status = 'Actief') as actieve_trajecten,
    COUNT(DISTINCT t.traject_id) FILTER (WHERE t.status = 'Afgerond') as afgeronde_trajecten,
    COUNT(DISTINCT er.event_id) as events_totaal,
    COUNT(DISTINCT er.event_id) FILTER (WHERE er.aanwezig = TRUE) as events_aanwezig,
    COUNT(DISTINCT a.activity_id) as totale_activiteiten,
    MAX(a.activity_datum) as laatste_activiteit
FROM clubs c
LEFT JOIN trajecten t ON c.club_id = t.club_id
LEFT JOIN event_registrations er ON c.club_id = er.club_id
LEFT JOIN activities a ON c.club_id = a.club_id
WHERE c.is_active = TRUE
GROUP BY c.club_id;

-- At-risk clubs
CREATE VIEW vw_risk_clubs AS
SELECT 
    c.club_id,
    c.club_name,
    c.gemeente,
    c.plaats,
    c.risk_level,
    c.risk_score,
    c.totaal_leden,
    c.last_contact_date,
    COUNT(t.traject_id) FILTER (WHERE t.status = 'Actief') as actieve_ondersteuning,
    CURRENT_DATE - c.last_contact_date as dagen_geen_contact
FROM clubs c
LEFT JOIN trajecten t ON c.club_id = t.club_id
WHERE c.is_active = TRUE
    AND (
        c.risk_level IN ('High', 'Critical')
        OR c.last_contact_date < CURRENT_DATE - INTERVAL '6 months'
        OR c.totaal_leden < 20
    )
GROUP BY c.club_id
ORDER BY c.risk_score DESC;

-- ============================================================
-- SAMPLE DATA - For Testing
-- ============================================================

-- Insert sample admin user (password: admin123 - CHANGE THIS!)
INSERT INTO users (email, password_hash, voornaam, achternaam, functie, role)
VALUES ('admin@sportfryslan.nl', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5LS2LwHg.oHyS', 'Admin', 'User', 'Administrator', 'admin');

-- Insert sample KPI definitions
INSERT INTO kpi_definitions (kpi_code, kpi_naam, kpi_categorie, eenheid, frequentie)
VALUES 
    ('CLUB_GROWTH', 'Ledengroei', 'Bereik', '%', 'Maandelijks'),
    ('EVENT_ATTENDANCE', 'Eventopkomst', 'Betrokkenheid', '%', 'Per event'),
    ('TRAJECT_SUCCESS', 'Trajectsucces', 'Impact', '%', 'Maandelijks'),
    ('RISK_CLUBS', 'Clubs met risico', 'Risico', 'aantal', 'Wekelijks');

-- ============================================================
-- GRANTS - User Permissions (adjust as needed)
-- ============================================================

-- Create read-only role
CREATE ROLE sportfryslan_readonly;
GRANT CONNECT ON DATABASE sportfryslan TO sportfryslan_readonly;
GRANT USAGE ON SCHEMA public TO sportfryslan_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO sportfryslan_readonly;

-- Create read-write role
CREATE ROLE sportfryslan_readwrite;
GRANT CONNECT ON DATABASE sportfryslan TO sportfryslan_readwrite;
GRANT USAGE ON SCHEMA public TO sportfryslan_readwrite;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO sportfryslan_readwrite;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO sportfryslan_readwrite;

-- ============================================================
-- COMPLETE!
-- ============================================================

-- Verify tables created
SELECT tablename 
FROM pg_tables 
WHERE schemaname = 'public' 
ORDER BY tablename;

-- Show table sizes
SELECT 
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
