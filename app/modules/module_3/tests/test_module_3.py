import os
import tempfile
import unittest

from app.modules.module_3.analytics import TripAnalytics
from app.modules.module_3.exceptions import (
    InsufficientBatteryError,
    InvalidTripDataError,
    InvalidTripStatusError,
    TripConflictError,
)
from app.modules.module_3.implementations import (
    DeliveryTrip,
    PassengerTrip,
    ServiceTrip,
)
from app.modules.module_3.repository import TripRepository
from app.modules.module_3.service import TripService
from app.modules.module_3.storage import TripStorage
from app.modules.module_3.validators import TripValidator


# Sefer alt sınıflarını ve temel metotları test eden sınıf
class TestTripModels(unittest.TestCase):
    # DeliveryTrip nesnesinin doğru oluşturulduğunu test eder
    def test_delivery_trip_creation(self):
        trip = DeliveryTrip(
            trip_id="TRP001",
            vehicle_id="EV01",
            driver_name="Ahmet Yılmaz",
            distance_km=50.0,
            trip_date="2026-12-07",
            delivery_count=10,
        )
        self.assertEqual(trip.trip_id, "TRP001")
        self.assertEqual(trip.vehicle_id, "EV01")
        self.assertEqual(trip.status, "planned")
        self.assertEqual(trip.delivery_count, 10)

    # PassengerTrip nesnesinin doğru oluşturulduğunu test eder
    def test_passenger_trip_creation(self):
        trip = PassengerTrip(
            trip_id="TRP002",
            vehicle_id="EV02",
            driver_name="Ayşe Demir",
            distance_km=30.0,
            trip_date="2026-12-07",
            passenger_count=4,
        )
        self.assertEqual(trip.trip_id, "TRP002")
        self.assertEqual(trip.passenger_count, 4)
        self.assertEqual(trip.to_dict()["trip_type"], "passenger")

    # ServiceTrip nesnesinin doğru oluşturulduğunu test eder
    def test_service_trip_creation(self):
        trip = ServiceTrip(
            trip_id="TRP003",
            vehicle_id="EV03",
            driver_name="Mehmet Kaya",
            distance_km=40.0,
            trip_date="2026-12-07",
            service_zone="Atakum",
        )
        self.assertEqual(trip.service_zone, "Atakum")
        self.assertEqual(trip.to_dict()["trip_type"], "service")

    # Batarya tüketiminin pozitif olduğunu ve mesafe arttıkça arttığını test eder
    def test_battery_consumption_scales_with_distance(self):
        short_trip = DeliveryTrip("TRP004", "EV01", "Ali", 20.0, "2026-12-07", 5)
        long_trip = DeliveryTrip("TRP005", "EV01", "Ali", 80.0, "2026-12-07", 5)
        self.assertGreater(short_trip.calculate_battery_consumption(), 0)
        self.assertGreater(
            long_trip.calculate_battery_consumption(),
            short_trip.calculate_battery_consumption(),
        )

    # Farklı sefer türlerinin to_dict() çıktısının gerekli alanları içerdiğini test eder
    def test_to_dict_contains_expected_keys(self):
        trip = DeliveryTrip("TRP006", "EV04", "Can", 25.0, "2026-12-07", 6)
        data = trip.to_dict()
        for key in ("trip_id", "vehicle_id", "driver_name", "distance_km", "trip_date", "status", "trip_type"):
            self.assertIn(key, data)
        self.assertEqual(data["trip_type"], "delivery")


# TripValidator doğrulama kurallarını test eden sınıf
class TestTripValidators(unittest.TestCase):
    # Geçerli sefer ID ve araç ID doğrulamalarını test eder
    def test_valid_ids(self):
        self.assertEqual(TripValidator.validate_trip_id("  TRP100  "), "TRP100")
        self.assertEqual(TripValidator.validate_vehicle_id("  EV10  "), "EV10")

    # Boş sefer ID girildiğinde hata fırlatıldığını test eder
    def test_invalid_trip_id_raises(self):
        with self.assertRaises(InvalidTripDataError):
            TripValidator.validate_trip_id("   ")

    # Geçersiz mesafe değerlerinde hata fırlatıldığını test eder
    def test_invalid_distance_raises(self):
        with self.assertRaises(InvalidTripDataError):
            TripValidator.validate_distance(-10)
        with self.assertRaises(InvalidTripDataError):
            TripValidator.validate_distance(0)

    # Geçerli ve geçersiz tarih formatlarını test eder
    def test_trip_date_validation(self):
        self.assertEqual(TripValidator.validate_trip_date("2026-12-10"), "2026-12-10")
        with self.assertRaises(InvalidTripDataError):
            TripValidator.validate_trip_date("10-12-2026")

    # Geçerli ve geçersiz sefer türlerini test eder
    def test_trip_type_validation(self):
        self.assertEqual(TripValidator.validate_trip_type("Delivery"), "delivery")
        with self.assertRaises(InvalidTripDataError):
            TripValidator.validate_trip_type("cargo")

    # Negatif batarya seviyesinde hata fırlatıldığını test eder
    def test_invalid_battery_level_raises(self):
        with self.assertRaises(InvalidTripDataError):
            TripValidator.validate_battery_level(-5)


# TripRepository ekleme, silme ve filtreleme işlemlerini test eden sınıf
class TestTripRepository(unittest.TestCase):
    def setUp(self):
        self.repo = TripRepository()
        self.trip1 = DeliveryTrip("TRP010", "EV01", "Ahmet", 40.0, "2026-12-08", 8)
        self.trip2 = PassengerTrip("TRP011", "EV02", "Ayşe", 25.0, "2026-12-08", 3)

    # Sefer ekleme, getirme ve silme işlemlerini test eder
    def test_add_get_and_delete(self):
        self.repo.add(self.trip1)
        self.assertEqual(self.repo.count(), 1)
        self.assertEqual(self.repo.get_by_id("TRP010").vehicle_id, "EV01")
        self.repo.delete("TRP010")
        self.assertEqual(self.repo.count(), 0)

    # Araç bazlı filtreleme ve çakışma kontrolünü test eder
    def test_find_by_vehicle_and_conflict(self):
        self.repo.add(self.trip1)
        self.repo.add(self.trip2)
        self.assertEqual(len(self.repo.find_by_vehicle("EV01")), 1)
        self.assertTrue(self.repo.has_vehicle_conflict("EV01", "2026-12-08"))
        self.assertFalse(self.repo.has_vehicle_conflict("EV01", "2026-12-09"))


# TripStorage JSON kaydetme/yükleme ve CSV dışa aktarma işlemlerini test eden sınıf
class TestTripStorage(unittest.TestCase):
    # JSON dosyasına yazma ve geri okuma akışını test eder
    def test_save_and_load_json(self):
        storage = TripStorage()
        trips = [
            DeliveryTrip("TRP020", "EV01", "Ahmet", 35.0, "2026-12-08", 6),
            ServiceTrip("TRP021", "EV03", "Mehmet", 50.0, "2026-12-09", "İlkadım"),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test_trips.json")
            saved = storage.save_to_json(trips, json_path)
            self.assertEqual(saved, 2)
            loaded = storage.load_from_json(json_path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0].trip_id, "TRP020")
            self.assertEqual(loaded[1].to_dict()["trip_type"], "service")

    # CSV dışa aktarma işleminin dosya oluşturduğunu test eder
    def test_export_to_csv(self):
        storage = TripStorage()
        trips = [PassengerTrip("TRP022", "EV02", "Ayşe", 20.0, "2026-12-08", 2)]
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "report.csv")
            count = storage.export_to_csv(trips, csv_path)
            self.assertEqual(count, 1)
            self.assertTrue(os.path.exists(csv_path))


# TripService iş mantığını ve durum geçişlerini test eden sınıf
class TestTripService(unittest.TestCase):
    def setUp(self):
        self.service = TripService()

    # Sefer oluşturma, başlatma ve tamamlama döngüsünü test eder
    def test_trip_lifecycle(self):
        trip = self.service.create_trip("TRP030", "EV01", "Ahmet", 30.0, "2026-12-08", "delivery", 5)
        self.assertEqual(trip.status, "planned")
        self.service.start_trip("TRP030")
        self.assertEqual(self.service.get_trip("TRP030").status, "active")
        self.service.complete_trip("TRP030")
        self.assertEqual(self.service.get_trip("TRP030").status, "completed")

    # Tamamlanan seferin iptal edilemeyeceğini test eder
    def test_invalid_status_transition_raises(self):
        self.service.create_trip("TRP031", "EV01", "Ahmet", 30.0, "2026-12-08", "delivery", 5)
        self.service.start_trip("TRP031")
        self.service.complete_trip("TRP031")
        with self.assertRaises(InvalidTripStatusError):
            self.service.cancel_trip("TRP031")

    # Aynı araç ve tarihte çakışma hatası fırlatıldığını test eder
    def test_conflict_and_insufficient_battery(self):
        self.service.create_trip("TRP032", "EV01", "Ahmet", 40.0, "2026-12-08", "delivery", 5)
        with self.assertRaises(TripConflictError):
            self.service.create_trip("TRP033", "EV01", "Veli", 20.0, "2026-12-08", "passenger", 2)
        with self.assertRaises(InsufficientBatteryError):
            self.service.create_trip(
                "TRP034", "EV02", "Veli", 100.0, "2026-12-08", "delivery", 10, available_battery_kwh=1.0
            )

    # Sürücü güncelleme ve işlem geçmişi (audit_log) kaydını test eder
    def test_reassign_driver_and_audit_log(self):
        self.service.create_trip("TRP035", "EV05", "Ahmet", 25.0, "2026-12-08", "passenger", 3)
        self.service.reassign_driver("TRP035", "Zeynep")
        self.assertEqual(self.service.get_trip("TRP035").driver_name, "Zeynep")
        logs = self.service.get_audit_log("TRP035")
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["action"], "reassign_driver")

    # Toplu sefer eklemede geçerli ve hatalı kayıtların ayrıldığını test eder
    def test_bulk_create_trips(self):
        payloads = [
            {
                "trip_id": "TRP036",
                "vehicle_id": "EV06",
                "driver_name": "Ali",
                "distance_km": 15.0,
                "trip_date": "2026-12-08",
                "trip_type": "delivery",
                "extra_value": 4,
            },
            {
                "trip_id": "TRP037",
                "vehicle_id": "EV06",
                "driver_name": "Veli",
                "distance_km": -5.0,
                "trip_date": "2026-12-09",
                "trip_type": "delivery",
                "extra_value": 2,
            },
        ]
        result = self.service.bulk_create_trips(payloads)
        self.assertEqual(len(result["created"]), 1)
        self.assertEqual(len(result["failed"]), 1)

    # Araç/tarih güncelleme, sürücü listeleme ve tarih aralığı raporunu test eder
    def test_reassign_reschedule_and_reports(self):
        self.service.create_trip("TRP038", "EV07", "Kemal", 45.0, "2026-12-08", "delivery", 5)
        self.service.reassign_vehicle("TRP038", "EV08")
        self.service.reschedule_trip("TRP038", "2026-12-09")
        self.assertEqual(self.service.get_trip("TRP038").vehicle_id, "EV08")
        self.assertEqual(self.service.get_trip("TRP038").trip_date, "2026-12-09")
        self.assertEqual(len(self.service.list_trips_by_driver("Kemal")), 1)
        report = self.service.generate_date_range_report("2026-12-08", "2026-12-10")
        self.assertEqual(report["trip_count"], 1)
        self.assertEqual(len(report["summaries"]), 1)


# TripAnalytics istatistik ve maliyet hesaplarını test eden sınıf
class TestTripAnalytics(unittest.TestCase):
    def setUp(self):
        self.service = TripService()
        self.service.create_trip("TRP040", "EV01", "Ahmet", 50.0, "2026-12-08", "delivery", 10)
        self.service.create_trip("TRP041", "EV01", "Ahmet", 30.0, "2026-12-09", "passenger", 3)
        self.service.create_trip("TRP042", "EV02", "Ayşe", 40.0, "2026-12-08", "service", "Atakum")
        self.analytics = TripAnalytics(self.service.repository)

    # Toplam mesafe, en aktif araç ve özet rapor doğruluğunu test eder
    def test_analytics_metrics_and_full_report(self):
        self.assertEqual(self.analytics.get_total_distance(), 120.0)
        self.assertEqual(self.analytics.get_most_active_vehicle(), "EV01")
        self.assertEqual(self.analytics.get_top_driver_by_distance(), "Ahmet")
        report = self.analytics.generate_full_report(unit_price_per_kwh=4.0)
        self.assertEqual(report["total_trips"], 3)
        self.assertEqual(report["longest_trip_id"], "TRP040")
        self.assertGreater(report["estimated_energy_cost"], 0)


if __name__ == "__main__":
    unittest.main()