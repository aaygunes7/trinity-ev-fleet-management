from app.modules.module_3.exceptions import InvalidTripDataError


# Sefer verilerini doğrulayan yardımcı sınıf
class TripValidator:
    VALID_TRIP_TYPES = ("delivery", "passenger", "service")
    MAX_SINGLE_TRIP_KM = 1000

    # Sefer ID formatını doğrular
    @staticmethod
    def validate_trip_id(trip_id):
        if not isinstance(trip_id, str) or not trip_id.strip():
            raise InvalidTripDataError("trip_id", "Sefer ID boş olamaz.")
        cleaned = trip_id.strip()
        if len(cleaned) < 3 or " " in cleaned:
            raise InvalidTripDataError("trip_id", "Sefer ID en az 3 karakter olmalı ve boşluk içermemelidir.")
        return cleaned

    # Araç ID formatını doğrular
    @staticmethod
    def validate_vehicle_id(vehicle_id):
        if not isinstance(vehicle_id, str) or not vehicle_id.strip():
            raise InvalidTripDataError("vehicle_id", "Araç ID boş olamaz.")
        cleaned = vehicle_id.strip()
        if len(cleaned) < 2 or " " in cleaned:
            raise InvalidTripDataError("vehicle_id", "Araç ID en az 2 karakter olmalı ve boşluk içermemelidir.")
        return cleaned

    # Sürücü adını doğrular
    @staticmethod
    def validate_driver_name(driver_name):
        if not isinstance(driver_name, str) or len(driver_name.strip()) < 2:
            raise InvalidTripDataError("driver_name", "Sürücü adı en az 2 karakterli bir metin olmalıdır.")
        return driver_name.strip()

    # Sefer mesafesinin geçerli aralıkta olduğunu doğrular
    @classmethod
    def validate_distance(cls, distance_km):
        if isinstance(distance_km, bool) or not isinstance(distance_km, (int, float)):
            raise InvalidTripDataError("distance_km", "Mesafe sayısal bir değer olmalıdır.")
        if distance_km <= 0 or distance_km > cls.MAX_SINGLE_TRIP_KM:
            raise InvalidTripDataError("distance_km", f"Mesafe 0 ile {cls.MAX_SINGLE_TRIP_KM} km arasında olmalıdır.")
        return float(distance_km)


    # Tarihin YYYY-MM-DD formatında ve geçerli olduğunu doğrular
    @staticmethod
    def validate_trip_date(trip_date):
        if not isinstance(trip_date, str):
            raise InvalidTripDataError("trip_date", "Tarih metin formatında olmalıdır.")

        cleaned = trip_date.strip()

        if len(cleaned) != 10:
            raise InvalidTripDataError("trip_date", "Tarih YYYY-MM-DD formatında (10 karakter) olmalıdır.")

        if cleaned[4] != "-" or cleaned[7] != "-":
            raise InvalidTripDataError("trip_date", "Tarih bölümleri '-' ile ayrılmalıdır.")

        if not (cleaned[:4].isdigit() and cleaned[5:7].isdigit() and cleaned[8:10].isdigit()):
            raise InvalidTripDataError("trip_date", "Yıl, ay ve gün sadece rakamlardan oluşmalıdır.")

        month = int(cleaned[5:7])
        day = int(cleaned[8:10])
        if month < 1 or month > 12 or day < 1 or day > 31:
            raise InvalidTripDataError("trip_date", "Ay (1-12) veya gün (1-31) aralığı geçersiz.")

        return cleaned

    #Sefer türünün desteklenen türlerden biri olduğunu doğrular
    @classmethod
    def validate_trip_type(cls, trip_type):
        if not isinstance(trip_type, str) or trip_type.strip().lower() not in cls.VALID_TRIP_TYPES:
            raise InvalidTripDataError("trip_type", f"Sefer türü şunlardan biri olmalıdır: {cls.VALID_TRIP_TYPES}")
        return trip_type.strip().lower()

    # Mevcut batarya değerinin geçerli olduğunu doğrular
    @staticmethod
    def validate_battery_level(battery_kwh):
        if isinstance(battery_kwh, bool) or not isinstance(battery_kwh, (int, float)) or battery_kwh < 0:
            raise InvalidTripDataError("battery_kwh", "Batarya seviyesi 0 veya daha büyük bir sayı olmalıdır.")
        return float(battery_kwh)

    # Sözlük halindeki tüm sefer verisini topluca doğrular
    @classmethod
    def validate_trip_payload(cls, data):
        if not isinstance(data, dict):
            raise InvalidTripDataError("data", "Sefer verisi sözlük (dict) formatında olmalıdır.")
        required_fields = ("trip_id", "vehicle_id", "driver_name", "distance_km", "trip_date", "trip_type")
        for field in required_fields:
            if field not in data:
                raise InvalidTripDataError(field, "Zorunlu alan eksik.")
        cls.validate_trip_id(data["trip_id"])
        cls.validate_vehicle_id(data["vehicle_id"])
        cls.validate_driver_name(data["driver_name"])
        cls.validate_distance(data["distance_km"])
        cls.validate_trip_date(data["trip_date"])
        cls.validate_trip_type(data["trip_type"])
        return True