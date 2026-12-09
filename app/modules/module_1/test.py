import unittest
from app.modules.module_1.implementations import (
    ElectricCar,
    ElectricVan,
    ElectricMinibus,
    ElectricTruck,
    ElectricScooter,
    VehicleService,
)
from app.modules.module_1.repository import VehicleRepository


# Araç alt sınıflarının oluşturma, özellik ve menzil davranışlarını test eder.
class TestVehicles(unittest.TestCase):
    # Her testten önce örnek araç nesnelerini hazırlar.
    def setUp(self):
        self.car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, seat_count=5, battery_level=80.0)
        self.van = ElectricVan("V002", "06DEF456", "Ford E-Transit", 68.0, cargo_capacity_kg=1200.0, battery_level=50.0)
        self.minibus = ElectricMinibus("V003", "35GHI789", "Karsan e-Jest", 88.0, passenger_capacity=18, battery_level=15.0)
        self.truck = ElectricTruck("V004", "41JKL012", "Volvo FH Electric", 500.0, max_payload_tons=20.0, axle_count=4, battery_level=80.0)
        self.scooter = ElectricScooter("V005", "19MNO345", "Segway Max", 0.55, max_speed_kmh=25, is_foldable=True, battery_level=90.0)

    # ElectricCar temel alanlarını, türünü ve sözlük dönüşümünü doğrular.
    def test_electric_car_creation(self):
        self.assertEqual(self.car.vehicle_id, "V001")
        self.assertEqual(self.car.plate, "34ABC123")
        self.assertEqual(self.car.seat_count, 5)
        self.assertEqual(self.car.get_vehicle_type(), "ElectricCar")
        self.assertGreater(self.car.calculate_range(), 0)
        self.assertIn("seat_count", self.car.to_dict())

    # ElectricVan yük kapasitesi ve hatalı kapasite reddi testini yapar.
    def test_electric_van_creation_and_validation(self):
        self.assertEqual(self.van.cargo_capacity_kg, 1200.0)
        self.assertEqual(self.van.get_vehicle_type(), "ElectricVan")
        self.assertGreater(self.van.calculate_range(), 0)
        with self.assertRaises(ValueError):
            ElectricVan("V20", "06AA11", "Van", 60.0, cargo_capacity_kg=-50.0)

    # ElectricMinibus yolcu kapasitesi ve geçersiz değer reddi testini yapar.
    def test_electric_minibus_creation_and_validation(self):
        self.assertEqual(self.minibus.passenger_capacity, 18)
        self.assertEqual(self.minibus.get_vehicle_type(), "ElectricMinibus")
        self.assertGreater(self.minibus.calculate_range(), 0)
        with self.assertRaises(ValueError):
            ElectricMinibus("V30", "35BB22", "Bus", 80.0, passenger_capacity=0)

    # ElectricTruck yükleme, boşaltma ve yükün menzile etkisini test eder.
    def test_electric_truck_cargo_and_range(self):
        empty_range = self.truck.calculate_range()
        self.truck.load_cargo(10.0)
        loaded_range = self.truck.calculate_range()
        self.assertEqual(self.truck.current_load_tons, 10.0)
        self.assertLess(loaded_range, empty_range)
        with self.assertRaises(ValueError):
            self.truck.load_cargo(15.0)
        with self.assertRaises(ValueError):
            self.truck.load_cargo(-2.0)
        self.truck.unload_cargo()
        self.assertEqual(self.truck.current_load_tons, 0.0)
        self.assertEqual(self.truck.calculate_range(), empty_range)

    # ElectricTruck aks sayısı ve tonaj sınırlarını doğrular.
    def test_electric_truck_invalid_limits(self):
        with self.assertRaises(ValueError):
            ElectricTruck("V40", "41CC33", "Truck", 400.0, axle_count=8)
        with self.assertRaises(ValueError):
            ElectricTruck("V41", "41CC34", "Truck", 400.0, max_payload_tons=50.0)

    # ElectricScooter kilit açma, kilitleme ve hız limiti doğrulamasını test eder.
    def test_electric_scooter_lock_and_speed(self):
        self.assertTrue(self.scooter.is_locked)
        self.assertEqual(self.scooter.status, "available")
        self.scooter.unlock()
        self.assertFalse(self.scooter.is_locked)
        self.assertEqual(self.scooter.status, "on_trip")
        with self.assertRaises(ValueError):
            self.scooter.unlock()
        self.scooter.lock()
        self.assertTrue(self.scooter.is_locked)
        self.assertEqual(self.scooter.status, "available")
        with self.assertRaises(ValueError):
            ElectricScooter("V50", "19DD44", "Scooter", 0.5, max_speed_kmh=60)

    # Geçersiz batarya seviyesi, kapasite ve durum atamalarını test eder.
    def test_invalid_battery_and_status(self):
        with self.assertRaises(ValueError):
            ElectricCar("V10", "34AA10", "Model", 70.0, battery_level=120.0)
        with self.assertRaises(ValueError):
            ElectricCar("V11", "34AA11", "Model", 70.0, battery_level=-5.0)
        with self.assertRaises(ValueError):
            self.car.battery_level = 105.0
        with self.assertRaises(ValueError):
            self.car.status = "broken"
        with self.assertRaises(ValueError):
            ElectricCar("V12", "34AA12", "Model", -10.0)


# VehicleRepository ekleme, silme, filtreleme, sıralama ve JSON işlemlerini test eder.
class TestVehicleRepository(unittest.TestCase):
    # Her testten önce beş araçla dolu temiz bir repository oluşturur.
    def setUp(self):
        self.repo = VehicleRepository()
        self.car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, seat_count=5, battery_level=80.0)
        self.van = ElectricVan("V002", "06DEF456", "Ford E-Transit", 68.0, cargo_capacity_kg=1200.0, battery_level=50.0, status="charging")
        self.minibus = ElectricMinibus("V003", "35GHI789", "Karsan e-Jest", 88.0, passenger_capacity=18, battery_level=15.0, status="maintenance")
        self.truck = ElectricTruck("V004", "41JKL012", "Volvo FH Electric", 540.0, max_payload_tons=25.0, axle_count=4, battery_level=70.0)
        self.scooter = ElectricScooter("V005", "19MNO345", "Segway Max", 0.55, max_speed_kmh=25, battery_level=90.0)
        for vehicle in (self.car, self.van, self.minibus, self.truck, self.scooter):
            self.repo.add(vehicle)

    # Temel ekleme, bulma, güncelleme ve silme işlemlerini doğrular.
    def test_crud_operations(self):
        self.assertEqual(self.repo.count(), 5)
        self.assertTrue(self.repo.exists("V001"))
        self.assertFalse(self.repo.exists("V999"))
        self.assertEqual(self.repo.get_by_id("V002"), self.van)
        self.assertEqual(self.repo.get_by_plate("34abc123"), self.car)
        with self.assertRaises(ValueError):
            self.repo.add(self.car)
        self.car.battery_level = 65.0
        self.repo.update(self.car)
        self.assertEqual(self.repo.get_by_id("V001").battery_level, 65.0)
        self.repo.delete("V005")
        self.assertEqual(self.repo.count(), 4)
        self.assertIsNone(self.repo.get_by_id("V005"))
        with self.assertRaises(KeyError):
            self.repo.delete("V999")

    # Durum, tür, model ve batarya aralığı filtrelemelerini test eder.
    def test_filtering_and_search(self):
        self.assertEqual(len(self.repo.filter_by_status("charging")), 1)
        self.assertEqual(len(self.repo.filter_by_type("ElectricTruck")), 1)
        self.assertEqual(len(self.repo.search_by_model("tesla")), 1)
        self.assertEqual(len(self.repo.filter_by_battery_range(50.0, 90.0)), 4)
        self.assertEqual(len(self.repo.get_available_vehicles()), 3)
        with self.assertRaises(ValueError):
            self.repo.filter_by_battery_range(80.0, 20.0)

    # Batarya ve menzil sıralaması ile istatistik metotlarını test eder.
    def test_sorting_and_counts(self):
        by_battery = self.repo.sort_by_battery(descending=True)
        self.assertEqual(by_battery[0].vehicle_id, "V005")
        self.assertEqual(by_battery[-1].vehicle_id, "V003")
        by_range = self.repo.sort_by_range(descending=True)
        self.assertGreaterEqual(by_range[0].calculate_range(), by_range[-1].calculate_range())
        self.assertEqual(self.repo.count_by_status()["charging"], 1)
        self.assertEqual(self.repo.count_by_type()["ElectricCar"], 1)
        self.assertEqual(self.repo.get_highest_battery_by_type("ElectricCar").vehicle_id, "V001")
        self.repo.clear()
        self.assertEqual(self.repo.count(), 0)

    # JSON kaydetme, okuma ve eksik dosya hata yönetimini test eder.
    def test_json_persistence(self):
        temp_file = "temp_test_vehicles.json"
        self.repo.save_to_json(temp_file)
        loaded = self.repo.load_raw_from_json(temp_file)
        self.assertEqual(len(loaded), 5)
        self.assertEqual(loaded[0]["vehicle_id"], "V001")
        with self.assertRaises(FileNotFoundError):
            self.repo.load_raw_from_json("olmayan_dosya.json")


# VehicleService iş kurallarını, bakım, şarj ve sefer simülasyonunu test eder.
class TestVehicleService(unittest.TestCase):
    # Her testten önce temiz repository ve servis katmanını hazırlar.
    def setUp(self):
        self.repo = VehicleRepository()
        self.service = VehicleService(self.repo)
        self.car = ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, seat_count=5, battery_level=80.0)
        self.van = ElectricVan("V002", "06DEF456", "Ford E-Transit", 68.0, cargo_capacity_kg=1200.0, battery_level=50.0)
        self.minibus = ElectricMinibus("V003", "35GHI789", "Karsan e-Jest", 88.0, passenger_capacity=18, battery_level=15.0)
        self.scooter = ElectricScooter("V005", "19MNO345", "Segway Max", 0.55, max_speed_kmh=25, battery_level=90.0)
        for vehicle in (self.car, self.van, self.minibus, self.scooter):
            self.service.add_vehicle(vehicle)

    # Durum değişikliği, plaka arama ve çok biçimlilik metotlarını test eder.
    def test_status_plate_and_polymorphism(self):
        self.service.change_status("V001", "on_trip")
        self.assertEqual(self.car.status, "on_trip")
        with self.assertRaises(ValueError):
            self.service.change_status("V001", "invalid")
        self.assertEqual(self.service.find_by_plate("06def456"), self.van)
        self.assertEqual(len(self.service.get_low_battery_vehicles(20.0)), 1)
        self.assertEqual(len(self.service.get_fleet_summary()), 4)
        self.assertGreater(self.service.calculate_total_fleet_range(), 0)

    # Bakım başlatma, tamamlama, geçmiş ve toplam maliyet hesabını test eder.
    def test_maintenance_workflow(self):
        record = self.service.start_maintenance("V001", "Lastik değişimi", 4500.0)
        self.assertEqual(self.car.status, "maintenance")
        self.assertFalse(record["completed"])
        completed = self.service.complete_maintenance("V001")
        self.assertEqual(self.car.status, "available")
        self.assertTrue(completed["completed"])
        self.assertEqual(self.service.get_total_maintenance_cost(), 4500.0)
        self.assertEqual(len(self.service.get_maintenance_history("V001")), 1)
        with self.assertRaises(ValueError):
            self.service.complete_maintenance("V001")

    # Tekil şarj, toplu düşük batarya şarjı ve şarj geçmişini test eder.
    def test_charging_workflow(self):
        log = self.service.charge_vehicle("V002", 30.0)
        self.assertEqual(log["before"], 50.0)
        self.assertEqual(log["after"], 80.0)
        bulk = self.service.charge_all_low_battery(threshold=20.0, target_level=85.0)
        self.assertEqual(len(bulk), 1)
        self.assertEqual(self.minibus.battery_level, 85.0)
        self.assertEqual(len(self.service.get_charge_history()), 2)
        with self.assertRaises(ValueError):
            self.service.charge_vehicle("V001", -10.0)

    # Sefer simülasyonu, en uygun araç seçimi ve filo sağlık raporunu test eder.
    def test_trip_simulation_and_health_report(self):
        trip = self.service.simulate_trip("V001", 100.0)
        self.assertGreater(trip["consumed_percent"], 0)
        self.assertLess(trip["remaining_battery"], 80.0)
        with self.assertRaises(ValueError):
            self.service.simulate_trip("V005", 500.0)
        best = self.service.find_best_vehicle_for_trip(100.0)
        self.assertIsNotNone(best)
        self.assertGreaterEqual(best.calculate_range(), 100.0)
        report = self.service.get_fleet_health_report()
        self.assertEqual(report["total_vehicles"], 4)
        self.assertGreater(report["average_battery"], 0)

        # ElectricVan ve ElectricMinibus sözlük dönüşümlerinin ek alanlarını test eder.
    def test_subclass_to_dict_fields(self):
        van_dict = self.van.to_dict()
        bus_dict = self.minibus.to_dict()
        self.assertEqual(van_dict["cargo_capacity_kg"], 1200.0)
        self.assertEqual(bus_dict["passenger_capacity"], 18)

    # Araç plaka ve model güncelleme ile çakışan plaka reddi testini yapar.
    def test_update_vehicle_info(self):
        updated = self.service.update_vehicle_info("V001", new_plate="34NEW001", new_model="Tesla Model Y")
        self.assertEqual(updated.plate, "34NEW001")
        self.assertEqual(updated.model, "Tesla Model Y")
        with self.assertRaises(ValueError):
            self.service.update_vehicle_info("V001", new_plate="06DEF456")
        with self.assertRaises(KeyError):
            self.service.update_vehicle_info("V999", new_model="Togg")

    # Toplu durum güncelleme ve eksik araç hata yönetimini test eder.
    def test_batch_change_status(self):
        ids = self.service.batch_change_status(["V001", "V002"], "charging")
        self.assertEqual(ids, ["V001", "V002"])
        self.assertEqual(self.car.status, "charging")
        self.assertEqual(self.van.status, "charging")
        with self.assertRaises(KeyError):
            self.service.batch_change_status(["V001", "V999"], "available")
        with self.assertRaises(ValueError):
            self.service.batch_change_status(["V001"], "invalid_status")

    # Şarj süresi tahmini ve geçersiz parametre kontrollerini test eder.
    def test_estimate_charging_hours(self):
        hours = self.service.estimate_charging_hours("V001", charger_power_kw=15.0, target_level=100.0)
        self.assertEqual(hours, 1.0)
        already_above = self.service.estimate_charging_hours("V001", charger_power_kw=22.0, target_level=70.0)
        self.assertEqual(already_above, 0.0)
        with self.assertRaises(ValueError):
            self.service.estimate_charging_hours("V001", charger_power_kw=0)
        with self.assertRaises(ValueError):
            self.service.estimate_charging_hours("V001", target_level=120.0)
        with self.assertRaises(KeyError):
            self.service.estimate_charging_hours("V999")

    # Mesafeye uygun araç filtreleme ve en yüksek menzilli araç seçimini test eder.
    def test_distance_and_top_range_queries(self):
        suitable = self.service.get_vehicles_for_distance(100.0)
        self.assertTrue(all(v.calculate_range() >= 100.0 for v in suitable))
        with self.assertRaises(ValueError):
            self.service.get_vehicles_for_distance(-10.0)
        top_two = self.service.get_top_range_vehicles(limit=2)
        self.assertEqual(len(top_two), 2)
        self.assertGreaterEqual(top_two[0].calculate_range(), top_two[1].calculate_range())
        with self.assertRaises(ValueError):
            self.service.get_top_range_vehicles(limit=0)

    # Araç türlerine göre filo analitiği hesaplamasını doğrular.
    def test_type_analytics(self):
        analytics = self.service.get_type_analytics()
        self.assertIn("ElectricCar", analytics)
        self.assertIn("ElectricVan", analytics)
        self.assertEqual(analytics["ElectricCar"]["count"], 1)
        self.assertEqual(analytics["ElectricCar"]["avg_battery"], 80.0)
        self.assertGreater(analytics["ElectricCar"]["total_range_km"], 0)

    # Toplu bakım tamamlama ve kritik batarya uyarı üretimini test eder.
    def test_complete_all_maintenance_and_alerts(self):
        self.service.start_maintenance("V001", "Periyodik kontrol", 1500.0)
        self.service.start_maintenance("V002", "Batarya testi", 2000.0)
        done_ids = self.service.complete_all_maintenance()
        self.assertEqual(set(done_ids), {"V001", "V002"})
        self.assertEqual(self.car.status, "available")
        self.assertEqual(self.van.status, "available")
        alerts = self.service.get_battery_alerts(critical_threshold=20.0)
        self.assertEqual(len(alerts), 1)
        self.assertIn("V003", alerts[0])

        # Çok biçimlilik, statik metotlar ve uç hata durumlarını test eder.
class TestPolymorphismAndEdgeCases(unittest.TestCase):
    # Her testten önce beş farklı araç türüyle örnek liste ve servis kurar.
    def setUp(self):
        self.repo = VehicleRepository()
        self.service = VehicleService(self.repo)
        self.vehicles = [
            ElectricCar("V001", "34ABC123", "Tesla Model 3", 75.0, seat_count=5, battery_level=80.0),
            ElectricVan("V002", "06DEF456", "Ford E-Transit", 68.0, cargo_capacity_kg=1200.0, battery_level=50.0),
            ElectricMinibus("V003", "35GHI789", "Karsan e-Jest", 88.0, passenger_capacity=18, battery_level=40.0),
            ElectricTruck("V004", "41JKL012", "Volvo FH Electric", 500.0, max_payload_tons=20.0, axle_count=4, battery_level=70.0),
            ElectricScooter("V005", "19MNO345", "Segway Max", 0.55, max_speed_kmh=25, battery_level=90.0),
        ]
        for vehicle in self.vehicles:
            self.service.add_vehicle(vehicle)

    # Tüm alt sınıfların aynı döngüde çok biçimli menzil ve tür döndürdüğünü doğrular.
    def test_polymorphic_range_and_dict(self):
        types = [v.get_vehicle_type() for v in self.vehicles]
        ranges = [v.calculate_range() for v in self.vehicles]
        self.assertEqual(len(set(types)), 5)
        self.assertTrue(all(r > 0 for r in ranges))
        for vehicle in self.vehicles:
            data = vehicle.to_dict()
            self.assertEqual(data["vehicle_id"], vehicle.vehicle_id)
            self.assertEqual(data["vehicle_type"], vehicle.get_vehicle_type())

    # Statik ortalama batarya hesabını dolu ve boş listeler için test eder.
    def test_static_average_battery(self):
        avg = VehicleService.calculate_average_battery(self.vehicles)
        self.assertEqual(avg, 66.0)
        self.assertEqual(VehicleService.calculate_average_battery([]), 0.0)

    # Repository katmanındaki geçersiz giriş ve uç durum hatalarını test eder.
    def test_repository_edge_cases(self):
        with self.assertRaises(TypeError):
            self.repo.update("gecersiz_nesne")
        orphan = ElectricCar("V999", "34ZZZ999", "Togg T10X", 88.5)
        with self.assertRaises(KeyError):
            self.repo.update(orphan)
        with self.assertRaises(ValueError):
            self.repo.get_by_plate("   ")
        with self.assertRaises(ValueError):
            self.repo.search_by_model("")
        with self.assertRaises(ValueError):
            self.repo.filter_by_min_range(-5.0)
        self.assertIsNone(self.repo.get_highest_battery_by_type("OlmayanTur"))

    # Seferdeki araçların bakım ve şarj işlemlerini reddeden iş kurallarını test eder.
    def test_service_on_trip_restrictions(self):
        self.service.change_status("V001", "on_trip")
        with self.assertRaises(ValueError):
            self.service.start_maintenance("V001", "Kontrol", 500.0)
        with self.assertRaises(ValueError):
            self.service.charge_vehicle("V001", 10.0)
        with self.assertRaises(ValueError):
            self.service.simulate_trip("V001", 20.0)
        with self.assertRaises(ValueError):
            self.service.start_maintenance("V002", "   ", 100.0)
        with self.assertRaises(ValueError):
            self.service.start_maintenance("V002", "Bakım", -100.0)
        self.assertIsNone(self.service.find_best_vehicle_for_trip(99999.0))


if __name__ == "__main__":
    unittest.main(verbosity=2)