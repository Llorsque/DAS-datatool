"""
Import Excel Data to PostgreSQL Database
Migrates Sport Fryslân club data from Excel to database

Usage: python import_data.py path/to/excel_file.xlsx
"""

import sys
import openpyxl
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'sportfryslan'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', ''),
    'port': os.getenv('DB_PORT', '5432')
}

def get_db_connection():
    """Create database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return None

def normalize_gemeente(gem):
    """Normalize gemeente names"""
    if not gem:
        return None
    
    mapping = {
        "súdwest fryslân": "Súdwest-Fryslân",
        "sudwest fryslan": "Súdwest-Fryslân",
        "de fryske marren": "De Fryske Marren",
        "noardeast-fryslân": "Noardeast-Fryslân",
        "noardeast-fryslan": "Noardeast-Fryslân",
        "achtkarspelen": "Achtkarspelen",
        "dantumadiel": "Dantumadiel",
        "harlingen": "Harlingen",
        "waadhoeke": "Waadhoeke",
        "heerenveen": "Heerenveen",
        "smallingerland": "Smallingerland",
        "opsterland": "Opsterland",
        "tytsjerksteradiel": "Tytsjerksteradiel",
        "ooststellingwerf": "Ooststellingwerf",
        "weststellingwerf": "Weststellingwerf",
        "leeuwarden": "Leeuwarden",
        "vlieland": "Vlieland",
        "terschelling": "Terschelling",
        "ameland": "Ameland",
        "schiermonnikoog": "Schiermonnikoog",
    }
    
    gem_lower = str(gem).lower().strip()
    return mapping.get(gem_lower, gem)

def import_clubs_from_excel(filepath):
    """Import clubs from Excel file"""
    
    print("="*70)
    print("EXCEL DATA IMPORT TO POSTGRESQL")
    print("="*70)
    print()
    
    # Load Excel file
    print(f"📂 Loading Excel file: {filepath}")
    try:
        wb = openpyxl.load_workbook(filepath)
        ws = wb.active
        print(f"   ✓ Loaded: {ws.max_row - 1} rows\n")
    except FileNotFoundError:
        print(f"   ❌ File not found: {filepath}")
        return False
    except Exception as e:
        print(f"   ❌ Error loading file: {e}")
        return False
    
    # Get column headers
    headers = [cell.value for cell in ws[1]]
    print(f"📋 Columns detected: {len(headers)}")
    print(f"   {', '.join(headers[:5])}...\n")
    
    # Map Excel columns to database columns
    col_map = {
        'KVK': 'kvk_number',
        'AFAS ID': 'afas_id',
        'NAAM (ADHOC)': 'club_name',
        'SPORT': 'sport_type',
        'STRAAT (ADHOC)': 'straat',
        'HUISNR (ADHOC)': 'huisnummer',
        'POSTCODE (ADHOC)': 'postcode',
        'WOONPLAATS (ADHOC)': 'plaats',
        'GEMEENTE': 'gemeente',
        'Latitude': 'latitude',
        'Longitude': 'longitude',
    }
    
    # Connect to database
    print("🔌 Connecting to database...")
    conn = get_db_connection()
    if not conn:
        return False
    print("   ✓ Connected\n")
    
    cursor = conn.cursor()
    
    # Prepare data
    print("📊 Processing rows...")
    clubs_data = []
    skipped = 0
    
    for row_idx in range(2, ws.max_row + 1):
        try:
            # Extract data
            row_data = {}
            for excel_col, db_col in col_map.items():
                if excel_col in headers:
                    col_idx = headers.index(excel_col) + 1
                    value = ws.cell(row_idx, col_idx).value
                    
                    # Special handling
                    if db_col == 'gemeente':
                        value = normalize_gemeente(value)
                    elif db_col in ['latitude', 'longitude']:
                        try:
                            value = float(value) if value else None
                        except:
                            value = None
                    elif db_col == 'kvk_number':
                        value = str(value) if value else None
                    
                    row_data[db_col] = value
            
            # Skip if no club name
            if not row_data.get('club_name'):
                skipped += 1
                continue
            
            # Set defaults
            row_data['sport_type'] = row_data.get('sport_type') or 'Onbekend'
            row_data['gemeente'] = row_data.get('gemeente') or 'Onbekend'
            row_data['plaats'] = row_data.get('plaats') or 'Onbekend'
            
            clubs_data.append(row_data)
            
        except Exception as e:
            print(f"   ⚠️  Error on row {row_idx}: {e}")
            skipped += 1
    
    print(f"   ✓ Processed {len(clubs_data)} clubs")
    print(f"   ⏭  Skipped {skipped} rows\n")
    
    if not clubs_data:
        print("   ❌ No valid data to import")
        conn.close()
        return False
    
    # Insert into database
    print("💾 Inserting into database...")
    
    insert_query = """
        INSERT INTO clubs (
            kvk_number, afas_id, club_name, sport_type,
            straat, huisnummer, postcode, plaats, gemeente,
            latitude, longitude, status, created_at
        ) VALUES (
            %(kvk_number)s, %(afas_id)s, %(club_name)s, %(sport_type)s,
            %(straat)s, %(huisnummer)s, %(postcode)s, %(plaats)s, %(gemeente)s,
            %(latitude)s, %(longitude)s, 'Actief', CURRENT_TIMESTAMP
        )
        ON CONFLICT (kvk_number) DO UPDATE SET
            club_name = EXCLUDED.club_name,
            sport_type = EXCLUDED.sport_type,
            straat = EXCLUDED.straat,
            huisnummer = EXCLUDED.huisnummer,
            postcode = EXCLUDED.postcode,
            plaats = EXCLUDED.plaats,
            gemeente = EXCLUDED.gemeente,
            latitude = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude,
            updated_at = CURRENT_TIMESTAMP
    """
    
    try:
        inserted = 0
        updated = 0
        
        for club in clubs_data:
            cursor.execute(insert_query, club)
            if cursor.rowcount > 0:
                inserted += 1
            else:
                updated += 1
        
        conn.commit()
        print(f"   ✓ Inserted: {inserted} new clubs")
        print(f"   ✓ Updated: {updated} existing clubs\n")
        
    except Exception as e:
        print(f"   ❌ Database insert error: {e}")
        conn.rollback()
        cursor.close()
        conn.close()
        return False
    
    # Summary statistics
    print("📊 Database Summary:")
    cursor.execute("SELECT COUNT(*) FROM clubs WHERE is_active = TRUE")
    total = cursor.fetchone()[0]
    print(f"   Total active clubs: {total}")
    
    cursor.execute("SELECT COUNT(DISTINCT gemeente) FROM clubs WHERE is_active = TRUE")
    gemeenten = cursor.fetchone()[0]
    print(f"   Gemeenten: {gemeenten}")
    
    cursor.execute("SELECT COUNT(DISTINCT sport_type) FROM clubs WHERE is_active = TRUE")
    sports = cursor.fetchone()[0]
    print(f"   Sport types: {sports}")
    
    cursor.execute("SELECT COUNT(*) FROM clubs WHERE latitude IS NOT NULL AND longitude IS NOT NULL AND is_active = TRUE")
    geocoded = cursor.fetchone()[0]
    print(f"   Geocoded clubs: {geocoded} ({round(geocoded/total*100, 1)}%)")
    
    print("\n" + "="*70)
    print("✓ IMPORT COMPLETE!")
    print("="*70)
    
    cursor.close()
    conn.close()
    
    return True

def create_initial_admin_user():
    """Create initial admin user if none exists"""
    
    print("\n🔐 Checking for admin user...")
    
    conn = get_db_connection()
    if not conn:
        return False
    
    cursor = conn.cursor()
    
    # Check if any admin exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
    admin_count = cursor.fetchone()[0]
    
    if admin_count > 0:
        print(f"   ✓ Admin user already exists ({admin_count} admin(s))\n")
        cursor.close()
        conn.close()
        return True
    
    # Create admin user
    import bcrypt
    
    email = "admin@sportfryslan.nl"
    password = "admin123"  # Default password - MUST BE CHANGED
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    try:
        cursor.execute("""
            INSERT INTO users (email, password_hash, voornaam, achternaam, functie, role)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (email, password_hash, 'Admin', 'User', 'Administrator', 'admin'))
        
        conn.commit()
        
        print("   ✓ Created admin user:")
        print(f"      Email: {email}")
        print(f"      Password: {password}")
        print("      ⚠️  CHANGE THIS PASSWORD IMMEDIATELY!\n")
        
    except Exception as e:
        print(f"   ❌ Error creating admin user: {e}\n")
        conn.rollback()
        cursor.close()
        conn.close()
        return False
    
    cursor.close()
    conn.close()
    return True

def main():
    """Main function"""
    
    if len(sys.argv) < 2:
        print("Usage: python import_data.py path/to/excel_file.xlsx")
        return
    
    filepath = sys.argv[1]
    
    # Import clubs
    success = import_clubs_from_excel(filepath)
    
    if success:
        # Create admin user if needed
        create_initial_admin_user()
        
        print("\n✅ Next steps:")
        print("   1. Start the API: python app.py")
        print("   2. Login with admin@sportfryslan.nl / admin123")
        print("   3. Change the admin password immediately!")
        print("   4. Open the dashboard and upload your data")
    else:
        print("\n❌ Import failed. Please check errors above.")

if __name__ == '__main__':
    main()
