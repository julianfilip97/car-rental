# 🚗 Car Rental System

A web application for managing a car rental company, built with Python and Flask.

## Features

- Browse available cars
- Rent and return cars
- User registration and authentication
- Rental history tracking
- REST API

## Tech Stack

- **Python** - core language
- **Flask** - web framework
- **SQLAlchemy** - database ORM
- **SQLite** - database
- **Tailwind CSS** - styling
- **Flask-Login** - user authentication

## Installation

1. Clone the repository:
git clone https://github.com/julianfilip97/car-rental.git
cd car-rental


2. Install dependencies:

pip3 install -r requirements.txt


3. Create `.env` file:

SECRET_KEY=your-secret-key


4. Run the application:

python3 app_v2.py


5. Open in browser:

http://127.0.0.1:5000


## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/cars` | List all cars |
| POST | `/cars` | Add a new car |
| GET | `/cars/available` | List available cars |
| POST | `/cars/rent/<registration>` | Rent a car |
| POST | `/cars/return/<registration>` | Return a car |