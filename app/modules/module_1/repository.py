from .base import VehicleBase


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