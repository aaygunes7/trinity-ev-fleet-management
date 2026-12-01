import csv
import json
import os

from app.modules.module_3.exceptions import InvalidTripDataError
from app.modules.module_3.implementations import (
    DeliveryTrip,
    PassengerTrip,
    ServiceTrip,
)
from app.modules.module_3.validators import TripValidator


# Sefer verilerini JSON ve CSV dosyalarına kaydeden ve okuyan sınıf
class TripStorage:
    # Kurucu metot
    def __init__(self, default_json_path="trips_data.json"):
        self.default_json_path = default_json_path

    # Sözlük verisini türüne göre doğru sefer nesnesine dönüştürür
    @staticmethod
    def dict_to_trip(data):
        TripValidator.validate_trip_payload(data)
        trip_type = data["trip_type"].strip().lower()
        status = data.get("status", "planned")

        if trip_type == "delivery":
            if "delivery_count" not in data:
                raise InvalidTripDataError("delivery_count", "Teslimat seferi için teslimat sayısı zorunludur.")
            return DeliveryTrip(
                trip_id=data["trip_id"],
                vehicle_id=data["vehicle_id"],
                driver_name=data["driver_name"],
                distance_km=data["distance_km"],
                trip_date=data["trip_date"],
                delivery_count=data["delivery_count"],
                status=status,
            )

        if trip_type == "passenger":
            if "passenger_count" not in data:
                raise InvalidTripDataError("passenger_count", "Yolcu seferi için yolcu sayısı zorunludur.")
            return PassengerTrip(
                trip_id=data["trip_id"],
                vehicle_id=data["vehicle_id"],
                driver_name=data["driver_name"],
                distance_km=data["distance_km"],
                trip_date=data["trip_date"],
                passenger_count=data["passenger_count"],
                status=status,
            )

        if trip_type == "service":
            if "service_zone" not in data:
                raise InvalidTripDataError("service_zone", "Hizmet seferi için hizmet bölgesi zorunludur.")
            return ServiceTrip(
                trip_id=data["trip_id"],
                vehicle_id=data["vehicle_id"],
                driver_name=data["driver_name"],
                distance_km=data["distance_km"],
                trip_date=data["trip_date"],
                service_zone=data["service_zone"],
                status=status,
            )

        raise InvalidTripDataError("trip_type", f"Desteklenmeyen sefer türü: {trip_type}")

    # Sefer listesini JSON dosyasına kaydeder
    def save_to_json(self, trips, file_path=None):
        target_path = file_path or self.default_json_path
        folder = os.path.dirname(target_path)
        if folder:
            os.makedirs(folder, exist_ok=True)

        serialized = [trip.to_dict() for trip in trips]
        with open(target_path, "w", encoding="utf-8") as file:
            json.dump(serialized, file, ensure_ascii=False, indent=4)
        return len(serialized)

    # JSON dosyasından seferleri okuyup nesne listesi olarak döndürür
    def load_from_json(self, file_path=None):
        target_path = file_path or self.default_json_path
        if not os.path.exists(target_path):
            return []

        with open(target_path, "r", encoding="utf-8") as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, list):
            raise InvalidTripDataError("json_file", "JSON dosya içeriği liste formatında olmalıdır.")

        return [self.dict_to_trip(item) for item in raw_data]

    # JSON dosyasındaki seferleri doğrudan bir TripRepository içine yükler
    def load_into_repository(self, repository, file_path=None):
        trips = self.load_from_json(file_path)
        loaded_count = 0
        for trip in trips:
            if not repository.exists(trip.trip_id):
                repository.add(trip)
                loaded_count += 1
        return loaded_count

    # Sefer listesini CSV dosyasına dışa aktarır
    def export_to_csv(self, trips, file_path="trips_report.csv"):
        folder = os.path.dirname(file_path)
        if folder:
            os.makedirs(folder, exist_ok=True)

        headers = [
            "trip_id",
            "trip_type",
            "vehicle_id",
            "driver_name",
            "distance_km",
            "trip_date",
            "status",
            "battery_kwh",
            "extra_detail",
        ]

        with open(file_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(headers)
            for trip in trips:
                data = trip.to_dict()
                trip_type = data.get("trip_type", "")
                extra_detail = (
                    data.get("delivery_count")
                    or data.get("passenger_count")
                    or data.get("service_zone")
                    or ""
                )
                writer.writerow([
                    trip.trip_id,
                    trip_type,
                    trip.vehicle_id,
                    trip.driver_name,
                    trip.distance_km,
                    trip.trip_date,
                    trip.status,
                    trip.calculate_battery_consumption(),
                    extra_detail,
                ])
        return len(trips)

    # Kayıt dosyasının mevcut olup olmadığını kontrol eder
    def file_exists(self, file_path=None):
        target_path = file_path or self.default_json_path
        return os.path.exists(target_path)

    # Kayıt dosyasını siler
    def delete_storage_file(self, file_path=None):
        target_path = file_path or self.default_json_path
        if os.path.exists(target_path):
            os.remove(target_path)
            return True
        return False