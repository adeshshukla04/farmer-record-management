"""
Unit and Integration Tests for Farmer Record Management System
Verifies CRUD operations, SQLite persistence, GET/POST form handling,
input validation, search functionality, and error handling.
"""

import os
import unittest
import tempfile
import sqlite3
from app import app, init_db, get_db, validate_farmer_data
import app as flask_app_module


class FarmerManagementTestCase(unittest.TestCase):

    def setUp(self):
        """Set up a temporary database and test client before each test."""
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        
        # Override the database path in the application module
        flask_app_module.DATABASE_PATH = self.db_path
        flask_app_module.DATABASE_DIR = os.path.dirname(self.db_path)
        
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key-123'
        self.client = app.test_client()
        
        # Initialize test database schema and seeds
        init_db()

    def tearDown(self):
        """Clean up and remove the temporary database file after each test."""
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    # ----------------------------------------------------
    # Database Initialization & Seeding Tests
    # ----------------------------------------------------
    def test_database_initialization(self):
        """Test that database schema is created and initial seed records exist."""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM farmers")
        count = cursor.fetchone()[0]
        conn.close()
        self.assertGreaterEqual(count, 5, "Database should be seeded with initial sample farmers.")

    # ----------------------------------------------------
    # Dashboard & Read Routes Tests
    # ----------------------------------------------------
    def test_dashboard_route(self):
        """Test GET / loads successfully and displays stats."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Farmer Record Management System', response.data)
        self.assertIn(b'Total Farmers', response.data)
        self.assertIn(b'Total Farm Land', response.data)

    def test_list_farmers_route(self):
        """Test GET /farmers lists all farmers."""
        response = self.client.get('/farmers')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Registered Farmers Directory', response.data)
        self.assertIn(b'Ramesh Patel', response.data)

    def test_list_farmers_sorting(self):
        """Test sorting query params on /farmers."""
        response = self.client.get('/farmers?sort=name&order=asc')
        self.assertEqual(response.status_code, 200)
        response_desc = self.client.get('/farmers?sort=farm_size&order=desc')
        self.assertEqual(response_desc.status_code, 200)

    # ----------------------------------------------------
    # Create (Add Farmer) Tests
    # ----------------------------------------------------
    def test_get_add_farmer_page(self):
        """Test GET /farmers/add renders the registration form."""
        response = self.client.get('/farmers/add')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Add New Farmer Record', response.data)
        self.assertIn(b'Full Name', response.data)
        self.assertIn(b'Phone Number', response.data)

    def test_post_add_farmer_success(self):
        """Test POST /farmers/add creates a new farmer record in SQLite."""
        new_farmer = {
            'name': 'Kavita Sharma',
            'email': 'kavita.sharma@example.com',
            'phone': '+91 91234 56789',
            'location': 'Jaipur, Rajasthan',
            'crop_type': 'Mustard',
            'farm_size': '14.5',
            'registration_date': '2026-03-01'
        }
        response = self.client.post('/farmers/add', data=new_farmer, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Kavita Sharma', response.data)
        self.assertIn(b'Jaipur, Rajasthan', response.data)
        self.assertIn(b'Mustard', response.data)

        # Verify record exists in SQLite directly
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM farmers WHERE name = ?", ('Kavita Sharma',))
        record = cursor.fetchone()
        conn.close()
        self.assertIsNotNone(record)
        self.assertEqual(record['crop_type'], 'Mustard')
        self.assertEqual(record['farm_size'], 14.5)

    def test_post_add_farmer_validation_failures(self):
        """Test POST /farmers/add fails gracefully with 400 when validation rules fail."""
        # 1. Missing required name
        invalid_data = {
            'name': '',
            'email': 'test@example.com',
            'phone': '1234567890',
            'location': 'Pune',
            'crop_type': 'Wheat',
            'farm_size': '10',
            'registration_date': '2026-01-01'
        }
        response = self.client.post('/farmers/add', data=invalid_data)
        self.assertEqual(response.status_code, 400)
        self.assertIn(b'Full name is required', response.data)

        # 2. Invalid negative farm size
        invalid_size = dict(invalid_data)
        invalid_size['name'] = 'Valid Name'
        invalid_size['farm_size'] = '-5'
        response2 = self.client.post('/farmers/add', data=invalid_size)
        self.assertEqual(response2.status_code, 400)
        self.assertIn(b'Farm size must be a positive number', response2.data)

        # 3. Invalid email format
        invalid_email = dict(invalid_data)
        invalid_email['name'] = 'Valid Name'
        invalid_email['email'] = 'not-an-email'
        response3 = self.client.post('/farmers/add', data=invalid_email)
        self.assertEqual(response3.status_code, 400)
        self.assertIn(b'Please provide a valid email address', response3.data)

    # ----------------------------------------------------
    # Read Single Farmer Details Tests
    # ----------------------------------------------------
    def test_get_farmer_detail_success(self):
        """Test GET /farmers/<id> renders farmer profile."""
        response = self.client.get('/farmers/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Ramesh Patel', response.data)
        self.assertIn(b'Grapes', response.data)
        self.assertIn(b'Nashik, Maharashtra', response.data)

    def test_get_farmer_detail_not_found(self):
        """Test GET /farmers/9999 redirects gracefully with warning."""
        response = self.client.get('/farmers/9999', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Farmer record not found', response.data)

    # ----------------------------------------------------
    # Update (Edit Farmer) Tests
    # ----------------------------------------------------
    def test_get_edit_farmer_page(self):
        """Test GET /farmers/<id>/edit prepopulates existing farmer data."""
        response = self.client.get('/farmers/1/edit')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Edit Farmer Record', response.data)
        self.assertIn(b'Ramesh Patel', response.data)

    def test_post_edit_farmer_success(self):
        """Test POST /farmers/<id>/edit updates database correctly."""
        updated_data = {
            'name': 'Ramesh Patel (Updated)',
            'email': 'ramesh.updated@agrimail.com',
            'phone': '+91 98765 00000',
            'location': 'Nashik North, Maharashtra',
            'crop_type': 'Organic Grapes',
            'farm_size': '15.0',
            'registration_date': '2025-11-15'
        }
        response = self.client.post('/farmers/1/edit', data=updated_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Ramesh Patel (Updated)', response.data)
        self.assertIn(b'Organic Grapes', response.data)

        # Verify update in DB
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM farmers WHERE id = 1")
        record = cursor.fetchone()
        conn.close()
        self.assertEqual(record['name'], 'Ramesh Patel (Updated)')
        self.assertEqual(record['crop_type'], 'Organic Grapes')
        self.assertEqual(record['farm_size'], 15.0)

    def test_post_edit_farmer_validation_error(self):
        """Test POST /farmers/<id>/edit with empty fields returns 400."""
        invalid_data = {
            'name': '',
            'email': '',
            'phone': '',
            'location': '',
            'crop_type': '',
            'farm_size': '',
            'registration_date': ''
        }
        response = self.client.post('/farmers/1/edit', data=invalid_data)
        self.assertEqual(response.status_code, 400)
        self.assertIn(b'Full name is required', response.data)

    # ----------------------------------------------------
    # Delete Farmer Tests
    # ----------------------------------------------------
    def test_post_delete_farmer_success(self):
        """Test POST /farmers/<id>/delete removes farmer record from SQLite."""
        # Check farmer 2 exists before delete
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM farmers WHERE id = 2")
        self.assertIsNotNone(cursor.fetchone())
        conn.close()

        response = self.client.post('/farmers/2/delete', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'has been deleted successfully', response.data)

        # Check farmer 2 no longer exists
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM farmers WHERE id = 2")
        self.assertIsNone(cursor.fetchone())
        conn.close()

    # ----------------------------------------------------
    # Search and Filter Tests
    # ----------------------------------------------------
    def test_search_farmers_by_name(self):
        """Test GET /farmers/search?q=Sunita matches Sunita Devi."""
        response = self.client.get('/farmers/search?q=Sunita')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Sunita Devi', response.data)
        self.assertNotIn(b'Gurpreet Singh', response.data)

    def test_search_farmers_by_crop(self):
        """Test GET /farmers/search?crop=Cotton filters correctly."""
        response = self.client.get('/farmers/search?crop=Cotton')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Ananya Reddy', response.data)
        self.assertNotIn(b'Ramesh Patel', response.data)

    def test_search_farmers_by_location(self):
        """Test GET /farmers/search?q=Punjab matches Punjab location."""
        response = self.client.get('/farmers/search?q=Punjab')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Gurpreet Singh', response.data)

    # ----------------------------------------------------
    # Error Handling Tests
    # ----------------------------------------------------
    def test_404_error_page(self):
        """Test accessing a non-existent URL renders custom 404 page."""
        response = self.client.get('/non-existent-route-xyz')
        self.assertEqual(response.status_code, 404)
        self.assertIn(b'404', response.data)
        self.assertIn(b'Page Not Found', response.data)


if __name__ == '__main__':
    unittest.main()
