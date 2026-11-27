from app.modules.module_3.base import TripBase

# Teslimat seferlerini temsil eden alt sınıf
class DeliveryTrip(TripBase):
    # Kurucu metot
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, delivery_count, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self.delivery_count = delivery_count

    # Teslimat sayısını döndürür
    @property
    def delivery_count(self):
        return self._delivery_count

    # Teslimat sayısını doğrulayarak atar
    @delivery_count.setter
    def delivery_count(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Teslimat sayısı negatif olamaz.")
        self._delivery_count = value

    # Teslimat seferinin batarya tüketimini hesaplar
    def calculate_battery_consumption(self):
        return round(self.distance_km * 0.25 + self.delivery_count * 0.5, 2)

    # Teslimat seferinin özet bilgisini döndürür
    def get_trip_summary(self):
        return f"Teslimat Seferi [{self.trip_id}] - Sürücü: {self.driver_name}, Mesafe: {self.distance_km} km, Teslimat: {self.delivery_count}"

    # Sefer bilgilerini sözlük olarak döndürür
    def to_dict(self):
        data = super().to_dict()
        data["trip_type"] = "delivery"
        data["delivery_count"] = self.delivery_count
        return data

# Yolcu seferini temsil eden alt sınıf
class PassengerTrip(TripBase):
    # Kurucu metot
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, passenger_count, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self.passenger_count = passenger_count
    # Yolcu sayısnı döndürür
    @property
    def passenger_count(self):
        return self._passenger_count
    # Yolcu sayısını doğrular
    @passenger_count.setter
    def passenger_count(self , value):
        if not isinstance(value , int) or value < 1:
            raise ValueError("Yolcusuz sefer olamaz")
        self._passenger_count = value
    # Seferin batarya tüketimini hesaplar
    def calculate_battery_consumption(self):
        return round(self.distance_km * 0.20 + self.passenger_count * 0.3, 2)
    # özet bilgiyi döndürür 
    def get_trip_summary(self):
        return f"Yolcu Seferi [{self.trip_id}] - Sürücü: {self.driver_name}, Mesafe: {self.distance_km} km, Yolcu: {self.passenger_count}"
    # Sefer bilgisini sözlük olarak döndürür
    def to_dict(self):
        data = super().to_dict()
        data["trip_type"] = "passenger"
        data["passenger_count"] = self.passenger_count
        return data
    
# Hizmet ve bakım seferlerini temsil eden alt sınıf
class ServiceTrip(TripBase):
    # Kurucu metot
    def __init__(self, trip_id, vehicle_id, driver_name, distance_km, trip_date, service_zone, status="planned"):
        super().__init__(trip_id, vehicle_id, driver_name, distance_km, trip_date, status)
        self.service_zone = service_zone

    # Hizmet bölgesini döndürür
    @property
    def service_zone(self):
        return self._service_zone

    # Hizmet bölgesini doğrulayarak atar
    @service_zone.setter
    def service_zone(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Hizmet bölgesi boş olamaz.")
        self._service_zone = value.strip()

    # Hizmet seferinin batarya tüketimini hesaplar
    def calculate_battery_consumption(self):
        return round(self.distance_km * 0.22, 2)

    # Hizmet seferinin özet bilgisini döndürür
    def get_trip_summary(self):
        return f"Hizmet Seferi [{self.trip_id}] - Sürücü: {self.driver_name}, Mesafe: {self.distance_km} km, Bölge: {self.service_zone}"

    # Sefer bilgilerini sözlük olarak döndürür
    def to_dict(self):
        data = super().to_dict()
        data["trip_type"] = "service"
        data["service_zone"] = self.service_zone
        return data