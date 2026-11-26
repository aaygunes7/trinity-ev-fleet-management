from abc import ABC,abstractmethod

# Filodaki elektrikli araçlar için temel soyut sınıf.
class VehicleBase(ABC):
    VALID_STATUSES=("available","on_trip","charging","maintenance")

    # Aracın temel özelliklerini başlatır.
    def __init__(self,vehicle_id:str,plate:str,model:str,battery_capacity_kwh:float,battery_level:float=100.0,status="available"):
        self.vehicle_id=vehicle_id
        self.plate=plate
        self.model=model
        self.battery_capacity_kwh=battery_capacity_kwh
        self.battery_level=battery_level
        self.status=status

    # Araç kimlik numarasını döndürür.
    @property
    def vehicle_id(self):
        return self._vehicle_id

    # Araç kimlik numarasını doğrular ve atar.
    @vehicle_id.setter
    def vehicle_id(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("vehicle id boş olamaz ayrıca metin olmalıdır.")
        self._vehicle_id=value.strip()

    # Araç plakasını döndürür.
    @property
    def plate(self):
        return self._plate

    # Araç plakasını doğrular ve büyük harfle atar.
    @plate.setter
    def plate(self,value:str):
        if not self.validate_plate(value):
            raise ValueError("Geçersiz plaka")
        self._plate=value.strip().upper()

    # Araç modelini döndürür.
    @property
    def model(self):
        return self._model

    # Araç modelini doğrular ve atar.
    @model.setter
    def model(self,value:str):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Model adı boş olamaz.")
        self._model=value.strip()

    # Batarya kapasitesini kWh cinsinden döndürür.
    @property
    def battery_capacity_kwh(self):
        return self._battery_capacity_kwh

    # Batarya kapasitesinin pozitif olduğunu doğrular ve atar.
    @battery_capacity_kwh.setter
    def battery_capacity_kwh(self,value:float):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Batarya kapasitesi 0'dan büyük olmalıdır.")
        self._battery_capacity_kwh = float(value)

    # Mevcut batarya yüzdesini döndürür.
    @property
    def battery_level(self):
        return self._battery_level

    # Batarya seviyesinin 0 ile 100 arasında olduğunu doğrular ve atar.
    @battery_level.setter
    def battery_level(self, value: float):
        if not self.validate_battery_level(value):
            raise ValueError("Batarya seviyesi 0 ile 100 arasında olmalıdır.")
        self._battery_level = float(value)

    # Aracın mevcut durumunu döndürür.
    @property
    def status(self):
        return self._status

    # Aracın durumunun geçerli olduğunu doğrular ve atar.
    @status.setter
    def status(self, value: str):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz değer. Geçerli değerler: {self.VALID_STATUSES}")
        self._status = value

    # Aracın tahmini menzilini hesaplar.
    @abstractmethod
    def calculate_range(self):
        pass

    # Araç türünü döndürür.
    @abstractmethod
    def get_vehicle_type(self):
        pass

    # Aracın sefere uygun olup olmadığını kontrol eder.
    def is_available(self, min_battery: float = 20.0):
        return self._status == "available" and self._battery_level >= min_battery

    # Araç bilgilerini sözlük formatında döndürür.
    def to_dict(self):
        return {
            "vehicle_id": self._vehicle_id,
            "plate": self._plate,
            "model": self._model,
            "vehicle_type": self.get_vehicle_type(),
            "battery_capacity_kwh": self._battery_capacity_kwh,
            "battery_level": self._battery_level,
            "status": self._status,
        }

    # Sistemde tanımlı geçerli araç durumlarını döndürür.
    @classmethod
    def get_valid_statuses(cls):
        return cls.VALID_STATUSES

    # Batarya seviyesinin 0 ile 100 arasında olduğunu kontrol eder.
    @staticmethod
    def validate_battery_level(level: float):
        return isinstance(level, (int, float)) and 0 <= level <= 100

    # Plakanın geçerli formatta olduğunu kontrol eder.
    @staticmethod
    def validate_plate(plate: str):
        return isinstance(plate, str) and len(plate.strip()) >= 5

    # Aracın okunabilir metin temsilini döndürür.
    def __str__(self):
        return f"[{self.get_vehicle_type()}] {self._plate} - {self._model} (%{self._battery_level:.1f}, {self._status})"