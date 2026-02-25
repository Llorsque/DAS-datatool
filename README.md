# Sport Fryslân - Clubondersteuning Dashboard

Interactive data visualization dashboard for Sport Fryslân sports clubs across Friesland province, Netherlands.

![Dashboard Preview](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![License](https://img.shields.io/badge/License-MIT-blue)

## 🎯 Features

- **📊 Interactive Dashboard** - Real-time filtering and statistics
- **🗺️ Map Visualization** - Leaflet-based map with club locations
- **🎨 Color-Coded Gemeenten** - Each municipality has its own color
- **📈 Dynamic Charts** - Sport distribution and statistics
- **📂 Excel Upload** - Drag & drop Excel file support OR connect to API
- **🔍 Multi-Filter System** - Filter by sport, gemeente, and plaats
- **🔌 REST API Backend** - Python Flask API for data management
- **🗄️ PostgreSQL Database** - Production-ready data storage
- **🔐 Authentication** - JWT-based user authentication
- **📊 KPI Tracking** - Define and monitor key performance indicators
- **🎯 Process Management** - Track support trajecten (ondersteuningstrajecten)
- **⏱️ Real-time Updates** - Timestamps on all data changes
- **📝 Audit Trail** - Complete history of all changes
- **🔍 Risk Monitoring** - Automatic risk scoring for clubs

## 🚀 Quick Start

### Option 1: Frontend Only (Dashboard with Excel Upload)

1. Download this repository
2. Open `index.html` in your web browser
3. Click "Upload Excel bestand" and select your data file
4. Done! 🎉

### Option 2: Full System (Backend + Database + Dashboard)

**Complete production system with API and database**

1. **Set up PostgreSQL database:**
   ```bash
   cd database
   psql -U postgres -f schema.sql
   ```

2. **Install and run backend API:**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your database credentials
   python import_data.py path/to/your/data.xlsx
   python app.py
   ```

3. **Open dashboard:**
   ```bash
   python3 -m http.server 8080
   # Open http://localhost:8080
   ```

**See [SETUP_GUIDE.md](SETUP_GUIDE.md) for complete instructions**

### Option 3: Web Server (For Teams)

```bash
# Using Python
python3 -m http.server 8080

# Using Node.js
npx http-server -p 8080

# Then open: http://localhost:8080
```

### Option 3: Deploy to GitHub Pages

1. Push this repo to GitHub
2. Go to Settings → Pages
3. Select branch: `main`, folder: `/` (root)
4. Your dashboard will be live at: `https://yourusername.github.io/repo-name`

## 📋 Data Requirements

### Excel File Format

Your Excel file should have these columns:

| Column | Name | Required | Example |
|--------|------|----------|---------|
| A | KVK | Optional | 40001374 |
| B | AFAS ID | Optional | 2001193 |
| C | NAAM (ADHOC) | ✓ Yes | "De IJsster" |
| D | SPORT | ✓ Yes | schaatsen |
| E | STRAAT (ADHOC) | ✓ Yes | Larkstraat |
| F | HUISNR (ADHOC) | ✓ Yes | 18 |
| G | HUISNRTOEV (ADHOC) | Optional | A |
| H | POSTCODE (ADHOC) | ✓ Yes | 8605AW |
| I | WOONPLAATS (ADHOC) | ✓ Yes | Sneek |
| J | POSTADRES (AFAS) | Optional | Full address |
| K | GEMEENTE | ✓ Yes | Súdwest-Fryslân |
| L | Latitude | ✓ Yes | 53.031800 |
| M | Longitude | ✓ Yes | 5.658100 |

**Important:** Latitude and Longitude columns are required for map visualization.

## 🗺️ Geocoding Your Data

If your Excel file doesn't have Latitude/Longitude columns yet:

### Step 1: Install Requirements

```bash
pip install requests openpyxl
```

### Step 2: Run Geocoding Script

```bash
cd scripts
python3 geocode_full.py
```

This will:
- ✅ Add Latitude and Longitude columns
- ✅ Geocode all addresses using OpenStreetMap
- ✅ Validate coordinates are in Friesland
- ✅ Use known city centers as fallback
- ✅ Takes ~20-30 minutes for 1000+ addresses

### Step 3: Verify Results

```bash
python3 verify_coordinates.py
```

Opens an interactive map to visually check all geocoded locations.

## 📁 Project Structure

```
sport_fryslan_dashboard/
├── index.html                      # Frontend dashboard (standalone)
├── SETUP_GUIDE.md                  # Complete setup instructions
├── README.md                       # This file
├── QUICKSTART.md                   # 5-minute quick start
├── LICENSE                         # MIT License
├── .gitignore                      # Git ignore rules
│
├── backend/                        # Backend API (Python Flask)
│   ├── app.py                     # Main Flask application
│   ├── import_data.py             # Excel to PostgreSQL import
│   ├── requirements.txt           # Python dependencies
│   └── .env.example               # Environment config template
│
├── database/                       # Database schema
│   └── schema.sql                 # PostgreSQL database schema
│
├── scripts/                        # Python utilities
│   ├── geocode_full.py           # Geocode all addresses
│   ├── geocode_improved.py       # Test geocoding (10 rows)
│   ├── verify_coordinates.py     # Visual verification
│   └── quick_check.py            # Manual coordinate check
│
└── docs/                           # Documentation
    ├── DATABASE_SCHEMA.md         # Complete data model
    ├── GEOCODING_GUIDE.md         # Geocoding tutorial
    ├── CUSTOMIZATION.md           # Dashboard customization
    └── DESIGN_THINKING_JOURNAL.md # Process documentation
```

## 🎨 Supported Gemeenten (18)

The dashboard supports all 18 Friesland municipalities:

**Mainland:**
- Leeuwarden
- Súdwest-Fryslân
- De Fryske Marren
- Heerenveen
- Smallingerland
- Opsterland
- Achtkarspelen
- Tytsjerksteradiel
- Dantumadiel
- Waadhoeke
- Harlingen
- Noardeast-Fryslân
- Ooststellingwerf
- Weststellingwerf

**Wadden Islands:**
- Vlieland
- Terschelling
- Ameland
- Schiermonnikoog

Each gemeente has a unique color on the map!

## 🛠️ Customization

### Change Colors

Edit `index.html`, find the `GEMEENTEN` array:

```javascript
const GEMEENTEN=[
  {n:"Leeuwarden",c:"#e74c3c"},  // ← Change this hex color
  {n:"Sneek",c:"#1abc9c"},
  // ...
];
```

### Add More Filters

1. Add a new `<select>` in the filters section
2. Add corresponding `fillDrop()` call
3. Add filter ID to the filter array

See `docs/CUSTOMIZATION.md` for detailed instructions.

## 📊 Dashboard Features

### Overview Module
- Total clubs count
- Sport type distribution
- Gemeente statistics
- Interactive bar charts

### Locaties (Map) Module
- Interactive Leaflet map
- Color-coded pins per gemeente
- Click pins for club details
- Filter by sport, gemeente, plaats
- Legend with clickable gemeente names

### Filter System
- Real-time data filtering
- Multiple simultaneous filters
- Reset button to clear all filters
- Synced between overview and map

## 🔧 Technical Details

### Dependencies (CDN - No Install Needed)
- **Leaflet 1.9.4** - Map visualization
- **XLSX.js 0.18.5** - Excel file parsing
- **Chart.js 4.4.1** - Bar charts
- **DM Sans Font** - Google Fonts

### Browser Support
- ✅ Chrome/Edge (Recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Mobile browsers

### Data Processing
- Client-side only (no server needed)
- Excel parsed in browser
- ~1000 rows loads in <1 second
- All data stays local (no external uploads)

## 📝 License

MIT License - Feel free to use and modify!

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📞 Support

For issues or questions:
- Create an issue on GitHub
- Check `docs/` folder for detailed guides

## 🎉 Credits

Built for Sport Fryslân
Developed with ❤️ using Claude AI

---

**Last Updated:** February 2026
**Version:** 1.0.0
