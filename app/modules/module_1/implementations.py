from .base import VehicleBase


# Binek elektrikli otomobil sınıfı.
class ElectricCar(VehicleBase):
    # Elektrikli otomobili koltuk sayısıyla başlatır.
    def __init__(self, vehicle_id: str, plate: str, model: str, battery_capacity_kwh: float, seat_count: int = 5, battery_level: float = 100.0, status: str = "available"):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, status)
        self.seat_count = seat_count

    # Koltuk sayısını döndürür.
    @property
    def seat_count(self):
        return self._seat_count

    # Koltuk sayısının geçerli aralıkta olup olmadığını kontrol eder.
    @seat_count.setter
    def seat_count(self, value: int):
        if not isinstance(value, int) or not (2 <= value <= 7):
            raise ValueError("Koltuk sayısı 2 ile 7 arasında tam sayı olmalıdır.")
        self._seat_count = value

    # Otomobilin kalan bataryasıyla gidebileceği menzili hesaplar.
    def calculate_range(self):
        usable_kwh = self.battery_capacity_kwh * (self.battery_level / 100)
        return round(usable_kwh * 6.0, 2)

    # Araç tipini döndürür.
    def get_vehicle_type(self):
        return "ElectricCar"


# Ticari elektrikli kamyonet sınıfı.
class ElectricVan(VehicleBase):
    # Elektrikli kamyoneti yük kapasitesiyle başlatır.
    def __init__(self, vehicle_id: str, plate: str, model: str, battery_capacity_kwh: float, cargo_capacity_kg: float = 1000.0, battery_level: float = 100.0, status: str = "available"):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, status)
        self.cargo_capacity_kg = cargo_capacity_kg

    # Yük kapasitesini kilogram cinsinden döndürür.
    @property
    def cargo_capacity_kg(self):
        return self._cargo_capacity_kg

    # Yük kapasitesinin pozitif olduğunu doğrular.
    @cargo_capacity_kg.setter
    def cargo_capacity_kg(self, value: float):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Yük kapasitesi 0'dan büyük olmalıdır.")
        self._cargo_capacity_kg = float(value)

    # Kamyonetin yük etkisini hesaba katarak menzilini hesaplar.
    def calculate_range(self):
        usable_kwh = self.battery_capacity_kwh * (self.battery_level / 100)
        return round(usable_kwh * 4.5, 2)

    # Araç türünü döndürür.
    def get_vehicle_type(self):
        return "ElectricVan"


# Elektrikli minibüs sınıfı.
class ElectricMinibus(VehicleBase):
    # Elektrikli minibüsü yolcu kapasitesiyle başlatır.
    def __init__(self, vehicle_id: str, plate: str, model: str, battery_capacity_kwh: float, passenger_capacity: int = 16, battery_level: float = 100.0, status: str = "available"):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, status)
        self.passenger_capacity = passenger_capacity

    # Yolcu kapasitesini döndürür.
    @property
    def passenger_capacity(self):
        return self._passenger_capacity

    # Yolcu kapasitesinin geçerli aralıkta olduğunu doğrular.
    @passenger_capacity.setter
    def passenger_capacity(self, value: int):
        if not isinstance(value, int) or not (8 <= value <= 30):
            raise ValueError("Yolcu kapasitesi 8 ile 30 arasında tam sayı olmalıdır.")
        self._passenger_capacity = value

    # Minibüsün kalan bataryasıyla gidebilecği menzili hesaplar.
    def calculate_range(self):
        usable_kwh = self.battery_capacity_kwh * (self.battery_level / 100)
        return round(usable_kwh * 3.8, 2)

    # Araç türünü döndürür.
    def get_vehicle_type(self):
        return "ElectricMinibus"