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