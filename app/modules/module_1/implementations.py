from .repository import VehicleRepository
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

    # Araç yönetimi iş kurallarını yürüten servis sınıfı.
class VehicleService:
    # Servisi bir repository nesnesiyle başlatır.
    def __init__(self, repository: VehicleRepository):
        if not isinstance(repository, VehicleRepository):
            raise TypeError("Geçerli bir VehicleRepository nesnesi verilmelidir.")
        self._repository = repository

    # Yeni aracı plaka benzersizliğini kontrol ederek sisteme ekler.
    def add_vehicle(self, vehicle: VehicleBase):
        if self.find_by_plate(vehicle.plate) is not None:
            raise ValueError(f"{vehicle.plate} plakalı araç zaten kayıtlı.")
        self._repository.add(vehicle)
        return vehicle

    # Mevcut bir aracın model, batarya veya plaka bilgilerini günceller.
    def update_vehicle(self, vehicle_id: str, model: str = None, plate: str = None, battery_level: float = None):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"{vehicle_id} ID'li araç bulunamadı.")
        if plate is not None:
            existing = self.find_by_plate(plate)
            if existing is not None and existing.vehicle_id != vehicle_id:
                raise ValueError(f"{plate} plakası başka bir araçta kayıtlı.")
            vehicle.plate = plate
        if model is not None:
            vehicle.model = model
        if battery_level is not None:
            vehicle.battery_level = battery_level
        return vehicle

    # Belirtilen aracın durumunu değiştirir.
    def change_status(self, vehicle_id: str, new_status: str):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"{vehicle_id} ID'li araç bulunamadı.")
        vehicle.status = new_status
        return vehicle

    # Plakaya göre araç arar, bulamazsa None döndürür.
    def find_by_plate(self, plate: str):
        target = plate.strip().upper()
        for vehicle in self._repository.get_all():
            if vehicle.plate == target:
                return vehicle
        return None

    # Duruma ve/veya araç türüne göre araçları listeler.
    def list_vehicles(self, status: str = None, vehicle_type: str = None):
        vehicles = self._repository.get_all()
        if status is not None:
            if status not in VehicleBase.VALID_STATUSES:
                raise ValueError(f"Geçersiz durum: {status}")
            vehicles = [v for v in vehicles if v.status == status]
        if vehicle_type is not None:
            vehicles = [v for v in vehicles if v.get_vehicle_type() == vehicle_type]
        return vehicles

    # Bataryası belirtilen yüzdenin altındaki araçları döndürür.
    def get_low_battery_vehicles(self, threshold: float = 20.0):
        if not VehicleBase.validate_battery_level(threshold):
            raise ValueError("Eşik değeri 0 ile 100 arasında olmalıdır.")
        return [v for v in self._repository.get_all() if v.battery_level < threshold]
    
    # Verilen araç listesiyle hazır bir servis nesnesi oluşturur.
    @classmethod
    def from_vehicle_list(cls, vehicles: list):
        repo = VehicleRepository()
        service = cls(repo)
        for vehicle in vehicles:
            service.add_vehicle(vehicle)
        return service

    # Filodaki tüm araçların toplam tahmini menzilini çok biçimlilikle hesaplar.
    def calculate_total_fleet_range(self):
        return round(sum(v.calculate_range() for v in self._repository.get_all()), 2)

    # Filodaki tüm araçların tür ve özet bilgilerini çok biçimlilikle listeler.
    def get_fleet_summary(self):
        return [f"{v.get_vehicle_type()}: {str(v)} | Menzil: {v.calculate_range()} km" for v in self._repository.get_all()]

    # Verilen araç listesinin ortalama batarya yüzdesini hesaplar.
    @staticmethod
    def calculate_average_battery(vehicles: list):
        if not vehicles:
            return 0.0
        return round(sum(v.battery_level for v in vehicles) / len(vehicles), 2)