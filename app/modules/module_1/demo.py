from .implementations import ElectricCar, ElectricVan, ElectricMinibus, VehicleService
from .repository import VehicleRepository


# Modül 1 araç yönetimi, servis, repository ve çok biçimlilik demosunu çalıştırır.
def demo_calistir():
    repo = VehicleRepository()
    service = VehicleService(repo)

    car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, seat_count=5, battery_level=85.0)
    van = ElectricVan("V002", "06DEF456", "Ford E-Transit", 68.0, cargo_capacity_kg=1200.0, battery_level=40.0)
    minibus = ElectricMinibus("V003", "35GHI789", "Mercedes-Benz eSprinter", 88.0, passenger_capacity=18, battery_level=15.0)

    service.add_vehicle(car)
    service.add_vehicle(van)
    service.add_vehicle(minibus)

    print("--- Filo Özeti (Çok Biçimlilik) ---")
    for line in service.get_fleet_summary():
        print(line)

    print(f"\nToplam Filo Menzili: {service.calculate_total_fleet_range()} km")
    print(f"Ortalama Batarya: %{VehicleService.calculate_average_battery(repo.get_all())}")

    print("\n--- Durum Değişikliği ve Güncelleme ---")
    service.change_status("V002", "charging")
    service.update_vehicle("V001", battery_level=70.0)
    print("Güncellenen Araç:", service.find_by_plate("34abc123"))

    print("\n--- Düşük Bataryalı Araçlar ---")
    for v in service.get_low_battery_vehicles(20.0):
        print(v)

    print("\n--- Hata Yönetimi Testi ---")
    try:
        car.battery_level = 150.0
    except ValueError as hata:
        print("Beklenen hata yakalandı:", hata)

    print("\n--- Durum İstatistikleri ---")
    print(repo.count_by_status())


if __name__ == "__main__":
    demo_calistir()