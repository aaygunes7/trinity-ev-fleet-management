from abc import ABC, abstractmethod


# Tüm sefer türleri için soyut temel sınıf
class TripBase(ABC):
    VALID_STATUSES = ("planned", "active", "completed", "cancelled")

    # Kurucu metot
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, status="planned"):
        self._trip_id = trip_id
        self.vehicle_id = vehicle_id
        self.driver_name = driver_name
        self.distance_km = distance_km
        self.trip_date = trip_date
        self.status = status

    # Yolculuk ID bilgisini döndürür
    @property
    def trip_id(self):
        return self._trip_id

    # Araç ID bilgisini döndürür
    @property
    def vehicle_id(self):
        return self._vehicle_id

    # Araç ID bilgisini doğrulayarak atar
    @vehicle_id.setter
    def vehicle_id(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Araç ID boş olamaz.")
        self._vehicle_id = value.strip()

    # Sürücü adını döndürür
    @property
    def driver_name(self):
        return self._driver_name

    # Sürücü adını doğrulayarak atar
    @driver_name.setter
    def driver_name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Sürücü adı boş olamaz.")
        self._driver_name = value.strip()

    # Sefer mesafesini döndürür
    @property
    def distance_km(self):
        return self._distance_km

    # Sefer mesafesini doğrulayarak atar
    @distance_km.setter
    def distance_km(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Mesafe 0'dan büyük bir sayı olmalıdır.")
        self._distance_km = value

    # Sefer tarihini döndürür
    @property
    def trip_date(self):
        return self._trip_date

    # Sefer tarihini doğrulayarak atar
    @trip_date.setter
    def trip_date(self, value):
        if not self.validate_date_format(value):
            raise ValueError("Tarih YYYY-MM-DD formatında olmalıdır.")
        self._trip_date = value

    # Sefer durumunu döndürür
    @property
    def status(self):
        return self._status

    # Sefer durumunu doğrulayarak atar
    @status.setter
    def status(self, value):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: {value}")
        self._status = value

    # Seferin batarya tüketimini hesaplar
    @abstractmethod
    def calculate_battery_consumption(self):
        pass

    # Seferin özet bilgisini döndürür
    @abstractmethod
    def get_trip_summary(self):
        pass

    # Seferi başlatır
    def start(self):
        if self.status != "planned":
            raise ValueError("Sadece planlanmış seferler başlatılabilir.")
        self.status = "active"

    # Seferi tamamlar
    def complete(self):
        if self.status != "active":
            raise ValueError("Sadece aktif seferler tamamlanabilir.")
        self.status = "completed"

    # Seferi iptal eder
    def cancel(self):
        if self.status == "completed":
            raise ValueError("Tamamlanmış sefer iptal edilemez.")
        self.status = "cancelled"

    # Seferin bilgilerini sözlük olarak döndürür
    def to_dict(self):
        return {
            "trip_id": self.trip_id,
            "vehicle_id": self.vehicle_id,
            "driver_name": self.driver_name,
            "distance_km": self.distance_km,
            "trip_date": self.trip_date,
            "status": self.status,
        }

    # Geçerli sefer durumlarını döndürür
    @classmethod
    def get_valid_statuses(cls):
        return cls.VALID_STATUSES

    # Tarihin YYYY-MM-DD formatında olduğunu kontrol eder
    @staticmethod
    def validate_date_format(date_str):
        if not isinstance(date_str, str):
            return False

        if len(date_str) != 10:
            return False

        if date_str[4] != "-" or date_str[7] != "-":
            return False

        if date_str[:4].isdigit() and date_str[5:7].isdigit() and date_str[8:10].isdigit():
            return True

        return False