from app.modules.module_3.base import TripBase
from app.modules.module_3.exceptions import (
    DuplicateTripError,
    InvalidTripDataError,
    TripNotFoundError,
)
from app.modules.module_3.validators import TripValidator


# Sefer nesnelerini bellekte saklayan ve filtreleyen depo sınıfı
class TripRepository:
    # Kurucu metot
    def __init__(self):
        self._trips = {}

    # Yeni bir sefer ekler
    def add(self, trip):
        if not isinstance(trip, TripBase):
            raise InvalidTripDataError("trip", "Eklenen nesne TripBase türünde olmalıdır.")
        if trip.trip_id in self._trips:
            raise DuplicateTripError(trip.trip_id)
        self._trips[trip.trip_id] = trip
        return trip

    # ID bilgisine göre tek bir sefer döndürür
    def get_by_id(self, trip_id):
        if trip_id not in self._trips:
            raise TripNotFoundError(trip_id)
        return self._trips[trip_id]

    # Verilen ID ile kayıtlı sefer olup olmadığını kontrol eder
    def exists(self, trip_id):
        return trip_id in self._trips

    # Kayıtlı tüm seferleri liste olarak döndürür
    def get_all(self):
        return list(self._trips.values())

    # Mevcut bir seferi günceller
    def update(self, trip):
        if not isinstance(trip, TripBase):
            raise InvalidTripDataError("trip", "Güncellenen nesne TripBase türünde olmalıdır.")
        if trip.trip_id not in self._trips:
            raise TripNotFoundError(trip.trip_id)
        self._trips[trip.trip_id] = trip
        return trip

    # ID bilgisine göre seferi siler ve silinen seferi döndürür
    def delete(self, trip_id):
        if trip_id not in self._trips:
            raise TripNotFoundError(trip_id)
        return self._trips.pop(trip_id)

    # Depodaki tüm seferleri temizler
    def clear(self):
        self._trips.clear()

    # Toplam sefer sayısını döndürür
    def count(self):
        return len(self._trips)

    # Belirli bir araca ait seferleri filtreler
    def find_by_vehicle(self, vehicle_id):
        cleaned = TripValidator.validate_vehicle_id(vehicle_id)
        return [trip for trip in self._trips.values() if trip.vehicle_id == cleaned]

    # Sürücü adına göre (büyük/küçük harf duyarsız) seferleri filtreler
    def find_by_driver(self, driver_name):
        cleaned = TripValidator.validate_driver_name(driver_name).lower()
        return [trip for trip in self._trips.values() if cleaned in trip.driver_name.lower()]

    # Sefer durumuna göre filtreler
    def find_by_status(self, status):
        if not isinstance(status, str) or not status.strip():
            raise InvalidTripDataError("status", "Durum bilgisi boş olamaz.")
        cleaned = status.strip().lower()
        return [trip for trip in self._trips.values() if trip.status == cleaned]

    # Belirli bir tarihteki seferleri filtreler
    def find_by_date(self, trip_date):
        cleaned = TripValidator.validate_trip_date(trip_date)
        return [trip for trip in self._trips.values() if trip.trip_date == cleaned]

    # İki tarih arasındaki seferleri filtreler
    def find_by_date_range(self, start_date, end_date):
        start = TripValidator.validate_trip_date(start_date)
        end = TripValidator.validate_trip_date(end_date)
        if start > end:
            raise InvalidTripDataError("date_range", "Başlangıç tarihi bitiş tarihinden büyük olamaz.")
        return [trip for trip in self._trips.values() if start <= trip.trip_date <= end]

    # Sefer türüne (delivery, passenger, service) göre filtreler
    def find_by_type(self, trip_type):
        cleaned = TripValidator.validate_trip_type(trip_type)
        return [trip for trip in self._trips.values() if trip.to_dict().get("trip_type") == cleaned]

    # Belirli bir mesafenin üzerindeki seferleri filtreler
    def find_by_min_distance(self, min_km):
        if isinstance(min_km, bool) or not isinstance(min_km, (int, float)) or min_km < 0:
            raise InvalidTripDataError("min_km", "Minimum mesafe 0 veya daha büyük bir sayı olmalıdır.")
        return [trip for trip in self._trips.values() if trip.distance_km >= min_km]

    # Planlanan veya devam eden aktif seferleri döndürür
    def find_active_trips(self):
        return [trip for trip in self._trips.values() if trip.status in ("planned", "in_progress")]

    # Aynı aracın aynı tarihte iptal edilmemiş başka bir seferi olup olmadığını kontrol eder
    def has_vehicle_conflict(self, vehicle_id, trip_date, exclude_trip_id=None):
        cleaned_vehicle = TripValidator.validate_vehicle_id(vehicle_id)
        cleaned_date = TripValidator.validate_trip_date(trip_date)
        for trip in self._trips.values():
            if exclude_trip_id and trip.trip_id == exclude_trip_id:
                continue
            if trip.vehicle_id == cleaned_vehicle and trip.trip_date == cleaned_date and trip.status != "cancelled":
                return True
        return False

    # Tüm seferleri sözlük listesi olarak döndürür
    def get_all_as_dicts(self):
        return [trip.to_dict() for trip in self._trips.values()]