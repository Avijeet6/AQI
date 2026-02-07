import os
import sqlite3
import requests
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev_key')
DATABASE = 'aqi_app.db'
AQI_API_KEY = os.getenv('AQI_API_KEY')

# Database Helper Functions
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        # Create Users table
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()

# Initialize API helper (Using WAQI JSON API for demo purposes - free, no key strictly needed for basic usage but good to support keys)
def get_aqi_data(city):
    # Using WAQI (World Air Quality Index) API
    # Get a free token from: https://aqicn.org/data-platform/token/
    token = AQI_API_KEY
    
    if not token or token == 'your_aqi_api_key_here':
        token = 'demo' # Fallback to demo, but it has severe limitations (only Shanghai, Beijing, etc.)

    try:
        # Step 1: Search for the city to get the best station
        search_url = f"https://api.waqi.info/search/?keyword={city}&token={token}"
        search_response = requests.get(search_url, timeout=5)
        search_response.raise_for_status()
        search_data = search_response.json()
        
        station_uid = None
        if search_data['status'] == 'ok' and search_data['data']:
            # Pick the first result (best match)
            station_uid = search_data['data'][0]['uid']
        
        # If search failed or returned no data, try direct feed as fallback (e.g. if city is actually a station ID)
        if not station_uid:
            feed_url = f"https://api.waqi.info/feed/{city}/?token={token}"
        else:
            feed_url = f"https://api.waqi.info/feed/@{station_uid}/?token={token}"

        # Step 2: Fetch detailed data for the station
        response = requests.get(feed_url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if data['status'] == 'ok':
            return data['data']
        else:
            print(f"API Error: {data.get('data', 'Unknown error')}")
            return None

    except Exception as e:
        print(f"Error fetching AQI: {e}")
        return None

# Routes
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None

        if not username:
            error = 'Username is required.'
        elif not password:
            error = 'Password is required.'

        if error is None:
            try:
                hashed_pw = generate_password_hash(password)
                db.execute(
                    'INSERT INTO users (username, password) VALUES (?, ?)',
                    (username, hashed_pw)
                )
                db.commit()
            except sqlite3.IntegrityError:
                error = f"User {username} is already registered."
            else:
                flash('Registration successful! Please log in.')
                return redirect(url_for('login'))

        flash(error, 'error')

    return render_template('register.html')

@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None
        user = db.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()

        if user is None:
            error = 'Incorrect username.'
        elif not check_password_hash(user['password'], password):
            error = 'Incorrect password.'

        if error is None:
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))

        flash(error, 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session['username'])

@app.route('/api/aqi')
def api_aqi():
    if 'user_id' not in session:
        return {'error': 'Unauthorized'}, 401
    
    city = request.args.get('city')
    if not city:
        return {'error': 'City is required'}, 400
        
    data = get_aqi_data(city)
    if data:
        # Extract relevant fields to simplify frontend
        aqi = data.get('aqi')
        try:
            aqi_val = int(aqi)
            # Determine category
            if aqi_val <= 50: category, suggestion = "Good", "Air quality is satisfactory."
            elif aqi_val <= 100: category, suggestion = "Moderate", "Air quality is acceptable."
            elif aqi_val <= 150: category, suggestion = "Unhealthy for Sensitive Groups", "Members of sensitive groups may experience health effects."
            elif aqi_val <= 200: category, suggestion = "Unhealthy", "Everyone may begin to experience health effects."
            elif aqi_val <= 300: category, suggestion = "Very Unhealthy", "Health warnings of emergency conditions."
            else: category, suggestion = "Hazardous", "Health alert: everyone may experience more serious health effects."
        except:
            category, suggestion = "Unknown", "Could not fully parse AQI data."

        return {
            'aqi': aqi,
            'city': data.get('city', {}).get('name', city),
            'category': category,
            'suggestion': suggestion,
            'source': data.get('attributions', [{}])[0].get('name', 'WAQI')
        }
    else:
        return {'error': 'Could not fetch data or city not found'}, 404

if __name__ == '__main__':
    # Initialize DB if not exists
    if not os.path.exists(DATABASE):
        init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
