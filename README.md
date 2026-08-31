# 🌱 Farmer Record Management System

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)

A modern, responsive, and robust **Farmer Record Management System** built with **Python**, **Flask**, **SQLite**, and **Bootstrap 5**. This application was developed as a comprehensive submission for the **Python Developer Internship Task**, demonstrating core backend web development fundamentals, clean database architecture, CRUD operations, secure form handling, and user interface design.

---

## 📌 Project Overview

Agricultural organizations and rural administration bodies need an intuitive and reliable digital platform to record, monitor, and manage information about farmers, their landholdings, contact details, and cultivated crops.

The **Farmer Record Management System** addresses this by providing an end-to-end web portal where administrators can:
- View real-time agricultural statistics and metrics (total farmers registered, total cultivated land in acres and hectares, crop variety count).
- Maintain an accurate registry of farmers with unique identifiers.
- Register new farmers with comprehensive input validation.
- Inspect detailed individual farmer profiles with agricultural specs.
- Update and modify farmer information with instant database persistence.
- Perform multi-field search and crop-based filtering across records.
- Safely delete obsolete records with modal confirmations.

---

## ✨ Features

- **📊 Dynamic Dashboard**: Real-time KPI summary cards displaying Total Farmers, Total Farm Area, Crop Varieties, and Recent Registrations.
- **⚡ Complete CRUD Operations**: Full Create, Read, Update, and Delete workflows backed by SQLite database persistence.
- **🛡️ Server-Side & Client-Side Validation**: Robust validation preventing invalid inputs (empty fields, malformed email addresses, negative farm sizes, invalid dates).
- **🔍 Multi-Field Search & Filter**: Backend-powered search querying by farmer name, location, crop type, and contact number, along with quick crop filter tags.
- **🔒 Parameterized SQL Queries**: Complete protection against SQL injection attacks using Python's `sqlite3` parameter substitution (`?`).
- **📱 Responsive Bootstrap 5 UI**: Clean, mobile-friendly interface styled with Bootstrap 5.3 cards, tables, badges, and Bootstrap Icons.
- **💬 Flash Feedback Messaging**: Color-coded contextual alerts for successful creations, updates, deletions, and validation warnings.
- **🌱 Automated Database Initialization & Seeding**: Auto-creates SQLite schema and seeds realistic sample data on first launch so the dashboard is immediately populated.
- **🧪 Comprehensive Automated Test Suite**: Built-in `unittest` suite covering 100% of routes, CRUD operations, database queries, and edge cases.

---

## 🛠️ Tech Stack

| Layer | Technology | Description |
| :--- | :--- | :--- |
| **Backend** | Python 3.9+ / Flask | Microframework handling routing, business logic, requests, and templating |
| **Database** | SQLite 3 | Embedded relational database with zero external configuration required |
| **Templating** | Jinja2 | Dynamic HTML rendering, template inheritance (`base.html`), and safe escaping |
| **Frontend** | HTML5, CSS3, Bootstrap 5.3 | Responsive UI components, cards, forms, modals, and Bootstrap Icons |
| **Testing** | Python `unittest` | Automated unit and integration testing suite |

---

## 📂 Project Structure

```text
farmer-record-management/
│
├── app.py                     # Main Flask application (routes, business logic, DB helpers)
├── requirements.txt           # Minimal dependencies required to run the project
├── README.md                  # Comprehensive project documentation
├── .gitignore                 # Standard Python, virtual environment, and SQLite ignore rules
├── test_app.py                # Automated test suite (17 comprehensive test cases)
│
├── database/
│   ├── schema.sql             # SQL table definitions and schema structure
│   └── database.db           # SQLite database file (auto-generated on startup)
│
├── templates/
│   ├── base.html              # Base layout (Navbar, alerts container, footer, CDN assets)
│   ├── index.html             # Dashboard with KPI metric cards & recent records
│   ├── farmers.html           # Full farmers directory with search, filter, and delete modals
│   ├── add_farmer.html        # Farmer registration form with validation feedback
│   ├── edit_farmer.html       # Farmer modification form pre-populated with existing data
│   ├── farmer_detail.html     # Comprehensive profile view with agricultural specs
│   ├── 404.html               # Custom 404 Not Found error page
│   └── 500.html               # Custom 500 Internal Server Error page
│
└── static/
    └── css/
        └── style.css          # Custom styling and modern enhancements for Bootstrap 5
```

---

## 📋 Internship Task Requirements Mapping

This project was built strictly adhering to the internship task specifications:

| Requirement | Implementation Details | Status |
| :--- | :--- | :---: |
| **1. Flask Routing & Templates** | Clean modular routes using Jinja2 template inheritance with `base.html`, dynamic variables, loops, conditional blocks, and URL generation via `url_for()`. | ✅ **Implemented** |
| **2. Form Handling (GET & POST)** | Clear separation of `GET` (render forms/views) and `POST` (process submissions, validate data, and redirect with PRG pattern). | ✅ **Implemented** |
| **3. Basic CRUD & Data Storage** | Complete Create, Read, Update, and Delete operations persisting real data in an SQLite database using parameterized queries. | ✅ **Implemented** |
| **4. Clean UI using Bootstrap** | Polished, modern Bootstrap 5 UI featuring responsive navigation, dashboard stat cards, hover tables, badges, modals, and flash alerts. | ✅ **Implemented** |

---

## 🚀 Installation and How to Run

### Prerequisites
- Python 3.8 or higher installed on your machine.
- `pip` (Python package manager).

### Step 1: Clone or Navigate to the Project Directory
```bash
cd farmer-record-management
```

### Step 2: (Optional but Recommended) Create a Virtual Environment
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python app.py
```

### Step 5: Access the Web Portal
Open your web browser and navigate to:
```text
http://127.0.0.1:5000/
```

> **Note**: The SQLite database (`database/database.db`) will automatically initialize and seed with sample records upon first execution.

---

## 🗄️ Database Schema

The system uses an SQLite relational database with the following table schema:

### `farmers` Table

| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique identifier for each farmer |
| `name` | `TEXT` | `NOT NULL` | Full name of the farmer |
| `email` | `TEXT` | `NULLABLE` | Contact email address |
| `phone` | `TEXT` | `NOT NULL` | Contact telephone number |
| `location` | `TEXT` | `NOT NULL` | District / City / State |
| `crop_type` | `TEXT` | `NOT NULL` | Primary agricultural crop cultivated |
| `farm_size` | `REAL` | `NOT NULL` | Total farm land size in acres |
| `registration_date` | `TEXT` | `NOT NULL` | Date registered in ISO format (`YYYY-MM-DD`) |

---

## 🌐 Implemented Flask Routes

| Method | Route | Description | Template Used |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | **Dashboard**: Overview statistics and recent registrations | `index.html` |
| `GET` | `/farmers` | **Read All**: Directory of all registered farmers with sorting | `farmers.html` |
| `GET` | `/farmers/add` | **Create**: Render the farmer registration form | `add_farmer.html` |
| `POST` | `/farmers/add` | **Create**: Process and validate form data, insert into DB | Redirects to `/farmers/<id>` |
| `GET` | `/farmers/<int:id>` | **Read Single**: View detailed profile of a single farmer | `farmer_detail.html` |
| `GET` | `/farmers/<int:id>/edit` | **Update**: Render edit form pre-populated with farmer info | `edit_farmer.html` |
| `POST` | `/farmers/<int:id>/edit` | **Update**: Process updates and save changes in SQLite | Redirects to `/farmers/<id>` |
| `POST` | `/farmers/<int:id>/delete` | **Delete**: Safely remove farmer record from SQLite database | Redirects to `/farmers` |
| `GET` | `/farmers/search` | **Search/Filter**: Search by name, location, crop, or phone | `farmers.html` |

---

## 🔄 CRUD Implementation Details

1. **Create (C)**:
   - User navigates to `/farmers/add`.
   - Submits form with Name, Phone, Email, Location, Crop Type, Farm Size, and Registration Date.
   - Server performs validation via `validate_farmer_data()`.
   - On success, parameterized `INSERT INTO farmers` executes, flashes a success message, and redirects to the newly created profile.

2. **Read (R)**:
   - **Bulk Read**: `/` and `/farmers` fetch records via `SELECT * FROM farmers` with sorting and limiting.
   - **Individual Read**: `/farmers/<id>` fetches specific farmer via `SELECT * FROM farmers WHERE id = ?`.

3. **Update (U)**:
   - User navigates to `/farmers/<id>/edit`.
   - Existing values are loaded into the form.
   - On submission, data is re-validated and updated via `UPDATE farmers SET ... WHERE id = ?`.

4. **Delete (D)**:
   - Implemented strictly via `POST /farmers/<id>/delete` to adhere to RESTful best practices (preventing destructive actions via accidental GET requests).
   - UI triggers a Bootstrap modal to confirm deletion before dispatching the request.
   - Database executes `DELETE FROM farmers WHERE id = ?` and informs the user via a flash alert.

---

## 🧪 Automated Testing

The project includes an automated test suite verifying all routes, database operations, form validations, and error handling.

To run the tests:
```bash
python -m unittest test_app.py -v
```

### Test Coverage Highlights:
- ✅ `test_database_initialization`: Verifies schema creation and seed data insertion.
- ✅ `test_dashboard_route`: Checks status code 200 and KPI metrics rendering.
- ✅ `test_list_farmers_route` & `test_list_farmers_sorting`: Tests table display and dynamic sorting.
- ✅ `test_post_add_farmer_success`: Verifies database insertion and redirect.
- ✅ `test_post_add_farmer_validation_failures`: Validates rejection of empty names, invalid emails, and negative farm sizes.
- ✅ `test_get_farmer_detail_success` & `test_get_farmer_detail_not_found`: Verifies profile rendering and graceful 404 handling.
- ✅ `test_post_edit_farmer_success`: Verifies record updating and data persistence.
- ✅ `test_post_delete_farmer_success`: Verifies record deletion.
- ✅ `test_search_farmers_by_name`, `crop`, & `location`: Tests search query filtering.
- ✅ `test_404_error_page`: Tests custom 404 error page.

---

## 📸 Screenshots (Placeholders)

> *Place project screenshots below when publishing to your GitHub repository:*

| Dashboard Overview | Farmers Directory |
| :---: | :---: |
| ![Dashboard](https://via.placeholder.com/600x340?text=Dashboard+Overview) | ![Farmers Directory](https://via.placeholder.com/600x340?text=Farmers+Directory) |

| Add Farmer Form | Farmer Profile Details |
| :---: | :---: |
| ![Add Farmer](https://via.placeholder.com/600x340?text=Add+Farmer+Form) | ![Farmer Profile](https://via.placeholder.com/600x340?text=Farmer+Profile+View) |

---

## 🔮 Future Enhancements

- [ ] **Export to CSV/Excel**: Allow exporting farmer registries and crop distribution reports to CSV.
- [ ] **Yield & Harvest Tracking**: Add a secondary table tracking annual harvest yield and revenue per farmer.
- [ ] **Authentication & Roles**: Implement user authentication (Admin vs. Field Officer roles) using Flask-Login.
- [ ] **Interactive Charts**: Integrate Chart.js for graphical visualization of land area by crop type.
- [ ] **Pagination**: Add server-side pagination for scaling to tens of thousands of records.

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
