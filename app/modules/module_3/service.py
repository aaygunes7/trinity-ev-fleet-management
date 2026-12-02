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
from app.modules.module_3.storage import TripStorage
from app.modules.module_3.validators import TripValidator


# Sefer iş mantığını, kontrolleri ve durum geçişlerini yöneten servis sınıfı
class TripService:
    # Kurucu metot
    def __init__(self, repository=None, storage=None):
        self.repository = repository if repository is not None else TripRepository()
        self.storage = storage if storage is not None else TripStorage()

    # Verilen bilgilere göre yeni sefer oluşturur ve depoya ekler
    def create_trip(
        self,
        trip_id,
        vehicle_id,
        driver_name,
        distance_km,
        trip_date,
        trip_type,
        extra_value,
        available_battery_kwh=None,
    ):
        clean_id = TripValidator.validate_trip_id(trip_id)
        clean_vehicle = TripValidator.validate_vehicle_id(vehicle_id)
        clean_driver = TripValidator.validate_driver_name(driver_name)
        clean_distance = TripValidator.validate_distance(distance_km)
        clean_date = TripValidator.validate_trip_date(trip_date)
        clean_type = TripValidator.validate_trip_type(trip_type)

        if self.repository.has_vehicle_conflict(clean_vehicle, clean_date):
            raise TripConflictError(clean_vehicle, clean_date)

        trip = self._build_trip_instance(
            clean_id,
            clean_vehicle,
            clean_driver,
            clean_distance,
            clean_date,
            clean_type,
            extra_value,
        )

        if available_battery_kwh is not None:
            self.check_battery_sufficiency(trip, available_battery_kwh)

        return self.repository.add(trip)

    # Tür bilgisine göre ilgili alt sınıf nesnesini üretir
    def _build_trip_instance(
        self,
        trip_id,
        vehicle_id,
        driver_name,
        distance_km,
        trip_date,
        trip_type,
        extra_value,
    ):
        if trip_type == "delivery":
            return DeliveryTrip(
                trip_id=trip_id,
                vehicle_id=vehicle_id,
                driver_name=driver_name,
                distance_km=distance_km,
                trip_date=trip_date,
                delivery_count=extra_value,
            )

        if trip_type == "passenger":
            return PassengerTrip(
                trip_id=trip_id,
                vehicle_id=vehicle_id,
                driver_name=driver_name,
                distance_km=distance_km,
                trip_date=trip_date,
                passenger_count=extra_value,
            )

        if trip_type == "service":
            return ServiceTrip(
                trip_id=trip_id,
                vehicle_id=vehicle_id,
                driver_name=driver_name,
                distance_km=distance_km,
                trip_date=trip_date,
                service_zone=extra_value,
            )

        raise InvalidTripDataError("trip_type", f"Desteklenmeyen sefer türü: {trip_type}")

    # Aracın mevcut bataryasının sefer için yeterli olup olmadığını kontrol eder
    def check_battery_sufficiency(self, trip, available_battery_kwh):
        available = TripValidator.validate_battery_level(available_battery_kwh)
        required = trip.calculate_battery_consumption()
        if available < required:
            raise InsufficientBatteryError(required, available)
        return True

    # ID ile tek bir seferi getirir
    def get_trip(self, trip_id):
        return self.repository.get_by_id(trip_id)

    # İsteğe bağlı filtrelere göre seferleri listeler
    def list_trips(self, status=None, vehicle_id=None, trip_type=None):
        trips = self.repository.get_all()
        if status is not None:
            cleaned_status = status.strip().lower()
            trips = [t for t in trips if t.status == cleaned_status]
        if vehicle_id is not None:
            cleaned_vehicle = TripValidator.validate_vehicle_id(vehicle_id)
            trips = [t for t in trips if t.vehicle_id == cleaned_vehicle]
        if trip_type is not None:
            cleaned_type = TripValidator.validate_trip_type(trip_type)
            trips = [t for t in trips if t.to_dict().get("trip_type") == cleaned_type]
        return trips

    # Planlanan bir seferi başlatır
    def start_trip(self, trip_id):
        trip = self.repository.get_by_id(trip_id)
        if trip.status != "planned":
            raise InvalidTripStatusError(trip.status, "in_progress")
        trip.status = "in_progress"
        return self.repository.update(trip)

    # Devam eden bir seferi tamamlar
    def complete_trip(self, trip_id):
        trip = self.repository.get_by_id(trip_id)
        if trip.status != "in_progress":
            raise InvalidTripStatusError(trip.status, "completed")
        trip.status = "completed"
        return self.repository.update(trip)

    # Henüz tamamlanmamış bir seferi iptal eder
    def cancel_trip(self, trip_id):
        trip = self.repository.get_by_id(trip_id)
        if trip.status in ("completed", "cancelled"):
            raise InvalidTripStatusError(trip.status, "cancelled")
        trip.status = "cancelled"
        return self.repository.update(trip)

    # Seferi depodan siler
    def delete_trip(self, trip_id):
        return self.repository.delete(trip_id)

    # Depodaki tüm seferleri JSON dosyasına kaydeder
    def save_all(self, file_path=None):
        return self.storage.save_to_json(self.repository.get_all(), file_path)

    # JSON dosyasındaki seferleri depoya yükler
    def load_all(self, file_path=None):
        return self.storage.load_into_repository(self.repository, file_path)