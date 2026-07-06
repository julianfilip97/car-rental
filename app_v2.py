from flask import Flask, jsonify, request, render_template
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Konfiguracja bazy danych SQLite
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///car_rental.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Model bazy danych
class Car(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    registration = db.Column(db.String(20), unique=True, nullable=False)
    make = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    day_price = db.Column(db.Float, nullable=False)
    is_rented = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "registration": self.registration,
            "make": self.make,
            "model": self.model,
            "day_price": self.day_price,
            "is_rented": self.is_rented
        }

# Tworzenie bazy danych i przykładowych danych
with app.app_context():
    db.create_all()

@app.route("/")
def home():
    all_cars = Car.query.all()
    return render_template("index.html", cars=all_cars)

@app.route("/cars")
def cars():
    all_cars = Car.query.all()
    return jsonify([car.to_dict() for car in all_cars])

@app.route("/cars", methods=["POST"])
def add_car():
    data = request.get_json()

    required_fields = ["registration", "make", "model", "day_price"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing field: {field}"}), 400

    car = Car(
        registration=data["registration"],
        make=data["make"],
        model=data["model"],
        day_price=data["day_price"]
    )
    db.session.add(car)
    db.session.commit()
    return jsonify({"message": f"Car {car.registration} added successfully"}), 201

@app.route("/cars/rent/<registration>", methods=["POST"])
def rent_car(registration):
    car = Car.query.filter_by(registration=registration).first()
    if car is None:
        return jsonify({"message": f"Car with registration {registration} does not exist"}), 404
    elif car.is_rented == True:
        return jsonify({"message": f"Car with registration {registration} is currently rented"}), 400
    else:
        car.is_rented = True
        db.session.commit()
        return jsonify({"message": f"Car {registration} was successfully rented"}), 200
    
@app.route("/cars/return/<registration>", methods=["POST"])
def return_car(registration):
    car = Car.query.filter_by(registration=registration).first()
    if car is None:
        return jsonify({"message": f"Car with registration {registration} does not exist"}), 404
    elif car.is_rented == False:
        return jsonify({"message": f"Car with registration {registration} is not currently rented"}), 400
    else:
        car.is_rented = False
        db.session.commit()
        return jsonify({"message": f"Car {registration} was successfully returned"}), 200

if __name__ == "__main__":
    app.run(debug=True)