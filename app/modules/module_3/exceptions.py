# Sefer modülü için temel hata sınıfı
class TripError(Exception):
    # Kurucu metot
    def __init__(self, message, error_code="TRIP_ERROR"):
        super().__init__(message)
        self.message = message
        self.error_code = error_code

    # Hata bilgilerini sözlük olarak döndürür
    def to_dict(self):
        return {
            "error_code": self.error_code,
            "message": self.message
        }


# Sefer bulunamadığında fırlatılan hata sınıfı
class TripNotFoundError(TripError):
    # Kurucu metot
    def __init__(self, trip_id):
        message = f"Sefer bulunamadı: {trip_id}"
        super().__init__(message, error_code="TRIP_NOT_FOUND")
        self.trip_id = trip_id


# Aynı ID ile ikinci sefer eklenmek istendiğinde fırlatılan hata sınıfı
class DuplicateTripError(TripError):
    # Kurucu metot
    def __init__(self, trip_id):
        message = f"Bu ID ile zaten bir sefer mevcut: {trip_id}"
        super().__init__(message, error_code="DUPLICATE_TRIP")
        self.trip_id = trip_id


# Geçersiz durum geçişi yapıldığında fırlatılan hata sınıfı
class InvalidTripStatusError(TripError):
    # Kurucu metot
    def __init__(self, current_status, target_status):
        message = f"Geçersiz durum geçişi: '{current_status}' durumundan '{target_status}' durumuna geçilemez."
        super().__init__(message, error_code="INVALID_TRIP_STATUS")
        self.current_status = current_status
        self.target_status = target_status


# Hatalı sefer verisi girildiğinde fırlatılan hata sınıfı
class InvalidTripDataError(TripError):
    # Kurucu metot
    def __init__(self, field_name, reason):
        message = f"Geçersiz sefer verisi ({field_name}): {reason}"
        super().__init__(message, error_code="INVALID_TRIP_DATA")
        self.field_name = field_name
        self.reason = reason


# Aynı araç ve tarihte sefer çakışması olduğunda fırlatılan hata sınıfı
class TripConflictError(TripError):
    # Kurucu metot
    def __init__(self, vehicle_id, trip_date):
        message = f"Araç çakışması: {vehicle_id} aracının {trip_date} tarihinde zaten bir seferi var."
        super().__init__(message, error_code="TRIP_CONFLICT")
        self.vehicle_id = vehicle_id
        self.trip_date = trip_date


# Aracın bataryası sefere yetmediğinde fırlatılan hata sınıfı
class InsufficientBatteryError(TripError):
    # Kurucu metot
    def __init__(self, required_kwh, available_kwh):
        message = f"Yetersiz batarya: Gereken {required_kwh} kWh, mevcut {available_kwh} kWh."
        super().__init__(message, error_code="INSUFFICIENT_BATTERY")
        self.required_kwh = required_kwh
        self.available_kwh = available_kwh