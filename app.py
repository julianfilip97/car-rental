from flask import Flask, jsonify
from main import RentalCompany, Car

app = Flask(__name__)

# Create company with examples
company = RentalCompany("Fast Cars")
company.add_car(Car("WA 12345", "Toyota", "Yaris", 150))
company.add_car(Car("GD 67890", "BMW", "X5", 400))

@app.route("/")
def home():
    return 'Welcome to Car Rental Company'

@app.route("/cars")
def cars():
    return jsonify([car.to_dict() for car in company.fleet])

@app.route("/cars/available")
def available_cars():
    return jsonify([car.to_dict() for car in company.fleet if not car.is_rented])

if __name__ == '__main__':
    app.run(debug=True)