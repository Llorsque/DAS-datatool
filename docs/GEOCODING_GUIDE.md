# Geocoding Guide

Complete guide to adding Latitude and Longitude coordinates to your Sport Fryslân club data.

## 📍 Why Geocoding?

The dashboard requires Latitude and Longitude coordinates to display clubs on the map. If your Excel file doesn't have these columns, you need to geocode the addresses.

## 🎯 Two Options

### Option 1: Automated Geocoding (Recommended)

Uses OpenStreetMap's Nominatim service to automatically geocode all addresses.

**Pros:**
- ✅ Free (no API key needed)
- ✅ Automated (run and wait)
- ✅ High accuracy for Dutch addresses
- ✅ Validates coordinates are in Friesland

**Cons:**
- ⏱ Slow (rate limited to 1 req/second)
- ⏱ Takes ~20-30 minutes for 1000 addresses

### Option 2: Google Maps API

Faster and more accurate, but requires API key.

**Pros:**
- ✅ Very accurate
- ✅ Fast (no rate limits)
- ✅ First 200/month free

**Cons:**
- 🔑 Requires Google Cloud account
- 💰 Costs after free tier (~€4/1000 addresses)

---

## 🚀 Automated Geocoding (OpenStreetMap)

### Step 1: Prerequisites

```bash
# Check Python is installed
python3 --version

# Should show: Python 3.x.x
```

### Step 2: Install Requirements

```bash
pip3 install requests openpyxl
```

### Step 3: Prepare Your Data

Make sure your Excel file has these columns:
- **STRAAT (ADHOC)** - Street name
- **HUISNR (ADHOC)** - House number
- **POSTCODE (ADHOC)** - Postcode (e.g., "8605AW")
- **WOONPLAATS (ADHOC)** - City/town name

Place `Test Data Tool.xlsx` in the same folder as the scripts.

### Step 4: Test First (10 Rows)

```bash
cd scripts
python3 geocode_improved.py
```

**Output:**
```
1. "De IJsster"
   Larkstraat 18, 8605 AW Sneek
   📍 53.031800, 5.658100 (city center fallback)

2. "WaterSportvereniging Heeg"  
   Pharshoeke 101, 8621 CW Heeg
   📍 52.893900, 5.592800 (city center fallback)
```

**Check the results:**
- Open `Test Data Tool IMPROVED.xlsx`
- Verify Latitude/Longitude columns have decimal points (not commas)
- Run `quick_check.py` to verify coordinates in Google Maps

### Step 5: Geocode All Addresses

```bash
python3 geocode_full.py
```

**What happens:**
```
🌍 Starting geocoding...
This will take ~20-30 minutes for 1200 addresses

Progress: Row 150/1217
  ✓ Exact: 45 | 📍 City: 102 | ✗ Fail: 3
  ⏱ Elapsed: 5.2min | Remaining: ~18.5min
```

**Leave it running!** Get a coffee ☕

### Step 6: Verify Results

```bash
python3 verify_coordinates.py
```

This creates `verification_map.html` - open it to see all clubs on a map.

**What to check:**
- ✅ All pins are in Friesland
- ✅ Pins are in the correct towns
- ✅ No pins in Utrecht/Amsterdam/other provinces

---

## 🔍 Understanding Results

### Geocoding Success Types

**✓ Exact Address Match**
```
✓ 53.031845, 5.658234 (exact address)
```
Found the precise street address. Most accurate!

**📍 City Center Fallback**
```
📍 53.031800, 5.658100 (city center fallback)
```
Couldn't find exact address, used known city center coordinates.
Still accurate to ~500m - good enough for mapping!

**✗ Failed**
```
✗ FAILED
```
City not in database. Very rare (only for typos or very small villages).

### Typical Success Rates

- **Exact address:** 30-40%
- **City center:** 55-65%
- **Failed:** <5%

**Total success:** 95%+ 🎯

---

## 🛠️ Troubleshooting

### Problem: "Module not found: requests"

```bash
pip3 install requests openpyxl
```

If that fails:
```bash
python3 -m pip install requests openpyxl
```

### Problem: Coordinates Show Commas in Excel

The script stores coordinates as numbers with explicit formatting.
If you still see commas, your Excel is using Dutch locale.

**Fix:** The dashboard handles both! Just upload the file.

Or change Excel settings:
1. File → Options → Advanced
2. Uncheck "Use system separators"
3. Set decimal separator to `.`

### Problem: Wrong Coordinates (Outside Friesland)

The improved script validates all coordinates are in Friesland.
If you still see wrong coords:

1. Check the original address data
2. Look for typos in plaats names
3. Run `verify_coordinates.py` to see which ones are wrong

### Problem: Geocoding is Slow

This is normal! OpenStreetMap limits to 1 request/second.

**Options:**
- ✅ Leave it running overnight
- ✅ Use Google Maps API instead (much faster)
- ✅ Run in batches (script auto-skips already geocoded rows)

### Problem: Script Stops/Crashes

Safe to re-run! The script:
- ✅ Skips already geocoded rows
- ✅ Saves progress continuously
- ✅ Can resume from where it stopped

Just run `python3 geocode_full.py` again.

---

## 📊 Manual Verification

After geocoding, always verify a sample:

### Quick Check (Command Line)

```bash
python3 quick_check.py
```

Shows first 20 with clickable Google Maps links.

### Visual Check (Map)

```bash
python3 verify_coordinates.py
# Open verification_map.html
```

### Manual Spot Checks

Pick 5-10 random clubs and check:

```
Club: "VV Sneek"
Address: Sportlaan 12, 8603 AA Sneek
Coords: 53.031234, 5.654321

→ Paste in Google Maps
→ Verify it's in Sneek
```

---

## 🎯 Best Practices

### Before Geocoding

1. ✅ Clean your data
   - Fix typos in plaats names
   - Remove duplicate spaces
   - Standardize gemeente names

2. ✅ Test first
   - Run `geocode_improved.py` on 10 rows
   - Verify the approach works

3. ✅ Backup your data
   - Keep original Excel file
   - Script creates new file (non-destructive)

### During Geocoding

1. ⏱ Be patient (20-30 minutes is normal)
2. 📊 Watch progress messages
3. ☕ Do something else while it runs

### After Geocoding

1. ✅ Verify results with map
2. ✅ Check success rate (should be >95%)
3. ✅ Spot-check random samples
4. ✅ Upload to dashboard

---

## 🌍 Alternative: Google Maps API

For faster geocoding (if you have 200+ addresses):

### Setup

1. Go to: https://console.cloud.google.com/
2. Create project
3. Enable "Geocoding API"
4. Create API key
5. Edit `geocode_google.py`:
   ```python
   GOOGLE_API_KEY = "your-key-here"
   ```

### Run

```bash
python3 geocode_google.py
```

**Speed:** ~5-10 minutes for 1000 addresses (vs 20-30 with OpenStreetMap)

**Cost:** First 200/month free, then €4 per 1000

---

## 📝 Output File

After successful geocoding, you get:

**File:** `Test Data Tool GEOCODED.xlsx`

**New columns:**
- **L: Latitude** (e.g., 53.031800)
- **M: Longitude** (e.g., 5.658100)

**Format:**
- ✅ Stored as numbers (not text)
- ✅ 6 decimal places
- ✅ Decimal points (not commas)
- ✅ Ready for dashboard upload

---

## ❓ FAQ

**Q: Do I need to geocode every time?**
A: No! Once geocoded, the coordinates are in the Excel file. Just keep that file.

**Q: What if I add new clubs?**
A: Re-run the script. It skips already-geocoded rows and only processes new ones.

**Q: Can I geocode in batches?**
A: Yes! The script auto-skips rows that already have coordinates.

**Q: What if my addresses are incomplete?**
A: The script falls back to city centers. Still works, just less precise.

**Q: Is OpenStreetMap geocoding accurate?**
A: For Dutch addresses with postcodes: very accurate. Usually within 50-100m.

**Q: Can I use offline geocoding?**
A: Not easily. You need an internet connection for geocoding APIs.

---

## 🎉 Summary

1. Install: `pip3 install requests openpyxl`
2. Test: `python3 geocode_improved.py`
3. Run: `python3 geocode_full.py` (wait 20-30 min)
4. Verify: `python3 verify_coordinates.py`
5. Upload to dashboard: Done! 🎯

---

**Need help?** Check the main README or create an issue on GitHub.
