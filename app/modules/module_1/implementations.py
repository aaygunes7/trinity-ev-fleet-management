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
    
    # Otomobil bilgilerini koltuk sayısıyla birlikte sözlük formatında döndürür.
    def to_dict(self):
        data = super().to_dict()
        data["seat_count"] = self.seat_count
        return data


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
    
    # Van bilgilerini yük kapasitesiyle birlikte sözlük formatında döndürür.
    def to_dict(self):
        data = super().to_dict()
        data["cargo_capacity_kg"] = self.cargo_capacity_kg
        return data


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

    # Minibüs bilgilerini yolcu kapasitesiyle birlikte sözlük formatında döndürür.
    def to_dict(self):
        data = super().to_dict()
        data["passenger_capacity"] = self.passenger_capacity
        return data

    # Ağır yük taşımacılığı yapan elektrikli kamyon sınıfı.
class ElectricTruck(VehicleBase):
    # Elektrikli kamyon nesnesini tonaj ve aks sayısı bilgileriyle başlatır.
    def __init__(self, vehicle_id: str, plate: str, model: str, battery_capacity_kwh: float, max_payload_tons: float = 10.0, axle_count: int = 3, battery_level: float = 100.0, status: str = "available"):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, status)
        self.max_payload_tons = max_payload_tons
        self.axle_count = axle_count
        self._current_load_tons = 0.0

    # Maksimum yük kapasitesini döndürür.
    @property
    def max_payload_tons(self):
        return self._max_payload_tons

    # Maksimum yük kapasitesini doğrulayarak atar.
    @max_payload_tons.setter
    def max_payload_tons(self, value: float):
        if value <= 0 or value > 40:
            raise ValueError("Maksimum yük kapasitesi 0 ile 40 ton arasında olmalıdır.")
        self._max_payload_tons = float(value)

    # Aks sayısını döndürür.
    @property
    def axle_count(self):
        return self._axle_count

    # Aks sayısını doğrulayarak atar.
    @axle_count.setter
    def axle_count(self, value: int):
        if value < 2 or value > 6:
            raise ValueError("Aks sayısı 2 ile 6 arasında olmalıdır.")
        self._axle_count = int(value)

    # Mevcut yük miktarını döndürür.
    @property
    def current_load_tons(self):
        return self._current_load_tons

    # Kamyona yük ekler ve kapasite aşımını kontrol eder.
    def load_cargo(self, tons: float):
        if tons <= 0:
            raise ValueError("Eklenecek yük miktarı pozitif olmalıdır.")
        if self._current_load_tons + tons > self._max_payload_tons:
            raise ValueError("Maksimum yük kapasitesi aşıldı.")
        self._current_load_tons = round(self._current_load_tons + tons, 2)

    # Kamyondaki tüm yükü boşaltır.
    def unload_cargo(self):
        self._current_load_tons = 0.0

    # Mevcut yük oranına göre elektrikli kamyonun tahmini menzilini hesaplar.
    def calculate_range(self):
        load_factor = 1.0 - (self._current_load_tons / self._max_payload_tons) * 0.25
        usable_kwh = self.battery_capacity_kwh * (self.battery_level / 100.0)
        return round(usable_kwh * 1.6 * load_factor, 2)

    # Araç türünü döndürür.
    def get_vehicle_type(self):
        return "ElectricTruck"

    # Kamyon bilgilerini sözlük formatında döndürür.
    def to_dict(self):
        data = super().to_dict()
        data.update({"max_payload_tons": self._max_payload_tons, "axle_count": self._axle_count, "current_load_tons": self._current_load_tons})
        return data


# Kısa mesafe şehir içi ulaşım için elektrikli scooter sınıfı.
class ElectricScooter(VehicleBase):
    # Elektrikli scooter nesnesini hız limiti ve katlanabilirlik bilgisiyle başlatır.
    def __init__(self, vehicle_id: str, plate: str, model: str, battery_capacity_kwh: float, max_speed_kmh: int = 25, is_foldable: bool = True, battery_level: float = 100.0, status: str = "available"):
        super().__init__(vehicle_id, plate, model, battery_capacity_kwh, battery_level, status)
        self.max_speed_kmh = max_speed_kmh
        self._is_foldable = bool(is_foldable)
        self._is_locked = True

    # Maksimum hız limitini döndürür.
    @property
    def max_speed_kmh(self):
        return self._max_speed_kmh

    # Maksimum hız limitini doğrulayarak atar.
    @max_speed_kmh.setter
    def max_speed_kmh(self, value: int):
        if value < 10 or value > 45:
            raise ValueError("Scooter hız limiti 10 ile 45 km/s arasında olmalıdır.")
        self._max_speed_kmh = int(value)

    # Scooter kilit durumunu döndürür.
    @property
    def is_locked(self):
        return self._is_locked

    # Sürüş için scooter kilidini açar.
    def unlock(self):
        if self.status != "available":
            raise ValueError("Sadece müsait durumdaki scooterların kilidi açılabilir.")
        self._is_locked = False
        self.status = "on_trip"

    # Sürüş sonunda scooterı kilitler.
    def lock(self):
        self._is_locked = True
        if self.status == "on_trip":
            self.status = "available"

    # Elektrikli scooterın tahmini menzilini hesaplar.
    def calculate_range(self):
        usable_kwh = self.battery_capacity_kwh * (self.battery_level / 100.0)
        return round(usable_kwh * 45.0, 2)

    # Araç türünü döndürür.
    def get_vehicle_type(self):
        return "ElectricScooter"

    # Scooter bilgilerini sözlük formatında döndürür.
    def to_dict(self):
        data = super().to_dict()
        data.update({"max_speed_kmh": self._max_speed_kmh, "is_foldable": self._is_foldable, "is_locked": self._is_locked})
        return data

    # Araç yönetimi iş kurallarını yürüten servis sınıfı.
class VehicleService:
    # Servisi bir repository nesnesiyle başlatır.
    def __init__(self, repository: VehicleRepository):
        if not isinstance(repository, VehicleRepository):
            raise TypeError("Geçerli bir VehicleRepository nesnesi verilmelidir.")
        self._repository = repository
        self._maintenance_logs = []
        self._charge_logs = []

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
    
    # Aracı bakıma alır ve bakım kaydını geçmişe ekler.
    def start_maintenance(self, vehicle_id: str, reason: str, estimated_cost: float = 0.0):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"Araç bulunamadı: {vehicle_id}")
        if not reason or not reason.strip():
            raise ValueError("Bakım sebebi boş olamaz.")
        if estimated_cost < 0:
            raise ValueError("Tahmini maliyet negatif olamaz.")
        if vehicle.status == "on_trip":
            raise ValueError("Seferdeki araç bakıma alınamaz.")
        vehicle.status = "maintenance"
        record = {"vehicle_id": vehicle.vehicle_id, "plate": vehicle.plate, "reason": reason.strip(), "estimated_cost": float(estimated_cost), "completed": False}
        self._maintenance_logs.append(record)
        return record

    # Aracın bakımını tamamlar ve durumunu müsait yapar.
    def complete_maintenance(self, vehicle_id: str):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"Araç bulunamadı: {vehicle_id}")
        if vehicle.status != "maintenance":
            raise ValueError("Araç şu anda bakımda değil.")
        vehicle.status = "available"
        for log in reversed(self._maintenance_logs):
            if log["vehicle_id"] == vehicle_id and not log["completed"]:
                log["completed"] = True
                return log
        return None

    # Tüm filonun veya belirli bir aracın bakım geçmişini döndürür.
    def get_maintenance_history(self, vehicle_id: str = None):
        if vehicle_id is None:
            return list(self._maintenance_logs)
        return [log for log in self._maintenance_logs if log["vehicle_id"] == vehicle_id]

    # Kayıtlı tüm bakımların toplam tahmini maliyetini hesaplar.
    def get_total_maintenance_cost(self):
        return round(sum(log["estimated_cost"] for log in self._maintenance_logs), 2)

    # Aracı belirtilen yüzde kadar şarj eder ve şarj kaydı oluşturur.
    def charge_vehicle(self, vehicle_id: str, amount_percent: float):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"Araç bulunamadı: {vehicle_id}")
        if amount_percent <= 0:
            raise ValueError("Şarj miktarı pozitif olmalıdır.")
        if vehicle.status == "on_trip":
            raise ValueError("Seferdeki araç şarj edilemez.")
        old_level = vehicle.battery_level
        new_level = min(100.0, round(old_level + amount_percent, 2))
        vehicle.battery_level = new_level
        if new_level == 100.0 and vehicle.status == "charging":
            vehicle.status = "available"
        elif new_level < 100.0:
            vehicle.status = "charging"
        log = {"vehicle_id": vehicle.vehicle_id, "before": old_level, "after": new_level, "added": round(new_level - old_level, 2)}
        self._charge_logs.append(log)
        return log

    # Düşük bataryalı müsait araçları hedef seviyeye kadar şarj eder.
    def charge_all_low_battery(self, threshold: float = 20.0, target_level: float = 80.0):
        if target_level <= threshold or target_level > 100.0:
            raise ValueError("Hedef batarya seviyesi eşik değerden büyük ve en fazla 100 olmalıdır.")
        charged = []
        for vehicle in self.get_low_battery_vehicles(threshold):
            if vehicle.status in ("available", "charging"):
                needed = round(target_level - vehicle.battery_level, 2)
                if needed > 0:
                    charged.append(self.charge_vehicle(vehicle.vehicle_id, needed))
        return charged

    # Belirtilen mesafe için sefer simülasyonu yapar ve bataryayı düşürür.
    def simulate_trip(self, vehicle_id: str, distance_km: float):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"Araç bulunamadı: {vehicle_id}")
        if distance_km <= 0:
            raise ValueError("Mesafe pozitif olmalıdır.")
        if not vehicle.is_available():
            raise ValueError("Araç sefer için müsait değil.")
        current_range = vehicle.calculate_range()
        if distance_km > current_range:
            raise ValueError(f"Yetersiz menzil. Mevcut menzil: {current_range} km")
        consumed_percent = round(vehicle.battery_level * (distance_km / current_range), 2)
        vehicle.battery_level = max(0.0, round(vehicle.battery_level - consumed_percent, 2))
        return {"vehicle_id": vehicle.vehicle_id, "distance_km": distance_km, "consumed_percent": consumed_percent, "remaining_battery": vehicle.battery_level, "remaining_range_km": vehicle.calculate_range()}

    # İstenen menzili karşılayan en uygun müsait aracı bulur.
    def find_best_vehicle_for_trip(self, required_range_km: float, vehicle_type: str = None):
        if required_range_km <= 0:
            raise ValueError("Gerekli menzil pozitif olmalıdır.")
        candidates = []
        for vehicle in self._repository.get_all():
            if not vehicle.is_available():
                continue
            if vehicle_type and vehicle.get_vehicle_type() != vehicle_type:
                continue
            if vehicle.calculate_range() >= required_range_km:
                candidates.append(vehicle)
        if not candidates:
            return None
        candidates.sort(key=lambda v: v.calculate_range())
        return candidates[0]

    # Tüm filonun veya belirli bir aracın şarj geçmişini döndürür.
    def get_charge_history(self, vehicle_id: str = None):
        if vehicle_id is None:
            return list(self._charge_logs)
        return [log for log in self._charge_logs if log["vehicle_id"] == vehicle_id]

    # Filonun durum dağılımı, ortalama batarya ve menzil raporunu döndürür.
    def get_fleet_health_report(self):
        vehicles = self._repository.get_all()
        return {
            "total_vehicles": len(vehicles),
            "available": len([v for v in vehicles if v.status == "available"]),
            "charging": len([v for v in vehicles if v.status == "charging"]),
            "maintenance": len([v for v in vehicles if v.status == "maintenance"]),
            "on_trip": len([v for v in vehicles if v.status == "on_trip"]),
            "average_battery": self.calculate_average_battery(vehicles),
            "total_range_km": self.calculate_total_fleet_range(),
            "total_maintenance_cost": self.get_total_maintenance_cost(),
        }
    
    # Belirtilen aracın plaka veya model bilgisini doğrulayarak günceller.
    def update_vehicle_info(self, vehicle_id: str, new_plate: str = None, new_model: str = None):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"Araç bulunamadı: {vehicle_id}")
        if new_plate is not None:
            existing = self._repository.get_by_plate(new_plate)
            if existing is not None and existing.vehicle_id != vehicle_id:
                raise ValueError(f"Bu plaka başka bir araçta kayıtlı: {new_plate}")
            vehicle.plate = new_plate
        if new_model is not None:
            vehicle.model = new_model
        self._repository.update(vehicle)
        return vehicle

    # Belirtilen araç listesinin durumunu toplu olarak günceller.
    def batch_change_status(self, vehicle_ids: list, new_status: str):
        updated = []
        for vid in vehicle_ids:
            vehicle = self._repository.get_by_id(vid)
            if vehicle is None:
                raise KeyError(f"Araç bulunamadı: {vid}")
            vehicle.status = new_status
            updated.append(vehicle.vehicle_id)
        return updated

    # Aracın hedef batarya seviyesine ulaşması için tahmini şarj süresini saat cinsinden hesaplar.
    def estimate_charging_hours(self, vehicle_id: str, charger_power_kw: float = 22.0, target_level: float = 100.0):
        vehicle = self._repository.get_by_id(vehicle_id)
        if vehicle is None:
            raise KeyError(f"Araç bulunamadı: {vehicle_id}")
        if charger_power_kw <= 0:
            raise ValueError("Şarj gücü pozitif olmalıdır.")
        if target_level <= 0 or target_level > 100:
            raise ValueError("Hedef batarya seviyesi 0 ile 100 arasında olmalıdır.")
        if vehicle.battery_level >= target_level:
            return 0.0
        needed_percent = target_level - vehicle.battery_level
        needed_kwh = vehicle.battery_capacity_kwh * (needed_percent / 100.0)
        return round(needed_kwh / charger_power_kw, 2)

    # Belirtilen menzili tek şarjla gidebilecek tüm müsait araçları listeler.
    def get_vehicles_for_distance(self, distance_km: float):
        if distance_km <= 0:
            raise ValueError("Mesafe pozitif olmalıdır.")
        return [v for v in self._repository.get_available_vehicles() if v.calculate_range() >= distance_km]

    # En yüksek menzile sahip ilk N aracı büyükten küçüğe sıralı döndürür.
    def get_top_range_vehicles(self, limit: int = 3):
        if limit <= 0:
            raise ValueError("Limit pozitif olmalıdır.")
        return self._repository.sort_by_range(descending=True)[:limit]

    # Araç türlerine göre sayı, ortalama batarya ve toplam menzil dağılımını hesaplar.
    def get_type_analytics(self):
        analytics = {}
        for vehicle in self._repository.get_all():
            v_type = vehicle.get_vehicle_type()
            if v_type not in analytics:
                analytics[v_type] = {"count": 0, "total_battery": 0.0, "total_range_km": 0.0}
            analytics[v_type]["count"] += 1
            analytics[v_type]["total_battery"] += vehicle.battery_level
            analytics[v_type]["total_range_km"] += vehicle.calculate_range()
        for data in analytics.values():
            data["avg_battery"] = round(data["total_battery"] / data["count"], 2)
            data["total_range_km"] = round(data["total_range_km"], 2)
            del data["total_battery"]
        return analytics

    # Filoda bakımda olan tüm araçların bakımını toplu olarak tamamlar.
    def complete_all_maintenance(self):
        completed_ids = []
        for vehicle in self._repository.filter_by_status("maintenance"):
            self.complete_maintenance(vehicle.vehicle_id)
            completed_ids.append(vehicle.vehicle_id)
        return completed_ids

    # Filodaki kritik batarya seviyesindeki araçlar için uyarı mesajları üretir.
    def get_battery_alerts(self, critical_threshold: float = 20.0):
        alerts = []
        for vehicle in self.get_low_battery_vehicles(critical_threshold):
            alerts.append(f"UYARI: {vehicle.vehicle_id} ({vehicle.plate}) batarya %{vehicle.battery_level}")
        return alerts