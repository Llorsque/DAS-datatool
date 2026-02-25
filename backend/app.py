"""
Sport Fryslân Backend API
Main Flask Application

Run with: python app.py
Or: flask run
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import psycopg2
from psycopg2.extras import RealDictCursor
import bcrypt
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)

# Enable CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Initialize JWT
jwt = JWTManager(app)

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'sportfryslan'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', ''),
    'port': os.getenv('DB_PORT', '5432')
}

# ============================================================
# DATABASE HELPER FUNCTIONS
# ============================================================

def get_db_connection():
    """Create database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def execute_query(query, params=None, fetch=True):
    """Execute query and return results"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(query, params)
        
        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.rowcount
        
        cursor.close()
        conn.close()
        return result
    except Exception as e:
        print(f"Query error: {e}")
        if conn:
            conn.close()
        return None

# ============================================================
# AUTHENTICATION ENDPOINTS
# ============================================================

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login endpoint"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    
    # Get user from database
    query = "SELECT * FROM users WHERE email = %s AND is_active = TRUE"
    users = execute_query(query, (data['email'],))
    
    if not users or len(users) == 0:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    user = users[0]
    
    # Verify password
    if not bcrypt.checkpw(data['password'].encode('utf-8'), user['password_hash'].encode('utf-8')):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Update last login
    execute_query("UPDATE users SET laatste_login = CURRENT_TIMESTAMP WHERE user_id = %s", 
                  (user['user_id'],), fetch=False)
    
    # Create access token
    access_token = create_access_token(identity=user['user_id'])
    
    return jsonify({
        'access_token': access_token,
        'user': {
            'id': user['user_id'],
            'email': user['email'],
            'voornaam': user['voornaam'],
            'achternaam': user['achternaam'],
            'role': user['role']
        }
    }), 200

@app.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user info"""
    user_id = get_jwt_identity()
    
    query = "SELECT user_id, email, voornaam, achternaam, functie, role FROM users WHERE user_id = %s"
    users = execute_query(query, (user_id,))
    
    if not users:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(users[0]), 200

# ============================================================
# CLUBS ENDPOINTS
# ============================================================

@app.route('/api/clubs', methods=['GET'])
@jwt_required()
def get_clubs():
    """Get all clubs with optional filters"""
    
    # Build query with filters
    query = """
        SELECT 
            club_id, club_name, sport_type, sport_bond, gemeente, plaats,
            straat, huisnummer, postcode, latitude, longitude,
            email, telefoon, website, totaal_leden, jeugd_leden, senior_leden,
            status, risk_level, risk_score, last_contact_date
        FROM clubs
        WHERE is_active = TRUE
    """
    
    params = []
    
    # Apply filters from query parameters
    if request.args.get('gemeente'):
        query += " AND gemeente = %s"
        params.append(request.args.get('gemeente'))
    
    if request.args.get('sport'):
        query += " AND sport_type = %s"
        params.append(request.args.get('sport'))
    
    if request.args.get('status'):
        query += " AND status = %s"
        params.append(request.args.get('status'))
    
    if request.args.get('risk_level'):
        query += " AND risk_level = %s"
        params.append(request.args.get('risk_level'))
    
    query += " ORDER BY club_name"
    
    clubs = execute_query(query, params if params else None)
    
    if clubs is None:
        return jsonify({'error': 'Database error'}), 500
    
    return jsonify(clubs), 200

@app.route('/api/clubs/<int:club_id>', methods=['GET'])
@jwt_required()
def get_club(club_id):
    """Get single club details"""
    
    query = "SELECT * FROM vw_club_overview WHERE club_id = %s"
    clubs = execute_query(query, (club_id,))
    
    if not clubs or len(clubs) == 0:
        return jsonify({'error': 'Club not found'}), 404
    
    return jsonify(clubs[0]), 200

@app.route('/api/clubs/<int:club_id>/timeline', methods=['GET'])
@jwt_required()
def get_club_timeline(club_id):
    """Get club activity timeline"""
    
    query = """
        SELECT 
            activity_id, activity_type, activity_datum, activity_tijd,
            titel, beschrijving, medewerker, follow_up_nodig,
            created_at
        FROM activities
        WHERE club_id = %s
        ORDER BY activity_datum DESC, activity_tijd DESC
        LIMIT 100
    """
    
    activities = execute_query(query, (club_id,))
    
    if activities is None:
        return jsonify({'error': 'Database error'}), 500
    
    return jsonify(activities), 200

@app.route('/api/clubs', methods=['POST'])
@jwt_required()
def create_club():
    """Create new club"""
    data = request.get_json()
    
    # Required fields
    required = ['club_name', 'sport_type', 'gemeente', 'plaats']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    query = """
        INSERT INTO clubs (
            club_name, sport_type, sport_bond, gemeente, plaats,
            straat, huisnummer, postcode, latitude, longitude,
            email, telefoon, website
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        ) RETURNING club_id
    """
    
    params = (
        data['club_name'],
        data['sport_type'],
        data.get('sport_bond'),
        data['gemeente'],
        data['plaats'],
        data.get('straat'),
        data.get('huisnummer'),
        data.get('postcode'),
        data.get('latitude'),
        data.get('longitude'),
        data.get('email'),
        data.get('telefoon'),
        data.get('website')
    )
    
    result = execute_query(query, params)
    
    if not result:
        return jsonify({'error': 'Failed to create club'}), 500
    
    return jsonify({'club_id': result[0]['club_id'], 'message': 'Club created'}), 201

@app.route('/api/clubs/<int:club_id>', methods=['PUT'])
@jwt_required()
def update_club(club_id):
    """Update club"""
    data = request.get_json()
    
    # Build dynamic update query
    fields = []
    params = []
    
    allowed_fields = ['club_name', 'sport_type', 'sport_bond', 'gemeente', 'plaats',
                      'straat', 'huisnummer', 'postcode', 'latitude', 'longitude',
                      'email', 'telefoon', 'website', 'totaal_leden', 'jeugd_leden',
                      'senior_leden', 'status', 'risk_level', 'notes']
    
    for field in allowed_fields:
        if field in data:
            fields.append(f"{field} = %s")
            params.append(data[field])
    
    if not fields:
        return jsonify({'error': 'No fields to update'}), 400
    
    params.append(club_id)
    
    query = f"UPDATE clubs SET {', '.join(fields)} WHERE club_id = %s"
    
    result = execute_query(query, params, fetch=False)
    
    if result is None or result == 0:
        return jsonify({'error': 'Club not found or update failed'}), 404
    
    return jsonify({'message': 'Club updated'}), 200

# ============================================================
# STATISTICS ENDPOINTS
# ============================================================

@app.route('/api/stats/overview', methods=['GET'])
@jwt_required()
def get_stats_overview():
    """Get general statistics"""
    
    stats = {}
    
    # Total clubs
    result = execute_query("SELECT COUNT(*) as count FROM clubs WHERE is_active = TRUE")
    stats['total_clubs'] = result[0]['count'] if result else 0
    
    # Active clubs
    result = execute_query("SELECT COUNT(*) as count FROM clubs WHERE status = 'Actief' AND is_active = TRUE")
    stats['active_clubs'] = result[0]['count'] if result else 0
    
    # Total members
    result = execute_query("SELECT SUM(totaal_leden) as total FROM clubs WHERE is_active = TRUE")
    stats['total_members'] = result[0]['total'] if result and result[0]['total'] else 0
    
    # Sports count
    result = execute_query("SELECT COUNT(DISTINCT sport_type) as count FROM clubs WHERE is_active = TRUE")
    stats['sport_types'] = result[0]['count'] if result else 0
    
    # Risk clubs
    result = execute_query("SELECT COUNT(*) as count FROM clubs WHERE risk_level IN ('High', 'Critical') AND is_active = TRUE")
    stats['risk_clubs'] = result[0]['count'] if result else 0
    
    # Active trajecten
    result = execute_query("SELECT COUNT(*) as count FROM trajecten WHERE status = 'Actief'")
    stats['active_trajecten'] = result[0]['count'] if result else 0
    
    return jsonify(stats), 200

@app.route('/api/stats/by-gemeente', methods=['GET'])
@jwt_required()
def get_stats_by_gemeente():
    """Get statistics by gemeente"""
    
    query = """
        SELECT 
            gemeente,
            COUNT(*) as aantal_clubs,
            SUM(totaal_leden) as totaal_leden,
            AVG(risk_score) as gemiddelde_risico
        FROM clubs
        WHERE is_active = TRUE
        GROUP BY gemeente
        ORDER BY aantal_clubs DESC
    """
    
    stats = execute_query(query)
    
    if stats is None:
        return jsonify({'error': 'Database error'}), 500
    
    return jsonify(stats), 200

# ============================================================
# EVENTS ENDPOINTS
# ============================================================

@app.route('/api/events', methods=['GET'])
@jwt_required()
def get_events():
    """Get all events"""
    
    query = """
        SELECT 
            e.*,
            COUNT(er.registration_id) as aantal_registraties,
            COUNT(er.registration_id) FILTER (WHERE er.aanwezig = TRUE) as aantal_aanwezig
        FROM events e
        LEFT JOIN event_registrations er ON e.event_id = er.event_id
        GROUP BY e.event_id
        ORDER BY e.event_datum DESC
        LIMIT 100
    """
    
    events = execute_query(query)
    
    if events is None:
        return jsonify({'error': 'Database error'}), 500
    
    return jsonify(events), 200

@app.route('/api/events/<int:event_id>/registrations', methods=['GET'])
@jwt_required()
def get_event_registrations(event_id):
    """Get registrations for an event"""
    
    query = """
        SELECT 
            er.*,
            c.club_name,
            c.gemeente,
            c.plaats
        FROM event_registrations er
        JOIN clubs c ON er.club_id = c.club_id
        WHERE er.event_id = %s
        ORDER BY er.registratie_datum
    """
    
    registrations = execute_query(query, (event_id,))
    
    if registrations is None:
        return jsonify({'error': 'Database error'}), 500
    
    return jsonify(registrations), 200

# ============================================================
# TRAJECTEN ENDPOINTS
# ============================================================

@app.route('/api/trajecten', methods=['GET'])
@jwt_required()
def get_trajecten():
    """Get all trajecten"""
    
    query = """
        SELECT 
            t.*,
            c.club_name,
            c.gemeente,
            c.plaats
        FROM trajecten t
        JOIN clubs c ON t.club_id = c.club_id
        ORDER BY t.start_datum DESC
        LIMIT 100
    """
    
    # Filter by status if provided
    if request.args.get('status'):
        query = query.replace("ORDER BY", f"WHERE t.status = '{request.args.get('status')}' ORDER BY")
    
    trajecten = execute_query(query)
    
    if trajecten is None:
        return jsonify({'error': 'Database error'}), 500
    
    return jsonify(trajecten), 200

@app.route('/api/trajecten/<int:traject_id>', methods=['GET'])
@jwt_required()
def get_traject(traject_id):
    """Get single traject"""
    
    query = """
        SELECT 
            t.*,
            c.club_name,
            c.gemeente,
            c.plaats
        FROM trajecten t
        JOIN clubs c ON t.club_id = c.club_id
        WHERE t.traject_id = %s
    """
    
    result = execute_query(query, (traject_id,))
    
    if not result or len(result) == 0:
        return jsonify({'error': 'Traject not found'}), 404
    
    return jsonify(result[0]), 200

# ============================================================
# HEALTH CHECK
# ============================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    conn = get_db_connection()
    if conn:
        conn.close()
        return jsonify({'status': 'healthy', 'database': 'connected'}), 200
    else:
        return jsonify({'status': 'unhealthy', 'database': 'disconnected'}), 503

# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == '__main__':
    print("Starting Sport Fryslân API...")
    print(f"Database: {DB_CONFIG['database']}@{DB_CONFIG['host']}")
    app.run(debug=True, host='0.0.0.0', port=5000)
