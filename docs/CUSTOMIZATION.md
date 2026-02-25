# Dashboard Customization Guide

Learn how to customize the Sport Fryslân dashboard for your needs.

## 🎨 Changing Colors

### Gemeente Colors

Each of the 18 Friesland municipalities has a unique color. To change them:

**Location:** `index.html` → JavaScript section → `GEMEENTEN` array

```javascript
const GEMEENTEN=[
  {n:"Leeuwarden",c:"#e74c3c"},        // Red
  {n:"Achtkarspelen",c:"#1abc9c"},     // Turquoise
  {n:"Harlingen",c:"#e91e63"},         // Pink
  // ... etc
];
```

**Change the hex color:**
```javascript
{n:"Leeuwarden",c:"#3498db"},  // ← Change to blue
```

**Find colors:** https://htmlcolorcodes.com/

### Brand Colors

Change the main theme colors at the top of the `<style>` section:

```css
:root{
  --gd:#1a4a2e;  /* Dark green - sidebar */
  --gm:#2d6e47;  /* Mid green - active items */
  --ga:#3a9e5f;  /* Accent green - buttons */
  --gl:#e8f5ee;  /* Light green - backgrounds */
}
```

---

## 📊 Adding New Filters

### Step 1: Add HTML Select Element

Find the filters section in `index.html`:

```html
<div class="filters">
  <select class="fs" id="fSport" onchange="applyF()">...</select>
  <select class="fs" id="fBond"  onchange="applyF()">...</select>
  
  <!-- ADD YOUR NEW FILTER HERE -->
  <select class="fs" id="fAccom" onchange="applyF()">
    <option value="">Accommodatie</option>
  </select>
</div>
```

### Step 2: Register Column in getCols()

```javascript
function getCols(data){
  const c=Object.keys(data[0]||{});
  return{
    naam:   dc(c,/^naam.*adhoc/i)||dc(c,/^naam$/i),
    sport:  dc(c,/^sport$/i),
    gem:    dc(c,/^gemeente$/i),
    
    // ADD YOUR COLUMN HERE
    accom:  dc(c,/accommodat/i),  // Matches column with "accommodat" in name
  };
}
```

### Step 3: Populate Filter Options

```javascript
function fillAllFilters(data){
  const c=getCols(data);
  fillDrop('fSport',data,c.sport,'Sport / Type');
  fillDrop('fGem',data,c.gem,'Gemeente');
  
  // ADD YOUR FILTER HERE
  fillDrop('fAccom',data,c.accom,'Accommodatie');
}
```

### Step 4: Include in Filter Logic

```javascript
function applyF(){
  filt=raw.filter(row=>
    ['fSport','fGem','fPlaats','fAccom'].every(id=>{  // ← Add your ID here
      const el=document.getElementById(id);
      return !el.value||String(row[el.dataset.col])===el.value;
    })
  );
  renderOv(filt);
}
```

### Step 5: Add Reset Logic

```javascript
function resetF(){
  ['fSport','fGem','fPlaats','fAccom'].forEach(id=>  // ← Add your ID here
    document.getElementById(id).value=''
  );
  filt=raw;
  renderOv(filt);
}
```

---

## 📈 Adding New KPI Tiles

KPI tiles are the statistic boxes in the overview.

**Location:** `renderOv()` function → `grid` section

```javascript
<div class="kpi">
  <div class="kl">Tile Label</div>          <!-- Small gray text -->
  <div class="kv">123</div>                 <!-- Big number -->
  <div class="ks">Description</div>         <!-- Small caption -->
  <div class="ki">🏆</div>                  <!-- Icon (emoji) -->
</div>
```

### Example: Add "Clubs with Website" Tile

```javascript
<div class="kpi">
  <div class="kl">Met website</div>
  <div class="kv">${cnt(c.website,v=>v!=='')}</div>
  <div class="ks">Hebben website</div>
  <div class="ki">🌐</div>
</div>
```

### Highlighted Tile

Add class `hl` for green highlight:

```javascript
<div class="kpi hl">
  <!-- Will have green background -->
</div>
```

---

## 🗺️ Map Customization

### Change Map Starting Position

**Location:** `initMap()` function

```javascript
lmap=L.map('map',{preferCanvas:true}).setView([53.05,5.85],9);
//                                              ↑Lat  ↑Lon   ↑Zoom
```

### Change Map Tiles (Background)

Replace OpenStreetMap with another tile provider:

```javascript
// Current (OpenStreetMap)
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{
  attribution:'© OpenStreetMap contributors',
  maxZoom:18
}).addTo(lmap);

// Alternative: CartoDB Positron (lighter)
L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png',{
  attribution:'© CartoDB',
  maxZoom:18
}).addTo(lmap);

// Alternative: Satellite (Esri)
L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{
  attribution:'© Esri',
  maxZoom:18
}).addTo(lmap);
```

**More tile providers:** https://leaflet-extras.github.io/leaflet-providers/preview/

### Change Pin Size/Style

**Location:** `updMap()` function

```javascript
const icon=L.divIcon({
  className:'',
  html:`<div style="
    width:11px;           /* ← Change size */
    height:11px;          /* ← Change size */
    border-radius:50%;    /* ← Make square: 0% */
    background:${col};
    border:2px solid rgba(255,255,255,.9);
    box-shadow:0 1px 4px rgba(0,0,0,.4)
  "></div>`,
  iconSize:[11,11],       /* ← Match width/height */
  iconAnchor:[5.5,5.5]    /* ← Half of width/height */
});
```

---

## 🎯 Adding New Sidebar Modules

### Step 1: Add Navigation Item

```html
<nav class="nav">
  <!-- Existing items -->
  <div class="ni" onclick="showMod('analytics',this)">
    <span class="ni-ic">📊</span> Analytics
  </div>
  
  <!-- ADD NEW ITEM HERE -->
  <div class="ni" onclick="showMod('mymodule',this)">
    <span class="ni-ic">🎯</span> My Module
  </div>
</nav>
```

### Step 2: Add Module Content

```html
<div class="main">
  <!-- Existing modules -->
  
  <!-- ADD NEW MODULE HERE -->
  <div class="mod" id="mod-mymodule">
    <div class="ch">
      <div class="ct">My Module Title</div>
    </div>
    
    <!-- Your content here -->
    <div class="grid">
      <div class="kpi">
        <div class="kl">Some Stat</div>
        <div class="kv">42</div>
        <div class="ki">🎯</div>
      </div>
    </div>
  </div>
</div>
```

---

## 📱 Responsive Design

The dashboard is already responsive, but you can adjust breakpoints:

```css
/* Add this in the <style> section */
@media (max-width: 1200px) {
  .grid {
    grid-template-columns: repeat(3, 1fr);  /* 3 columns on smaller screens */
  }
}

@media (max-width: 768px) {
  .grid {
    grid-template-columns: repeat(2, 1fr);  /* 2 columns on tablets */
  }
  
  .sidebar {
    width: 180px;  /* Narrower sidebar */
  }
}

@media (max-width: 480px) {
  .grid {
    grid-template-columns: 1fr;  /* Single column on mobile */
  }
}
```

---

## 🔤 Changing Text/Labels

### Dashboard Title

```html
<div class="logo">
  <div class="logo-t">Your Organization Name</div>
  <div class="logo-s">Tagline Here</div>
</div>
```

### Filter Labels

```javascript
fillDrop('fSport',data,c.sport,'Your Label Here');
```

### Button Text

```html
<button class="ubtn" onclick="...">
  📂 Your Button Text
</button>
```

---

## 📊 Chart Customization

### Change Chart Colors

**Location:** `renderChart()` function

```javascript
datasets:[{
  label:'Clubs',
  data:s.map(e=>e[1]),
  backgroundColor:'#2d6e47',  // ← Change bar color
  borderRadius:6              // ← Rounded corners
}]
```

### Change Chart Type

```javascript
chart=new Chart(ctx,{
  type:'bar',  // ← Change to: 'line', 'pie', 'doughnut'
  // ...
});
```

### Show More Bars

```javascript
const s=Object.entries(m).sort((a,b)=>b[1]-a[1]).slice(0,12);
//                                                        ↑ Change from 12 to 20
```

---

## 🎨 Custom Fonts

### Change to Another Google Font

```html
<head>
  <!-- Replace DM Sans with your font -->
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;600;700&display=swap" rel="stylesheet"/>
</head>

<style>
  body{
    font-family:'Roboto',sans-serif;  /* ← Update font name */
  }
</style>
```

**Browse fonts:** https://fonts.google.com/

---

## 🔧 Advanced: Column Auto-Detection

The dashboard auto-detects column names. To add support for alternative names:

```javascript
function getCols(data){
  const c=Object.keys(data[0]||{});
  return{
    naam: dc(c,/^clubnaam$|^naam$/i)||c[1]||c[0],
    //        ↑ Add more patterns here
    //        Example: /^clubnaam$|^naam$|^organization$/i
  };
}
```

**Pattern syntax:**
- `^naam$` - Exact match "naam"
- `naam` - Contains "naam"
- `naam|name` - Either "naam" or "name"
- `/i` - Case insensitive

---

## 💾 Saving Customizations

### Method 1: Direct Edit

1. Open `index.html` in a text editor
2. Make your changes
3. Save
4. Refresh browser

### Method 2: Version Control

```bash
git init
git add .
git commit -m "Customized colors and filters"
```

### Method 3: Build Process (Advanced)

If you make many customizations, consider:
- Separating CSS to external file
- Separating JS to external file
- Using a build tool (Vite, Webpack)

---

## ✅ Testing Your Changes

After customizing:

1. ✅ Test with sample data
2. ✅ Test all filters
3. ✅ Test on different screen sizes
4. ✅ Test in different browsers
5. ✅ Verify map still works
6. ✅ Check console for errors (F12)

---

## 🎯 Common Customization Examples

### Example 1: Change to Blue Theme

```css
:root{
  --gd:#1e3a5f;  /* Dark blue */
  --gm:#2563eb;  /* Medium blue */
  --ga:#3b82f6;  /* Light blue */
  --gl:#eff6ff;  /* Very light blue */
}
```

### Example 2: Add "Bond" Filter to Map

```html
<!-- In map toolbar -->
<select class="fs" id="mBond" onchange="updMap()">
  <option value="">Alle bonden</option>
</select>
```

```javascript
// In fillAllFilters()
fillDrop('mBond',data,c.bond,'Alle bonden');

// In updMap()
const vis=raw.filter(row=>['mSport','mGem','mBond'].every(id=>{
  // ...
}));
```

### Example 3: Add Logo

```html
<div class="logo">
  <img src="logo.png" alt="Logo" style="width:40px;margin-bottom:10px">
  <div class="logo-t">Sport Fryslân</div>
</div>
```

---

## 📝 Best Practices

1. ✅ **Test before deploying**
2. ✅ **Keep a backup** of original `index.html`
3. ✅ **Comment your changes**
4. ✅ **Use version control** (git)
5. ✅ **Validate HTML/CSS** (W3C validator)

---

## ❓ Need Help?

- Check main README.md
- Search existing issues on GitHub
- Create new issue with:
  - What you're trying to do
  - What you've tried
  - Error messages (if any)

---

**Happy customizing!** 🎨
