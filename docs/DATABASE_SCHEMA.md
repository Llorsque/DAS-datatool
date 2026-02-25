# Sport Fryslân - Database Schema Design
## Design Thinking Phase: Define & Ideate

**Date:** February 25, 2026  
**Phase:** 1 - Data Model Foundation  
**Designer:** Claude AI + Sport Fryslân Team  
**Status:** Draft for Review

---

## 🎯 Purpose

This document defines the database structure for the Sport Fryslân Club Management & Analytics System. This is the foundation that will enable:
- Real-time data updates
- Historical tracking
- Process monitoring (trajecten)
- Event management
- KPI calculation
- Risk analysis

---

## 📊 Core Entities (Tables)

### 1. **CLUBS** (Master Table)
The central entity - everything connects to clubs.

```sql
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
    sport_bond VARCHAR(100),  -- KNVB, KNLTB, etc.
    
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
    status VARCHAR(50) DEFAULT 'Actief',  -- Actief, Inactief, Opgeheven
    risk_level VARCHAR(20),  -- Low, Medium, High, Critical
    risk_score INTEGER DEFAULT 0,  -- Calculated 0-100
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_contact_date DATE,
    
    -- Soft Delete
    deleted_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Notes
    notes TEXT
);

-- Indexes for performance
CREATE INDEX idx_clubs_gemeente ON clubs(gemeente);
CREATE INDEX idx_clubs_sport ON clubs(sport_type);
CREATE INDEX idx_clubs_status ON clubs(status);
CREATE INDEX idx_clubs_risk ON clubs(risk_level);
CREATE INDEX idx_clubs_location ON clubs(latitude, longitude);
```

**Why this structure?**
- ✅ All current Excel data fits
- ✅ Room for expansion (risk scoring, timestamps)
- ✅ Soft delete preserves history
- ✅ Indexes for fast filtering

---

### 2. **TRAJECTEN** (Support Processes)
Tracks long-term support programs for clubs.

```sql
CREATE TABLE trajecten (
    -- Primary Key
    traject_id SERIAL PRIMARY KEY,
    
    -- Link to Club
    club_id INTEGER NOT NULL REFERENCES clubs(club_id),
    
    -- Traject Details
    traject_naam VARCHAR(200) NOT NULL,
    traject_type VARCHAR(100) NOT NULL,  -- Accommodatie, Financieel, Bestuurlijk, etc.
    categorie VARCHAR(100),  -- Sub-classification
    
    -- Status & Timeline
    status VARCHAR(50) DEFAULT 'Actief',  -- Actief, Afgerond, Gepauzeerd, Geannuleerd
    start_datum DATE NOT NULL,
    geplande_eind_datum DATE,
    werkelijke_eind_datum DATE,
    
    -- Resources
    verantwoordelijke VARCHAR(200),  -- Staff member
    budget DECIMAL(10,2),
    uren_geschat INTEGER,
    uren_werkelijk INTEGER,
    
    -- Goals & Outcomes
    doelstelling TEXT,
    verwacht_resultaat TEXT,
    werkelijk_resultaat TEXT,
    succes_indicator VARCHAR(50),  -- Succesvol, Gedeeltelijk, Niet bereikt
    
    -- Progress Tracking
    voortgang_percentage INTEGER DEFAULT 0,  -- 0-100
    laatste_update DATE,
    volgende_actie TEXT,
    volgende_actie_datum DATE,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Notes
    opmerkingen TEXT
);

CREATE INDEX idx_trajecten_club ON trajecten(club_id);
CREATE INDEX idx_trajecten_status ON trajecten(status);
CREATE INDEX idx_trajecten_type ON trajecten(traject_type);
CREATE INDEX idx_trajecten_datum ON trajecten(start_datum, geplande_eind_datum);
```

**Why this structure?**
- ✅ One-to-many: One club can have multiple trajecten
- ✅ Tracks timeline (planned vs actual)
- ✅ Progress monitoring
- ✅ Outcome measurement

---

### 3. **EVENTS** (Meetings, Sessions, Activities)
All events organized by Sport Fryslân.

```sql
CREATE TABLE events (
    -- Primary Key
    event_id SERIAL PRIMARY KEY,
    
    -- Event Details
    event_naam VARCHAR(200) NOT NULL,
    event_type VARCHAR(100) NOT NULL,  -- Bijeenkomst, Workshop, Training, etc.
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
    status VARCHAR(50) DEFAULT 'Gepland',  -- Gepland, Bevestigd, Afgerond, Geannuleerd
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Notes
    notes TEXT
);

CREATE INDEX idx_events_datum ON events(event_datum);
CREATE INDEX idx_events_type ON events(event_type);
CREATE INDEX idx_events_status ON events(status);
```

---

### 4. **EVENT_REGISTRATIONS** (Club Participation)
Links clubs to events - tracks who registered and attended.

```sql
CREATE TABLE event_registrations (
    -- Primary Key
    registration_id SERIAL PRIMARY KEY,
    
    -- Foreign Keys
    event_id INTEGER NOT NULL REFERENCES events(event_id),
    club_id INTEGER NOT NULL REFERENCES clubs(club_id),
    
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
    evaluatie_score INTEGER,  -- 1-5 stars
    evaluatie_opmerkingen TEXT,
    
    -- Status
    status VARCHAR(50) DEFAULT 'Geregistreerd',  -- Geregistreerd, Bevestigd, Geannuleerd, Aanwezig
    annulering_reden TEXT,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Unique constraint: one club per event
    UNIQUE(event_id, club_id)
);

CREATE INDEX idx_registrations_event ON event_registrations(event_id);
CREATE INDEX idx_registrations_club ON event_registrations(club_id);
CREATE INDEX idx_registrations_aanwezig ON event_registrations(aanwezig);
```

**Why this structure?**
- ✅ Many-to-many relationship (clubs ↔ events)
- ✅ Tracks registration + actual attendance
- ✅ Historical record of all interactions
- ✅ Enables participation analysis

---

### 5. **ACTIVITIES** (Timeline / History Log)
Tracks ALL interactions with clubs - creates a complete history.

```sql
CREATE TABLE activities (
    -- Primary Key
    activity_id SERIAL PRIMARY KEY,
    
    -- Link to Club
    club_id INTEGER NOT NULL REFERENCES clubs(club_id),
    
    -- Activity Details
    activity_type VARCHAR(100) NOT NULL,  -- Email, Telefoongesprek, Bezoek, Event, Traject, etc.
    activity_datum DATE NOT NULL,
    activity_tijd TIME,
    
    -- Description
    titel VARCHAR(200) NOT NULL,
    beschrijving TEXT,
    
    -- Links to Other Entities
    event_id INTEGER REFERENCES events(event_id),
    traject_id INTEGER REFERENCES trajecten(traject_id),
    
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
```

**Why this structure?**
- ✅ Complete timeline for each club
- ✅ Links to events and trajecten
- ✅ Follow-up tracking
- ✅ Staff accountability

---

### 6. **DEMOGRAPHICS** (External Data)
CBS demographic data per gemeente for analysis.

```sql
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
    
    -- Sports Participation (if available)
    sportdeelname_percentage DECIMAL(5,2),
    aantal_sportverenigingen INTEGER,
    
    -- Timestamps
    data_datum DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    bron VARCHAR(200),  -- CBS, gemeente, etc.
    
    -- Unique constraint
    UNIQUE(gemeente, jaar)
);

CREATE INDEX idx_demographics_gemeente ON demographics(gemeente);
CREATE INDEX idx_demographics_jaar ON demographics(jaar);
```

**Why this structure?**
- ✅ Historical demographic trends
- ✅ Compare clubs vs population
- ✅ Risk analysis (population decline = club risk?)

---

### 7. **KPI_DEFINITIONS** (Metric Definitions)
Defines all KPIs and how to calculate them.

```sql
CREATE TABLE kpi_definitions (
    -- Primary Key
    kpi_id SERIAL PRIMARY KEY,
    
    -- KPI Details
    kpi_code VARCHAR(50) UNIQUE NOT NULL,
    kpi_naam VARCHAR(200) NOT NULL,
    kpi_categorie VARCHAR(100),  -- Bereik, Kwaliteit, Impact, Risico
    
    -- Calculation
    berekening_methode TEXT,  -- SQL query or formula
    eenheid VARCHAR(50),  -- %, aantal, euro, etc.
    
    -- Targets
    doel_waarde DECIMAL(10,2),
    minimum_waarde DECIMAL(10,2),
    maximum_waarde DECIMAL(10,2),
    
    -- Thresholds
    groen_threshold DECIMAL(10,2),  -- Good
    geel_threshold DECIMAL(10,2),   -- Warning
    rood_threshold DECIMAL(10,2),   -- Critical
    
    -- Metadata
    actief BOOLEAN DEFAULT TRUE,
    frequentie VARCHAR(50),  -- Dagelijks, Wekelijks, Maandelijks, etc.
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### 8. **KPI_VALUES** (Calculated KPI Values)
Stores calculated KPI values over time.

```sql
CREATE TABLE kpi_values (
    -- Primary Key
    value_id SERIAL PRIMARY KEY,
    
    -- Links
    kpi_id INTEGER NOT NULL REFERENCES kpi_definitions(kpi_id),
    club_id INTEGER REFERENCES clubs(club_id),  -- NULL for organization-wide KPIs
    gemeente VARCHAR(100),  -- NULL if club-specific
    
    -- Value
    waarde DECIMAL(10,2) NOT NULL,
    status VARCHAR(20),  -- Groen, Geel, Rood
    
    -- Period
    periode_start DATE NOT NULL,
    periode_eind DATE NOT NULL,
    
    -- Calculation
    berekend_op TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    berekening_details JSONB,  -- Store calculation breakdown
    
    -- Unique constraint
    UNIQUE(kpi_id, club_id, gemeente, periode_start)
);

CREATE INDEX idx_kpi_values_kpi ON kpi_values(kpi_id);
CREATE INDEX idx_kpi_values_club ON kpi_values(club_id);
CREATE INDEX idx_kpi_values_periode ON kpi_values(periode_start);
CREATE INDEX idx_kpi_values_status ON kpi_values(status);
```

**Why this structure?**
- ✅ Historical KPI tracking
- ✅ Club-level and organization-level metrics
- ✅ Automated threshold alerts
- ✅ Trend analysis

---

### 9. **USERS** (System Users)
Staff members who use the system.

```sql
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
    role VARCHAR(50) DEFAULT 'user',  -- admin, manager, user, readonly
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    laatste_login TIMESTAMP,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
```

---

### 10. **AUDIT_LOG** (Change Tracking)
Tracks all changes for accountability.

```sql
CREATE TABLE audit_log (
    -- Primary Key
    log_id SERIAL PRIMARY KEY,
    
    -- What Changed
    table_name VARCHAR(100) NOT NULL,
    record_id INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,  -- INSERT, UPDATE, DELETE
    
    -- Changes
    oude_waarden JSONB,
    nieuwe_waarden JSONB,
    
    -- Who & When
    user_id INTEGER REFERENCES users(user_id),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Context
    ip_address VARCHAR(50),
    user_agent TEXT
);

CREATE INDEX idx_audit_table ON audit_log(table_name, record_id);
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp);
CREATE INDEX idx_audit_user ON audit_log(user_id);
```

**Why this structure?**
- ✅ Complete change history
- ✅ Accountability
- ✅ Can undo changes
- ✅ Security audit trail

---

## 🔗 Relationships (Entity-Relationship Diagram)

```
CLUBS (1) ──────< (M) TRAJECTEN
  │
  │ (1)
  │
  ├──────< (M) EVENT_REGISTRATIONS ──────> (1) EVENTS
  │
  │ (1)
  │
  ├──────< (M) ACTIVITIES
  │
  │ (1)
  │
  └──────< (M) KPI_VALUES ──────> (1) KPI_DEFINITIONS

DEMOGRAPHICS (external reference by gemeente)

USERS ──────< (M) ACTIVITIES (created_by)
  │
  └──────< (M) AUDIT_LOG
```

**Legend:**
- (1) = One
- (M) = Many
- < = One-to-Many relationship

---

## 📈 Example Queries

### Get complete club profile:
```sql
SELECT 
    c.*,
    COUNT(DISTINCT t.traject_id) as actieve_trajecten,
    COUNT(DISTINCT er.event_id) as events_dit_jaar,
    COUNT(DISTINCT a.activity_id) as totale_activiteiten,
    MAX(a.activity_datum) as laatste_contact
FROM clubs c
LEFT JOIN trajecten t ON c.club_id = t.club_id AND t.status = 'Actief'
LEFT JOIN event_registrations er ON c.club_id = er.club_id 
    AND er.created_at >= '2026-01-01'
LEFT JOIN activities a ON c.club_id = a.club_id
WHERE c.club_id = 123
GROUP BY c.club_id;
```

### Get clubs at risk:
```sql
SELECT 
    c.club_name,
    c.gemeente,
    c.risk_level,
    c.totaal_leden,
    c.last_contact_date,
    COUNT(t.traject_id) as actieve_ondersteuning
FROM clubs c
LEFT JOIN trajecten t ON c.club_id = t.club_id AND t.status = 'Actief'
WHERE c.risk_level IN ('High', 'Critical')
    OR c.last_contact_date < CURRENT_DATE - INTERVAL '6 months'
    OR c.totaal_leden < 20
GROUP BY c.club_id
ORDER BY c.risk_score DESC;
```

### Event participation analysis:
```sql
SELECT 
    e.event_naam,
    e.event_datum,
    e.aantal_registraties,
    e.aantal_aanwezig,
    ROUND(100.0 * e.aantal_aanwezig / NULLIF(e.aantal_registraties, 0), 2) as opkomst_percentage,
    COUNT(DISTINCT c.gemeente) as gemeenten_vertegenwoordigd
FROM events e
LEFT JOIN event_registrations er ON e.event_id = er.event_id
LEFT JOIN clubs c ON er.club_id = c.club_id
WHERE e.event_datum >= '2026-01-01'
GROUP BY e.event_id
ORDER BY e.event_datum DESC;
```

---

## 🔄 Migration Plan

### From Current Excel to Database:

**Phase 1: Initial Import**
1. Import existing club data → CLUBS table
2. Validate all coordinates
3. Set initial status = 'Actief'

**Phase 2: Historical Data**
1. Import past events → EVENTS
2. Create registrations → EVENT_REGISTRATIONS
3. Generate activity timeline → ACTIVITIES

**Phase 3: Current Processes**
1. Import active trajecten → TRAJECTEN
2. Set up KPI definitions → KPI_DEFINITIONS
3. Calculate initial KPIs → KPI_VALUES

---

## ✅ Data Quality Rules

### Required Validations:
- ✅ Club name must be unique
- ✅ Coordinates must be in Friesland (52.7-53.6, 5.0-6.5)
- ✅ Email format validation
- ✅ Postcode format: 4 digits + 2 letters
- ✅ KVK number format: 8 digits
- ✅ Status must be from allowed list
- ✅ Dates: start_datum < eind_datum

### Automatic Calculations:
- ✅ risk_score calculated from multiple factors
- ✅ aantal_registraties updated on new registration
- ✅ voortgang_percentage in trajecten
- ✅ updated_at timestamp on every change

---

## 📝 Next Steps

1. **Review this schema** with Sport Fryslân team
2. **Define KPIs** - which metrics matter most?
3. **Set up PostgreSQL database**
4. **Build API layer** (Python Flask/FastAPI)
5. **Connect dashboard** to live data

---

## 📊 Design Decisions Log

| Decision | Rationale | Date |
|----------|-----------|------|
| PostgreSQL over MySQL | Better JSON support, better for analytics | 2026-02-25 |
| Soft deletes (deleted_at) | Preserve history, never lose data | 2026-02-25 |
| Separate activities table | Complete club timeline | 2026-02-25 |
| JSONB for audit log | Flexible schema for change tracking | 2026-02-25 |
| Risk score 0-100 | Easy to understand, visualize | 2026-02-25 |

---

**Document Status:** Draft v1.0  
**Next Review:** After team feedback  
**Authors:** Claude AI + Sport Fryslân
