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
        self._audit_log = []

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
            raise InvalidTripStatusError(trip.status, "active")
        trip.status = "active"
        return self.repository.update(trip)

    # Devam eden bir seferi tamamlar
    def complete_trip(self, trip_id):
        trip = self.repository.get_by_id(trip_id)
        if trip.status != "active":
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

    # Yapılan işlemleri geçmiş listesine kaydeder
    def _record_action(self, action, trip_id, details=""):
        self._audit_log.append({
            "action": action,
            "trip_id": trip_id,
            "details": details,
        })

    # Kayıtlı işlem geçmişini (isteğe bağlı olarak tek sefer için) döndürür
    def get_audit_log(self, trip_id=None):
        if trip_id is None:
            return list(self._audit_log)
        return [entry for entry in self._audit_log if entry["trip_id"] == trip_id]

    # İşlem geçmişini temizler
    def clear_audit_log(self):
        self._audit_log.clear()

    # Planlanan veya devam eden bir seferin sürücüsünü günceller
    def reassign_driver(self, trip_id, new_driver_name):
        trip = self.repository.get_by_id(trip_id)
        if trip.status in ("completed", "cancelled"):
            raise InvalidTripStatusError(trip.status, "reassign_driver")
        clean_driver = TripValidator.validate_driver_name(new_driver_name)
        old_driver = trip.driver_name
        trip.driver_name = clean_driver
        updated = self.repository.update(trip)
        self._record_action("reassign_driver", trip_id, f"{old_driver} -> {clean_driver}")
        return updated

    # Planlanan bir seferin aracını çakışma ve batarya kontrolüyle değiştirir
    def reassign_vehicle(self, trip_id, new_vehicle_id, available_battery_kwh=None):
        trip = self.repository.get_by_id(trip_id)
        if trip.status != "planned":
            raise InvalidTripStatusError(trip.status, "reassign_vehicle")
        clean_vehicle = TripValidator.validate_vehicle_id(new_vehicle_id)
        if self.repository.has_vehicle_conflict(clean_vehicle, trip.trip_date, exclude_trip_id=trip_id):
            raise TripConflictError(clean_vehicle, trip.trip_date)
        if available_battery_kwh is not None:
            self.check_battery_sufficiency(trip, available_battery_kwh)
        old_vehicle = trip.vehicle_id
        trip.vehicle_id = clean_vehicle
        updated = self.repository.update(trip)
        self._record_action("reassign_vehicle", trip_id, f"{old_vehicle} -> {clean_vehicle}")
        return updated

    # Planlanan bir seferin tarihini çakışma kontrolüyle günceller
    def reschedule_trip(self, trip_id, new_date):
        trip = self.repository.get_by_id(trip_id)
        if trip.status != "planned":
            raise InvalidTripStatusError(trip.status, "reschedule_trip")
        clean_date = TripValidator.validate_trip_date(new_date)
        if self.repository.has_vehicle_conflict(trip.vehicle_id, clean_date, exclude_trip_id=trip_id):
            raise TripConflictError(trip.vehicle_id, clean_date)
        old_date = trip.trip_date
        trip.trip_date = clean_date
        updated = self.repository.update(trip)
        self._record_action("reschedule_trip", trip_id, f"{old_date} -> {clean_date}")
        return updated

    # Liste halindeki sefer verilerini topluca oluşturur, başarılı ve hatalıları ayırır
    def bulk_create_trips(self, trip_payloads):
        if not isinstance(trip_payloads, list):
            raise InvalidTripDataError("trip_payloads", "Toplu sefer verisi liste formatında olmalıdır.")

        created = []
        failed = []

        for item in trip_payloads:
            try:
                trip = self.create_trip(
                    trip_id=item.get("trip_id"),
                    vehicle_id=item.get("vehicle_id"),
                    driver_name=item.get("driver_name"),
                    distance_km=item.get("distance_km"),
                    trip_date=item.get("trip_date"),
                    trip_type=item.get("trip_type"),
                    extra_value=item.get("extra_value"),
                    available_battery_kwh=item.get("available_battery_kwh"),
                )
                created.append(trip)
                self._record_action("bulk_create", trip.trip_id, "Toplu ekleme başarılı")
            except Exception as err:
                failed.append({
                    "trip_id": item.get("trip_id") if isinstance(item, dict) else None,
                    "error": str(err),
                })

        return {"created": created, "failed": failed}

    # Belirli bir aracın (isteğe bağlı tarih aralığındaki) sefer takvimini döndürür
    def get_vehicle_schedule(self, vehicle_id, start_date=None, end_date=None):
        trips = self.repository.find_by_vehicle(vehicle_id)
        if start_date is not None:
            start = TripValidator.validate_trip_date(start_date)
            trips = [t for t in trips if t.trip_date >= start]
        if end_date is not None:
            end = TripValidator.validate_trip_date(end_date)
            trips = [t for t in trips if t.trip_date <= end]
        return sorted(trips, key=lambda t: t.trip_date)

    # Filtrelenmiş veya tüm seferleri CSV dosyasına dışa aktarır
    def export_trips_csv(self, file_path="trips_report.csv", status=None):
        trips = self.list_trips(status=status)
        count = self.storage.export_to_csv(trips, file_path)
        self._record_action("export_csv", "ALL", f"{count} sefer dışa aktarıldı: {file_path}")
        return count

    # Belirli bir sürücüye ait seferleri listeler
    def list_trips_by_driver(self, driver_name):
        return self.repository.find_by_driver(driver_name)

    # Belirli tarih aralığındaki seferler için özet rapor üretir
    def generate_date_range_report(self, start_date, end_date):
        trips = self.repository.find_by_date_range(start_date, end_date)
        total_km = round(sum(t.distance_km for t in trips), 2)
        total_kwh = round(sum(t.calculate_battery_consumption() for t in trips), 2)
        return {
            "start_date": start_date,
            "end_date": end_date,
            "trip_count": len(trips),
            "total_distance_km": total_km,
            "total_battery_kwh": total_kwh,
            "summaries": [t.get_trip_summary() for t in trips],
        }