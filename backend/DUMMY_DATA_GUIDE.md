# Dummy Data Reference Guide

## 📊 What Gets Generated

### **500 Clubs** across all 18 gemeenten
- Realistic distribution (more clubs in cities, fewer on islands)
- All sports types (26 different sports)
- Various statuses: Actief, Inactief, Opgeheven
- Risk levels: Low, Medium, High, Critical
- Complete contact info (email, phone, website)
- Member counts (realistic distribution 10-800)
- Founded years (1920-2020)
- Geocoded coordinates

### **~125 Events** (2020-2024, 25 per year)
- 13 different event types
- Workshops, trainings, network meetings
- Realistic attendance (70-95% of registrations)
- Past events marked as "Afgerond"
- Future events marked as "Gepland"

### **~3000 Event Registrations**
- Random clubs attending events
- Attendance tracking
- Evaluation scores (3-5 stars)
- Contact person details

### **~150 Support Trajecten**
- 30% of clubs have had support
- 10 different traject types
- Various statuses: Actief, Afgerond, Gepauzeerd, Geannuleerd
- Duration: 3-18 months
- Success indicators
- Progress tracking (0-100%)
- Budget and hour tracking

### **~2000 Activities** (Timeline)
- 9 different activity types
- Complete timeline for each club
- Linked to events and trajecten
- Follow-up tracking
- Staff member assignments

### **90 Demographic Records**
- All 18 gemeenten
- 5 years of data (2020-2024)
- Population statistics
- Income, unemployment
- Sports participation rates
- CBS source attribution

### **13 Users**
- 1 Admin (full access)
- 3 Managers (edit rights)
- 8 Regular users
- 1 Read-only (board member)

### **6 KPI Definitions**
- Ledengroei (member growth)
- Eventopkomst (event attendance)
- Traject success rate
- Clubs at risk count
- Contact frequency
- Active clubs percentage

---

## 🎲 Data Distribution

### **Clubs per Gemeente:**
```
Leeuwarden:         ~50 clubs (largest city)
Súdwest-Fryslân:    ~60 clubs (most area)
De Fryske Marren:   ~40 clubs
Heerenveen:         ~30 clubs
Smallingerland:     ~25 clubs
Opsterland:         ~20 clubs
... (others)
Vlieland:           ~2 clubs (smallest)
Schiermonnikoog:    ~2 clubs (smallest)
```

### **Club Risk Distribution:**
- Low: ~50%
- Medium: ~30%
- High: ~15%
- Critical: ~5%

### **Club Status:**
- Actief: ~80%
- Inactief: ~15%
- Opgeheven: ~5%

### **Traject Success Rate:**
- Succesvol: ~65%
- Gedeeltelijk: ~25%
- Niet bereikt: ~10%

---

## 🔐 Login Credentials

### Admin Account
```
Email: admin@sportfryslan.nl
Password: admin123
Role: admin (full access)
```

### Manager Accounts (3 total)
```
Email: [firstname].[lastname]@sportfryslan.nl
Password: manager123
Role: manager
Examples:
- jan.devries@sportfryslan.nl
- anna.jansen@sportfryslan.nl
```

### User Accounts (8 total)
```
Email: [firstname].[lastname][N]@sportfryslan.nl
Password: user123
Role: user
```

### Read-only Account
```
Email: bestuur@sportfryslan.nl
Password: readonly123
Role: readonly
```

---

## 📅 Time Periods Covered

### Events
- **2020**: ~25 events
- **2021**: ~25 events
- **2022**: ~25 events
- **2023**: ~25 events
- **2024**: ~25 events (some future dates)

### Trajecten
- Started between 2020 and now
- Duration: 3-18 months each
- Mix of completed, active, paused

### Activities
- Spread across 5 years (2020-2024)
- 5-30 activities per club
- Recent activity weighted towards present

### Demographics
- Annual data 2020, 2021, 2022, 2023, 2024
- Shows population trends
- Economic indicators

---

## 🧪 Testing Scenarios

With this data you can test:

### **Basic Queries**
- List all clubs
- Filter by gemeente
- Filter by sport
- Filter by risk level
- Search by name

### **Analytics**
- Total members across all clubs
- Clubs per gemeente
- Sport type distribution
- Risk analysis
- Growth trends

### **Event Management**
- Upcoming events
- Past event attendance
- Registration tracking
- Participation rates by gemeente
- Event evaluation scores

### **Traject Tracking**
- Active support processes
- Completed trajecten
- Success rates
- Time tracking
- Budget monitoring

### **Timeline Analysis**
- Club activity history
- Last contact dates
- Follow-up management
- Staff workload

### **Demographic Comparison**
- Population vs. club count
- Income vs. sports participation
- Age distribution analysis
- Trend identification

### **Risk Monitoring**
- High-risk clubs identification
- Risk score calculations
- Early warning indicators
- Intervention tracking

---

## 🎯 Example Test Queries

### Via API:

```bash
# Get all high-risk clubs
curl http://localhost:5000/api/clubs?risk_level=High \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get Leeuwarden statistics
curl http://localhost:5000/api/stats/by-gemeente \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get events from 2024
curl http://localhost:5000/api/events \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get active trajecten
curl http://localhost:5000/api/trajecten?status=Actief \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Via PostgreSQL:

```sql
-- Clubs at risk in Leeuwarden
SELECT club_name, risk_score, totaal_leden
FROM clubs
WHERE gemeente = 'Leeuwarden' 
  AND risk_level IN ('High', 'Critical')
ORDER BY risk_score DESC;

-- Event attendance over time
SELECT 
  EXTRACT(YEAR FROM event_datum) as jaar,
  COUNT(*) as aantal_events,
  AVG(aantal_aanwezig::float / NULLIF(aantal_registraties, 0) * 100) as opkomst_pct
FROM events
WHERE status = 'Afgerond'
GROUP BY jaar
ORDER BY jaar;

-- Traject success by type
SELECT 
  traject_type,
  COUNT(*) as totaal,
  COUNT(*) FILTER (WHERE succes_indicator = 'Succesvol') as succesvol,
  ROUND(100.0 * COUNT(*) FILTER (WHERE succes_indicator = 'Succesvol') / COUNT(*), 1) as succes_pct
FROM trajecten
WHERE status = 'Afgerond'
GROUP BY traject_type
ORDER BY succes_pct DESC;

-- Most active clubs (timeline)
SELECT 
  c.club_name,
  c.gemeente,
  COUNT(a.activity_id) as aantal_activiteiten
FROM clubs c
LEFT JOIN activities a ON c.club_id = a.club_id
WHERE c.is_active = TRUE
GROUP BY c.club_id
ORDER BY aantal_activiteiten DESC
LIMIT 20;

-- Population vs clubs ratio
SELECT 
  d.gemeente,
  d.totale_bevolking,
  COUNT(c.club_id) as aantal_clubs,
  ROUND(d.totale_bevolking::numeric / NULLIF(COUNT(c.club_id), 0), 0) as inwoners_per_club
FROM demographics d
LEFT JOIN clubs c ON d.gemeente = c.gemeente AND c.is_active = TRUE
WHERE d.jaar = 2024
GROUP BY d.gemeente, d.totale_bevolking
ORDER BY inwoners_per_club;
```

---

## 📈 Expected Statistics

After generation, you should see approximately:

- **500 active clubs**
- **18 gemeenten** represented
- **26 different sports**
- **125 events** over 5 years
- **3000+ event registrations**
- **150 support trajecten**
- **2000+ timeline activities**
- **90 demographic data points**
- **13 system users**
- **6 KPI definitions**

---

## 🔄 Re-generating Data

To regenerate fresh data:

```bash
# 1. Clear existing data (CAUTION!)
psql -U sportfryslan_user -d sportfryslan << EOF
TRUNCATE clubs, events, event_registrations, trajecten, 
         activities, demographics CASCADE;
EOF

# 2. Re-run generator
python backend/generate_dummy_data.py
```

⚠️ **Warning:** This will delete ALL data and create fresh dummy data!

---

## 💡 Tips for Testing

1. **Start with simple queries** - Get familiar with the data
2. **Use different user roles** - Test permissions
3. **Check date ranges** - Verify 5-year spread
4. **Test edge cases** - Empty gemeenten, high-risk clubs
5. **Verify relationships** - Clubs → Events → Registrations
6. **Check calculations** - KPIs, percentages, aggregates
7. **Test timeline** - Activity history per club
8. **Compare demographics** - Population vs. clubs

---

## 🎓 Learning Opportunities

This dummy data lets you learn:

- PostgreSQL queries (JOINs, aggregations, CTEs)
- REST API usage (filtering, pagination)
- Data analysis (trends, patterns)
- Dashboard design (visualizations)
- Risk assessment (scoring algorithms)
- Process tracking (trajecten lifecycle)
- KPI definition (business metrics)

---

**Enjoy exploring the data!** 🚀
