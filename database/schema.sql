-- Schema for Farmer Record Management System
CREATE TABLE IF NOT EXISTS farmers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT NOT NULL,
    location TEXT NOT NULL,
    crop_type TEXT NOT NULL,
    farm_size REAL NOT NULL,
    registration_date TEXT NOT NULL
);
