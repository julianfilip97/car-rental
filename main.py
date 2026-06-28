class CarNotAvailableError(Exception):
    pass

class CarNotFoundError(Exception):
    pass

class CarNotRentedError(Exception):
    pass

class Car:
    def __init__(self, registration, make, model, day_price):
        self.registration = registration
        self.make = make
        self.model = model
        self.day_price = day_price
        self.is_rented = False # False by default

    def __repr__(self):
        return f'{self.make} {self.model} [{self.registration}] | {self.day_price} zł/day | {"Taken" if self.is_rented else "Available"}'
    
    def to_dict(self):
        return {
            "registration": self.registration,
            "make": self.make,
            "model": self.model,
            "day_price": self.day_price,
            "is_rented": self.is_rented
        }
    
class RentalCompany:
    def __init__(self, name):
        self.name = name
        self.fleet = []

    def add_car(self, car):
        self.fleet.append(car)
        print(f'Added {car} to fleet')

    def show_available(self):
        for car in self.fleet:
            if car.is_rented == False:
                print(car)

    def log_transaction(func):
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            with open("transactions.txt", "a") as f:
                f.write(f"Transaction: {func.__name__} | args: {args[1]}\n")
            return result
        return wrapper
                
    @log_transaction
    def rent_car(self, registration):
        for car in self.fleet:
            if car.registration == registration:
                if car.is_rented == True:
                    raise CarNotAvailableError('Car is already rented')
                else:
                    car.is_rented = True
                    print(f'You have succesfully rented a car: {car}')
                    return # if car is found the loop stops
            
        raise CarNotFoundError(f'Car with registration number {registration} not found')

    @log_transaction
    def return_car(self, registration):
        for car in self.fleet:
            if car.registration == registration:
                if car.is_rented == True:
                    car.is_rented = False
                    print(f'You have succesfully returned {car}')
                    return
                else:
                    raise CarNotRentedError(f'Car {car} is not currently rented')
                
        raise CarNotFoundError(f'Car with registration number {registration} not found')
    
    def generate_report(self):
        with open("report.txt", "w") as f:
            f.write(f"=== {self.name} - Fleet Report ===\n")
            for car in self.fleet:
                f.write(f"{car}\n")
        print("Report saved to report.txt")


# Test data
# company = RentalCompany("Fast Cars")

# car1 = Car("WA 12345", "Toyota", "Yaris", 150)
# car2 = Car("GD 67890", "BMW", "X5", 400)

# company.add_car(car1)
# company.add_car(car2)

# company.show_available()
# company.rent_car("WA 12345")
# company.show_available()
# company.generate_report()