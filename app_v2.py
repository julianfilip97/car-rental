from flask import Flask, jsonify, request, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "fallback-key")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///car_rental.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Konfiguracja bazy danych SQLite
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///car_rental.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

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

class RentalHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    car_id = db.Column(db.Integer, db.ForeignKey("car.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    action = db.Column(db.String(10), nullable=False)  # "rent" lub "return"
    timestamp = db.Column(db.DateTime, default=db.func.now())

    car = db.relationship("Car", backref="history")
    user = db.relationship("User", backref="history")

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
        history = RentalHistory(car_id=car.id, user_id=current_user.id, action="rent")
        db.session.add(history)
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
        history = RentalHistory(car_id=car.id, user_id=current_user.id, action="return")
        db.session.add(history)
        db.session.commit()
        return jsonify({"message": f"Car {registration} was successfully returned"}), 200
    
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = request.get_json(force=True)
        hashed_password = generate_password_hash(data["password"])
        user = User(username=data["username"], password=hashed_password)
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "User registered successfully"}), 201
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.get_json(force=True)
        user = User.query.filter_by(username=data["username"]).first()
        if user and check_password_hash(user.password, data["password"]):
            login_user(user)
            return jsonify({"message": "Logged in successfully"})
        return jsonify({"message": "Invalid username or password"}), 401
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))

@app.route("/history")
@login_required
def history():
    rentals = RentalHistory.query.filter_by(user_id=current_user.id).all()
    return render_template("history.html", rentals=rentals)

if __name__ == "__main__":
    app.run(debug=True)