"""
Farmer Record Management System
Flask Backend Application demonstrating CRUD operations, SQLite persistence,
GET/POST form handling with validation, and Jinja2 templating.
"""

import os
import re
import sqlite3
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash, abort

# Initialize Flask application
app = Flask(__name__)

# Application Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-farmer-mgmt-2026')
DATABASE_DIR = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'database')
DATABASE_PATH = os.path.join(DATABASE_DIR, 'database.db')


# ==========================================
# Database Helper Functions
# ==========================================

def get_db():
    """
    Establish a connection to the SQLite database.
    Sets row_factory to sqlite3.Row for dictionary-like column access.
    """
    os.makedirs(DATABASE_DIR, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Initialize the database tables and insert sample records if empty.
    """
    os.makedirs(DATABASE_DIR, exist_ok=True)
    schema_path = os.path.join(DATABASE_DIR, 'schema.sql')
    
    conn = get_db()
    with conn:
        if os.path.exists(schema_path):
            with open(schema_path, mode='r', encoding='utf-8') as f:
                conn.executescript(f.read())
        else:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS farmers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT,
                    phone TEXT NOT NULL,
                    location TEXT NOT NULL,
                    crop_type TEXT NOT NULL,
                    farm_size REAL NOT NULL,
                    registration_date TEXT NOT NULL
                )
            ''')
        
        # Check if database is empty and seed initial sample data
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM farmers")
        count = cursor.fetchone()[0]
        
        if count == 0:
            sample_farmers = [
                ("Ramesh Patel", "ramesh.patel@agrimail.com", "+91 98765 43210", "Nashik, Maharashtra", "Grapes", 12.5, "2025-11-15"),
                ("Sunita Devi", "sunita.devi@farmconnect.org", "+91 87654 32109", "Patna, Bihar", "Wheat", 8.0, "2025-12-02"),
                ("Gurpreet Singh", "gurpreet.singh@punjabagro.in", "+91 76543 21098", "Ludhiana, Punjab", "Rice", 25.0, "2026-01-10"),
                ("Ananya Reddy", "ananya.reddy@kisanmail.com", "+91 95432 10987", "Guntur, Andhra Pradesh", "Cotton", 15.2, "2026-01-28"),
                ("Vikram Joshi", "vikram.joshi@agriworld.com", "+91 89321 09876", "Indore, Madhya Pradesh", "Soybean", 18.0, "2026-02-14"),
                ("Meenakshi Sundaram", "meena.sundaram@tngovt.in", "+91 94210 98765", "Thanjavur, Tamil Nadu", "Sugarcane", 10.5, "2026-02-25")
            ]
            cursor.executemany(
                """
                INSERT INTO farmers (name, email, phone, location, crop_type, farm_size, registration_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                sample_farmers
            )
            conn.commit()
    conn.close()


def validate_farmer_data(data):
    """
    Validate farmer form inputs.
    Returns a dictionary of field errors (empty if valid).
    """
    errors = {}
    
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    location = data.get('location', '').strip()
    crop_type = data.get('crop_type', '').strip()
    farm_size_raw = data.get('farm_size', '').strip()
    reg_date = data.get('registration_date', '').strip()

    # Name validation
    if not name:
        errors['name'] = "Full name is required."
    elif len(name) < 2 or len(name) > 100:
        errors['name'] = "Name must be between 2 and 100 characters."

    # Email validation (optional but validated if provided)
    if email:
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, email):
            errors['email'] = "Please provide a valid email address."

    # Phone validation
    if not phone:
        errors['phone'] = "Phone number is required."
    elif len(phone) < 7 or len(phone) > 20:
        errors['phone'] = "Phone number must be between 7 and 20 digits/characters."

    # Location validation
    if not location:
        errors['location'] = "Location / Address is required."

    # Crop type validation
    if not crop_type:
        errors['crop_type'] = "Primary crop type is required."

    # Farm size validation
    if not farm_size_raw:
        errors['farm_size'] = "Farm size (in acres) is required."
    else:
        try:
            size = float(farm_size_raw)
            if size <= 0:
                errors['farm_size'] = "Farm size must be a positive number greater than 0."
            elif size > 100000:
                errors['farm_size'] = "Farm size seems unrealistically large."
        except ValueError:
            errors['farm_size'] = "Farm size must be a valid numeric value."

    # Registration date validation
    if not reg_date:
        errors['registration_date'] = "Registration date is required."
    else:
        try:
            datetime.strptime(reg_date, "%Y-%m-%d")
        except ValueError:
            errors['registration_date'] = "Registration date must be in YYYY-MM-DD format."

    return errors


# ==========================================
# Routes
# ==========================================

@app.route('/')
def index():
    """
    Dashboard route:
    Displays overview statistics cards and the most recent farmer registrations.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    # Calculate Dashboard Statistics
    cursor.execute("SELECT COUNT(*) AS total_farmers FROM farmers")
    total_farmers = cursor.fetchone()['total_farmers']
    
    cursor.execute("SELECT COALESCE(SUM(farm_size), 0) AS total_area FROM farmers")
    total_area = round(cursor.fetchone()['total_area'], 2)
    
    cursor.execute("SELECT COUNT(DISTINCT crop_type) AS total_crops FROM farmers")
    total_crops = cursor.fetchone()['total_crops']
    
    # Fetch recent farmers (latest 5)
    cursor.execute("SELECT * FROM farmers ORDER BY id DESC LIMIT 5")
    recent_farmers = cursor.fetchall()
    
    # Get list of unique crop types for quick filter badge display
    cursor.execute("SELECT crop_type, COUNT(*) as count FROM farmers GROUP BY crop_type ORDER BY count DESC LIMIT 6")
    popular_crops = cursor.fetchall()
    
    conn.close()
    
    stats = {
        'total_farmers': total_farmers,
        'total_area': total_area,
        'total_crops': total_crops,
        'recent_count': len(recent_farmers)
    }
    
    return render_template(
        'index.html',
        stats=stats,
        recent_farmers=recent_farmers,
        popular_crops=popular_crops,
        today=date.today().isoformat()
    )


@app.route('/farmers')
def list_farmers():
    """
    Display all farmers directory with optional sorting.
    """
    sort_by = request.args.get('sort', 'id')
    order = request.args.get('order', 'desc').lower()
    
    valid_columns = {'id': 'id', 'name': 'name', 'location': 'location', 'crop_type': 'crop_type', 'farm_size': 'farm_size', 'registration_date': 'registration_date'}
    col = valid_columns.get(sort_by, 'id')
    direction = 'ASC' if order == 'asc' else 'DESC'
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM farmers ORDER BY {col} {direction}")
    farmers = cursor.fetchall()
    
    # Also fetch all distinct crops for the filter dropdown
    cursor.execute("SELECT DISTINCT crop_type FROM farmers ORDER BY crop_type ASC")
    crops = [row['crop_type'] for row in cursor.fetchall()]
    
    conn.close()
    
    return render_template(
        'farmers.html',
        farmers=farmers,
        total_count=len(farmers),
        crops=crops,
        current_sort=sort_by,
        current_order=order
    )


@app.route('/farmers/add', methods=['GET', 'POST'])
def add_farmer():
    """
    Add a new farmer:
    GET: Render the registration form.
    POST: Validate form data and insert the new farmer record into SQLite.
    """
    if request.method == 'POST':
        form_data = {
            'name': request.form.get('name', '').strip(),
            'email': request.form.get('email', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'location': request.form.get('location', '').strip(),
            'crop_type': request.form.get('crop_type', '').strip(),
            'farm_size': request.form.get('farm_size', '').strip(),
            'registration_date': request.form.get('registration_date', date.today().isoformat()).strip()
        }
        
        errors = validate_farmer_data(form_data)
        
        if errors:
            flash("Please resolve the errors highlighted below.", "danger")
            return render_template('add_farmer.html', form=form_data, errors=errors, today=date.today().isoformat()), 400
        
        # Insert into SQLite Database using parameterized SQL
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO farmers (name, email, phone, location, crop_type, farm_size, registration_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                form_data['name'],
                form_data['email'] if form_data['email'] else None,
                form_data['phone'],
                form_data['location'],
                form_data['crop_type'],
                float(form_data['farm_size']),
                form_data['registration_date']
            )
        )
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        
        flash(f"Farmer '{form_data['name']}' has been registered successfully!", "success")
        return redirect(url_for('farmer_detail', farmer_id=new_id))
    
    # GET request - empty form initialized with today's date
    default_form = {
        'name': '',
        'email': '',
        'phone': '',
        'location': '',
        'crop_type': '',
        'farm_size': '',
        'registration_date': date.today().isoformat()
    }
    return render_template('add_farmer.html', form=default_form, errors={}, today=date.today().isoformat())


@app.route('/farmers/<int:farmer_id>')
def farmer_detail(farmer_id):
    """
    Display single farmer profile and detailed information.
    """
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM farmers WHERE id = ?", (farmer_id,))
    farmer = cursor.fetchone()
    
    if not farmer:
        conn.close()
        flash("Farmer record not found.", "warning")
        return redirect(url_for('list_farmers'))
    
    # Fetch some summary context (e.g. other farmers in the same location)
    cursor.execute("SELECT id, name, crop_type FROM farmers WHERE location = ? AND id != ? LIMIT 4", (farmer['location'], farmer_id))
    nearby_farmers = cursor.fetchall()
    
    conn.close()
    return render_template('farmer_detail.html', farmer=farmer, nearby_farmers=nearby_farmers)


@app.route('/farmers/<int:farmer_id>/edit', methods=['GET', 'POST'])
def edit_farmer(farmer_id):
    """
    Edit an existing farmer's details:
    GET: Prepopulate form with current record.
    POST: Validate inputs and update SQLite database.
    """
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM farmers WHERE id = ?", (farmer_id,))
    farmer = cursor.fetchone()
    
    if not farmer:
        conn.close()
        flash("Farmer record not found for editing.", "warning")
        return redirect(url_for('list_farmers'))
    
    if request.method == 'POST':
        form_data = {
            'name': request.form.get('name', '').strip(),
            'email': request.form.get('email', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'location': request.form.get('location', '').strip(),
            'crop_type': request.form.get('crop_type', '').strip(),
            'farm_size': request.form.get('farm_size', '').strip(),
            'registration_date': request.form.get('registration_date', '').strip()
        }
        
        errors = validate_farmer_data(form_data)
        
        if errors:
            conn.close()
            flash("Please fix the highlighted errors before saving.", "danger")
            # Preserve ID in form context
            form_with_id = dict(form_data)
            form_with_id['id'] = farmer_id
            return render_template('edit_farmer.html', farmer=form_with_id, errors=errors), 400
        
        # Update record in database using parameterized SQL
        cursor.execute(
            """
            UPDATE farmers
            SET name = ?, email = ?, phone = ?, location = ?, crop_type = ?, farm_size = ?, registration_date = ?
            WHERE id = ?
            """,
            (
                form_data['name'],
                form_data['email'] if form_data['email'] else None,
                form_data['phone'],
                form_data['location'],
                form_data['crop_type'],
                float(form_data['farm_size']),
                form_data['registration_date'],
                farmer_id
            )
        )
        conn.commit()
        conn.close()
        
        flash(f"Record for '{form_data['name']}' has been updated successfully!", "success")
        return redirect(url_for('farmer_detail', farmer_id=farmer_id))
    
    conn.close()
    return render_template('edit_farmer.html', farmer=farmer, errors={})


@app.route('/farmers/<int:farmer_id>/delete', methods=['POST'])
def delete_farmer(farmer_id):
    """
    Delete a farmer record by ID. Handled via POST for safe state mutation.
    """
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM farmers WHERE id = ?", (farmer_id,))
    farmer = cursor.fetchone()
    
    if not farmer:
        conn.close()
        flash("Farmer record not found.", "warning")
        return redirect(url_for('list_farmers'))
    
    farmer_name = farmer['name']
    cursor.execute("DELETE FROM farmers WHERE id = ?", (farmer_id,))
    conn.commit()
    conn.close()
    
    flash(f"Farmer record '{farmer_name}' (ID: #{farmer_id}) has been deleted successfully.", "info")
    return redirect(url_for('list_farmers'))


@app.route('/farmers/search')
def search_farmers():
    """
    Server-side search and filtering:
    Supports multi-field matching by name, location, and crop type.
    """
    query = request.args.get('q', '').strip()
    crop_filter = request.args.get('crop', '').strip()
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Build dynamic parameterized query
    sql = "SELECT * FROM farmers WHERE 1=1"
    params = []
    
    if query:
        sql += " AND (name LIKE ? OR location LIKE ? OR crop_type LIKE ? OR phone LIKE ?)"
        wildcard = f"%{query}%"
        params.extend([wildcard, wildcard, wildcard, wildcard])
    
    if crop_filter:
        sql += " AND crop_type = ?"
        params.append(crop_filter)
    
    sql += " ORDER BY id DESC"
    cursor.execute(sql, params)
    results = cursor.fetchall()
    
    # Distinct crops for filter dropdown
    cursor.execute("SELECT DISTINCT crop_type FROM farmers ORDER BY crop_type ASC")
    crops = [row['crop_type'] for row in cursor.fetchall()]
    
    conn.close()
    
    return render_template(
        'farmers.html',
        farmers=results,
        total_count=len(results),
        crops=crops,
        search_query=query,
        selected_crop=crop_filter,
        is_search=True
    )


# ==========================================
# Error Handlers
# ==========================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


# ==========================================
# Application Entry Point
# ==========================================

if __name__ == '__main__':
    # Initialize DB schema and seed data on startup
    init_db()
    # Run development server
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
