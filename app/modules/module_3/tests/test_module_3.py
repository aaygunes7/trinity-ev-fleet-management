import unittest

from app.modules.module_3.exceptions import InvalidTripDataError
from app.modules.module_3.implementations import (
    DeliveryTrip,
    PassengerTrip,
    ServiceTrip,
)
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


if __name__ == "__main__":
    unittest.main()
