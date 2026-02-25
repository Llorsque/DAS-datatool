# Quick Start Guide

Get the Sport Fryslân dashboard running in 5 minutes!

## ⚡ Super Quick Start (No Setup)

1. **Open `index.html` in your browser**
   - Double-click `index.html`
   - Or drag it into Chrome/Firefox/Safari

2. **Upload your Excel file**
   - Click "📂 Upload Excel bestand"
   - Select your geocoded Excel file
   - Done! 🎉

## 📋 Don't Have Coordinates Yet?

If your Excel file doesn't have Latitude/Longitude columns:

### Mac/Linux:
```bash
cd scripts
pip3 install requests openpyxl
python3 geocode_full.py
```

### Windows:
```bash
cd scripts
pip install requests openpyxl
python geocode_full.py
```

Wait 20-30 minutes, then upload the output file to the dashboard.

## 🌐 Run as Web Server (Optional)

For team access or development:

```bash
# Python
python3 -m http.server 8080

# Node.js
npx http-server -p 8080

# Then open: http://localhost:8080
```

## 📊 Expected Data Format

Your Excel file needs these columns:
- **NAAM (ADHOC)** - Club name
- **SPORT** - Sport type  
- **GEMEENTE** - Municipality
- **WOONPLAATS (ADHOC)** - City/town
- **Latitude** - Decimal coordinates (e.g., 53.031800)
- **Longitude** - Decimal coordinates (e.g., 5.658100)

See `README.md` for complete column list.

## ❓ Need Help?

- **Geocoding:** Read `docs/GEOCODING_GUIDE.md`
- **Customization:** Read `docs/CUSTOMIZATION.md`
- **Full docs:** Read `README.md`

## 🎯 Next Steps

1. ✅ Try the dashboard with sample data
2. ✅ Geocode your real data (`scripts/geocode_full.py`)
3. ✅ Upload and explore
4. ✅ Customize colors/filters (see `docs/CUSTOMIZATION.md`)
5. ✅ Deploy to GitHub Pages or internal server

---

**That's it!** You're ready to go. 🚀
