from .implementations import (
    ElectricCar,
    ElectricVan,
    ElectricMinibus,
    ElectricTruck,
    ElectricScooter,
    VehicleService,
)
from .repository import VehicleRepository


# Demo ve menü için beş farklı türde örnek elektrikli araç oluşturup servise ekler.
def ornek_filo_olustur(service: VehicleService):
    vehicles = [
        ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, seat_count=5, battery_level=85.0),
        ElectricVan("V002", "06DEF456", "Ford E-Transit", 68.0, cargo_capacity_kg=1200.0, battery_level=45.0),
        ElectricMinibus("V003", "35GHI789", "Karsan e-Jest", 88.0, passenger_capacity=18, battery_level=15.0),
        ElectricTruck("V004", "41JKL012", "Volvo FH Electric", 540.0, max_payload_tons=25.0, axle_count=4, battery_level=70.0),
        ElectricScooter("V005", "19MNO345", "Segway Ninebot Max", 0.55, max_speed_kmh=25, is_foldable=True, battery_level=90.0),
    ]
    for vehicle in vehicles:
        if not service._repository.exists(vehicle.vehicle_id):
            service.add_vehicle(vehicle)


# Tüm araç türleri, çok biçimlilik, bakım, şarj ve sefer senaryolarını otomatik çalıştırır.
def otomatik_demo_calistir(service: VehicleService, repo: VehicleRepository):
    ornek_filo_olustur(service)
    print("\n=== FİLO ÖZETİ (ÇOK BİÇİMLİLİK) ===")
    for line in service.get_fleet_summary():
        print(line)

    print(f"\nToplam Filo Menzili: {service.calculate_total_fleet_range()} km")
    print(f"Ortalama Batarya: %{VehicleService.calculate_average_battery(repo.get_all())}")

    print("\n=== KAMYON YÜKLEME VE MENZİL ETKİSİ ===")
    truck = repo.get_by_id("V004")
    print(f"Boş kamyon menzili: {truck.calculate_range()} km")
    truck.load_cargo(15.0)
    print(f"15 ton yüklü kamyon menzili: {truck.calculate_range()} km")

    print("\n=== SCOOTER KİLİT VE SEFER İŞLEMİ ===")
    scooter = repo.get_by_id("V005")
    scooter.unlock()
    print(f"Scooter durumu (kilidi açıldı): {scooter.status}, kilitli mi: {scooter.is_locked}")
    scooter.lock()
    print(f"Scooter durumu (kilitlendi): {scooter.status}, kilitli mi: {scooter.is_locked}")

    print("\n=== SEFER SİMÜLASYONU ===")
    trip_result = service.simulate_trip("V001", 100.0)
    print("Sefer sonucu:", trip_result)

    print("\n=== DÜŞÜK BATARYA TOPLU ŞARJ ===")
    charged = service.charge_all_low_battery(threshold=20.0, target_level=80.0)
    print("Şarj edilen araç kayıtları:", charged)

    print("\n=== BAKIM SÜRECİ ===")
    maint_log = service.start_maintenance("V002", "Fren balatası kontrolü", 3500.0)
    print("Bakım başlatıldı:", maint_log)
    completed_log = service.complete_maintenance("V002")
    print("Bakım tamamlandı:", completed_log)

    print("\n=== EN UYGUN ARAÇ SEÇİMİ (150 km) ===")
    best = service.find_best_vehicle_for_trip(150.0)
    print("Önerilen araç:", best if best else "Uygun araç yok")

    print("\n=== HATA YÖNETİMİ KONTROLÜ ===")
    try:
        repo.get_by_id("V001").battery_level = 150.0
    except ValueError as err:
        print("Beklenen batarya hatası yakalandı:", err)

    print("\n=== FİLO SAĞLIK RAPORU ===")
    for key, value in service.get_fleet_health_report().items():
        print(f"- {key}: {value}")


# Kullanıcıdan alınan bilgilerle yeni elektrikli araç oluşturup sisteme ekler.
def menu_arac_ekle(service: VehicleService):
    print("\nTür seçin: 1-Car, 2-Van, 3-Minibus, 4-Truck, 5-Scooter")
    choice = input("Seçim: ").strip()
    vehicle_id = input("Araç ID: ").strip()
    plate = input("Plaka: ").strip()
    model = input("Model: ").strip()
    capacity = float(input("Batarya Kapasitesi (kWh): "))
    battery = float(input("Batarya Seviyesi (0-100): "))

    if choice == "1":
        seats = int(input("Koltuk Sayısı: "))
        vehicle = ElectricCar(vehicle_id, plate, model, capacity, seat_count=seats, battery_level=battery)
    elif choice == "2":
        cargo = float(input("Yük Kapasitesi (kg): "))
        vehicle = ElectricVan(vehicle_id, plate, model, capacity, cargo_capacity_kg=cargo, battery_level=battery)
    elif choice == "3":
        passengers = int(input("Yolcu Kapasitesi: "))
        vehicle = ElectricMinibus(vehicle_id, plate, model, capacity, passenger_capacity=passengers, battery_level=battery)
    elif choice == "4":
        tons = float(input("Maksimum Tonaj: "))
        axles = int(input("Aks Sayısı: "))
        vehicle = ElectricTruck(vehicle_id, plate, model, capacity, max_payload_tons=tons, axle_count=axles, battery_level=battery)
    elif choice == "5":
        speed = int(input("Maksimum Hız (km/s): "))
        vehicle = ElectricScooter(vehicle_id, plate, model, capacity, max_speed_kmh=speed, battery_level=battery)
    else:
        raise ValueError("Geçersiz araç türü seçimi.")

    service.add_vehicle(vehicle)
    print(f"Araç eklendi: {vehicle}")


# Kullanıcıdan alınan ID ve yeni durum bilgisiyle aracın durumunu günceller.
def menu_durum_guncelle(service: VehicleService):
    vehicle_id = input("Araç ID: ").strip()
    new_status = input("Yeni durum (available, on_trip, charging, maintenance): ").strip()
    service.change_status(vehicle_id, new_status)
    print(f"{vehicle_id} durumu '{new_status}' olarak güncellendi.")


# Kullanıcıdan alınan bilgilerle aracı bakıma alır veya bakımını tamamlar.
def menu_bakim_islemi(service: VehicleService):
    action = input("1-Bakım Başlat, 2-Bakım Tamamla: ").strip()
    vehicle_id = input("Araç ID: ").strip()
    if action == "1":
        reason = input("Bakım sebebi: ").strip()
        cost = float(input("Tahmini maliyet: "))
        record = service.start_maintenance(vehicle_id, reason, cost)
        print("Bakım kaydı açıldı:", record)
    elif action == "2":
        record = service.complete_maintenance(vehicle_id)
        print("Bakım tamamlandı:", record)
    else:
        raise ValueError("Geçersiz bakım işlemi seçimi.")


# Kullanıcıdan alınan yüzde miktarı kadar aracı şarj eder.
def menu_sarj_islemi(service: VehicleService):
    vehicle_id = input("Araç ID: ").strip()
    amount = float(input("Eklenecek şarj yüzdesi: "))
    log = service.charge_vehicle(vehicle_id, amount)
    print("Şarj tamamlandı:", log)


# Kullanıcıdan alınan mesafe bilgisiyle sefer simülasyonu çalıştırır.
def menu_sefer_simulasyonu(service: VehicleService):
    vehicle_id = input("Araç ID: ").strip()
    distance = float(input("Mesafe (km): "))
    result = service.simulate_trip(vehicle_id, distance)
    print("Sefer sonucu:", result)


# Filo özetini, batarya sıralamasını ve sağlık raporunu ekrana yazdırır.
def menu_rapor_goster(service: VehicleService, repo: VehicleRepository):
    print("\n--- Araç Listesi (Bataryaya Göre Sıralı) ---")
    for vehicle in repo.sort_by_battery(descending=True):
        print(f"{vehicle} | Menzil: {vehicle.calculate_range()} km")
    print("\n--- Sağlık Raporu ---")
    for key, value in service.get_fleet_health_report().items():
        print(f"{key}: {value}")


# Terminal üzerinden etkileşimli filo yönetim menüsünü çalıştırır.
def interaktif_menu(service: VehicleService, repo: VehicleRepository):
    ornek_filo_olustur(service)
    while True:
        print("\n=== MODÜL 1: ARAÇ YÖNETİM MENÜSÜ ===")
        print("1. Araçları Listele ve Rapor Al")
        print("2. Yeni Araç Ekle")
        print("3. Araç Durumu Değiştir")
        print("4. Bakım İşlemi")
        print("5. Araç Şarj Et")
        print("6. Sefer Simülasyonu")
        print("7. Plaka ile Araç Bul")
        print("0. Çıkış")
        choice = input("Seçiminiz: ").strip()

        try:
            if choice == "1":
                menu_rapor_goster(service, repo)
            elif choice == "2":
                menu_arac_ekle(service)
            elif choice == "3":
                menu_durum_guncelle(service)
            elif choice == "4":
                menu_bakim_islemi(service)
            elif choice == "5":
                menu_sarj_islemi(service)
            elif choice == "6":
                menu_sefer_simulasyonu(service)
            elif choice == "7":
                plate = input("Plaka: ").strip()
                found = service.find_by_plate(plate)
                print(found if found else "Araç bulunamadı.")
            elif choice == "0":
                print("Menüden çıkılıyor.")
                break
            else:
                print("Geçersiz seçim.")
        except (ValueError, KeyError, TypeError) as err:
            print(f"İşlem hatası: {err}")


# Modül 1 demo başlangıç noktası olarak otomatik senaryoyu çalıştırır.
def demo_calistir():
    repo = VehicleRepository()
    service = VehicleService(repo)
    otomatik_demo_calistir(service, repo)


if __name__ == "__main__":
    demo_calistir()