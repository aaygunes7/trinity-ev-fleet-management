from .base import VehicleBase
import json


# Araç verilerini bellekte yöneten repository sınıfı.
class VehicleRepository:
    # Araç kayıtlarını tutacak sözlüğü başlatır.
    def __init__(self):
        self._vehicles = {}

    # Yeni bir aracı repository'e ekler.
    def add(self, vehicle: VehicleBase):
        if not isinstance(vehicle, VehicleBase):
            raise TypeError("Sadece VehicleBase türevi nesneler eklenebilir.")
        if vehicle.vehicle_id in self._vehicles:
            raise ValueError(f"{vehicle.vehicle_id} ID'li araç zaten kayıtlı.")
        self._vehicles[vehicle.vehicle_id] = vehicle

    # Verilen ID'ye sahip aracı kayıtlardan siler.
    def delete(self, vehicle_id: str):
        if vehicle_id not in self._vehicles:
            raise KeyError(f"{vehicle_id} ID'li araç bulunamadı.")
        return self._vehicles.pop(vehicle_id)

    # Verilen ID'ye sahip aracı döndürür, yoksa None verir.
    def get_by_id(self, vehicle_id: str):
        return self._vehicles.get(vehicle_id)

    # Kayıtlı araçları liste olarak döndürür.
    def get_all(self):
        return list(self._vehicles.values())

    # Belirtilen duruma sahip araçları filtreleyip döndürür.
    def filter_by_status(self, status: str):
        if status not in VehicleBase.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: {status}")
        return [v for v in self._vehicles.values() if v.status == status]

    # Belirtilen araç türüne göre araçları filtreleyip döndürür.
    def filter_by_type(self, vehicle_type: str):
        return [v for v in self._vehicles.values() if v.get_vehicle_type() == vehicle_type]
    
    # Kayıtlı toplam araç sayısını döndürür.
    def count(self):
        return len(self._vehicles)

    # Verilen ID'ye sahip aracın kayıtlı olup olmadığını kontrol eder.
    def exists(self, vehicle_id: str):
        return vehicle_id in self._vehicles

    # Araçları durumlarına göre sayarak sözlük olarak döndürür.
    def count_by_status(self):
        counts = {status: 0 for status in VehicleBase.VALID_STATUSES}
        for vehicle in self._vehicles.values():
            counts[vehicle.status] += 1
        return counts

    # Araçları türlerine göre sayarak sözlük olarak döndürür.
    def count_by_type(self):
        counts = {}
        for vehicle in self._vehicles.values():
            v_type = vehicle.get_vehicle_type()
            counts[v_type] = counts.get(v_type, 0) + 1
        return counts

    # Tüm araç kayıtlarını belirtilen JSON dosyasına kaydeder.
    def save_to_json(self, file_path: str):
        data = [vehicle.to_dict() for vehicle in self._vehicles.values()]
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    # Belirtilen JSON dosyasındaki ham araç kayıtlarını okur.
    def load_raw_from_json(self, file_path: str):
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return json.load(file)
        except FileNotFoundError:
            raise FileNotFoundError(f"JSON dosyası bulunamadı: {file_path}")
        except json.JSONDecodeError:
            raise ValueError(f"Geçersiz JSON formatı: {file_path}")
        
        # Mevcut bir aracın kaydını repository üzerinde günceller.
    def update(self, vehicle: VehicleBase):
        if not isinstance(vehicle, VehicleBase):
            raise TypeError("Sadece VehicleBase alt sınıfı nesneler güncellenebilir.")
        if vehicle.vehicle_id not in self._vehicles:
            raise KeyError(f"Güncellenecek araç bulunamadı: {vehicle.vehicle_id}")
        self._vehicles[vehicle.vehicle_id] = vehicle

    # Plaka bilgisine göre aracı büyük-küçük harf duyarsız olarak bulur.
    def get_by_plate(self, plate: str):
        if not plate or not plate.strip():
            raise ValueError("Plaka boş olamaz.")
        target = plate.strip().upper()
        for vehicle in self._vehicles.values():
            if vehicle.plate.upper() == target:
                return vehicle
        return None

    # Model adında belirtilen anahtar kelimeyi içeren araçları listeler.
    def search_by_model(self, keyword: str):
        if not keyword or not keyword.strip():
            raise ValueError("Arama kelimesi boş olamaz.")
        key = keyword.strip().lower()
        return [v for v in self._vehicles.values() if key in v.model.lower()]

    # Batarya seviyesi belirtilen alt ve üst sınırlar arasında olan araçları filtreler.
    def filter_by_battery_range(self, min_level: float = 0.0, max_level: float = 100.0):
        if min_level < 0 or max_level > 100 or min_level > max_level:
            raise ValueError("Geçersiz batarya aralığı.")
        return [v for v in self._vehicles.values() if min_level <= v.battery_level <= max_level]

    # Tahmini menzili belirtilen kilometrenin üzerinde olan araçları filtreler.
    def filter_by_min_range(self, min_range_km: float):
        if min_range_km < 0:
            raise ValueError("Minimum menzil negatif olamaz.")
        return [v for v in self._vehicles.values() if v.calculate_range() >= min_range_km]

    # Sadece sefer için müsait olan araçları döndürür.
    def get_available_vehicles(self):
        return [v for v in self._vehicles.values() if v.is_available()]

    # Araçları batarya seviyesine göre sıralayarak listeler.
    def sort_by_battery(self, descending: bool = True):
        return sorted(self._vehicles.values(), key=lambda v: v.battery_level, reverse=descending)

    # Araçları tahmini menzillerine göre sıralayarak listeler.
    def sort_by_range(self, descending: bool = True):
        return sorted(self._vehicles.values(), key=lambda v: v.calculate_range(), reverse=descending)

    # Belirtilen türdeki en yüksek bataryalı aracı döndürür.
    def get_highest_battery_by_type(self, vehicle_type: str):
        filtered = self.filter_by_type(vehicle_type)
        if not filtered:
            return None
        return max(filtered, key=lambda v: v.battery_level)

    # Repository içindeki tüm araç kayıtlarını temizler.
    def clear(self):
        self._vehicles.clear()