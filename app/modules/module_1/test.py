from app.modules.module_1.implementations import (
    ElectricCar,
    ElectricVan,
    ElectricMinibus,
    VehicleService,
)
from app.modules.module_1.repository import VehicleRepository


# Araç oluşturma testini çalıştırır.
def test_vehicle_creation():
    car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, seat_count=5, battery_level=80.0)
    if car.vehicle_id == "V001" and car.plate == "34ABC123" and car.get_vehicle_type() == "ElectricCar":
        print("BASARILI: test_vehicle_creation")
    else:
        print("HATA: test_vehicle_creation")


# Geçersiz batarya değerinin hata fırlattığını test eder.
def test_invalid_battery_level():
    try:
        ElectricCar("V004", "34XYZ999", "Togg T10X", 88.5, battery_level=120.0)
        print("HATA: test_invalid_battery_level (Hata fırlatılmadı)")
    except ValueError:
        print("BASARILI: test_invalid_battery_level")


# Geçerli ve geçersiz durum değişikliklerini test eder.
def test_status_change():
    repo = VehicleRepository()
    service = VehicleService(repo)
    car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, battery_level=80.0)
    service.add_vehicle(car)
    service.change_status("V001", "on_trip")

    try:
        service.change_status("V001", "broken")
        print("HATA: test_status_change (Geçersiz durum kabul edildi)")
    except ValueError:
        if car.status == "on_trip":
            print("BASARILI: test_status_change")
        else:
            print("HATA: test_status_change")


# Repository ekleme, bulma ve silme işlemlerini test eder.
def test_repository_crud():
    repo = VehicleRepository()
    car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0)
    repo.add(car)
    repo.delete("V001")

    try:
        repo.delete("V999")
        print("HATA: test_repository_crud (Olmayan araç silindi)")
    except KeyError:
        if repo.get_by_id("V001") is None:
            print("BASARILI: test_repository_crud")
        else:
            print("HATA: test_repository_crud")


# Servis plaka arama ve düşük batarya filtrelemesini test eder.
def test_service_operations():
    repo = VehicleRepository()
    service = VehicleService(repo)
    car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, battery_level=80.0)
    minibus = ElectricMinibus("V003", "35GHI789", "Karsan e-Jest", 88.0, passenger_capacity=18, battery_level=15.0)
    service.add_vehicle(car)
    service.add_vehicle(minibus)

    low_battery = service.get_low_battery_vehicles(threshold=20.0)
    if service.find_by_plate("34abc123") == car and len(low_battery) == 1:
        print("BASARILI: test_service_operations")
    else:
        print("HATA: test_service_operations")


if __name__ == "__main__":
    test_vehicle_creation()
    test_invalid_battery_level()
    test_status_change()
    test_repository_crud()
    test_service_operations()