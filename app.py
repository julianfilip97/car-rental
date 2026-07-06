from flask import Flask, jsonify
from main import RentalCompany, Car

app = Flask(__name__)

# Create company with examples
company = RentalCompany("Fast Cars")
company.add_car(Car("WA12345", "Toyota", "Yaris", 150))
company.add_car(Car("GD67890", "BMW", "X5", 400))

@app.route("/")
def home():
    return 'Welcome to Car Rental Company'

@app.route("/cars")
def cars():
    return jsonify([car.to_dict() for car in company.fleet])

@app.route("/cars/available")
def available_cars():
    return jsonify([car.to_dict() for car in company.fleet if not car.is_rented])

@app.route("/cars/rent/<registration>", methods=["POST"])
def rent_car(registration):
    try:
        company.rent_car(registration)
        return jsonify({"message": f"Car {registration} rented successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    
@app.route("/cars/return/<registration>", methods=["POST"])
def return_car(registration):
    try:
        company.return_car(registration)
        return jsonify({"message": f"Car {registration} returned successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)