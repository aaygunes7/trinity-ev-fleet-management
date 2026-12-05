from app.modules.module_3.exceptions import InvalidTripDataError
from app.modules.module_3.repository import TripRepository


# Sefer verileri üzerinden istatistik, özet ve maliyet raporları üreten sınıf
class TripAnalytics:
    # Kurucu metot
    def __init__(self, repository):
        if not isinstance(repository, TripRepository):
            raise InvalidTripDataError("repository", "Analiz için geçerli bir TripRepository nesnesi gereklidir.")
        self.repository = repository

    # İsteğe bağlı durum filtresine göre sefer listesini döndürür
    def _get_filtered_trips(self, status=None):
        if status is None:
            return self.repository.get_all()
        return self.repository.find_by_status(status)

    # Toplam kat edilen mesafeyi (km) hesaplar
    def get_total_distance(self, status=None):
        trips = self._get_filtered_trips(status)
        return round(sum(trip.distance_km for trip in trips), 2)

    # Toplam batarya tüketimini (kWh) hesaplar
    def get_total_battery_consumption(self, status=None):
        trips = self._get_filtered_trips(status)
        return round(sum(trip.calculate_battery_consumption() for trip in trips), 2)

    # Sefer başına ortalama mesafeyi (km) hesaplar
    def get_average_distance(self, status=None):
        trips = self._get_filtered_trips(status)
        if not trips:
            return 0.0
        return round(sum(trip.distance_km for trip in trips) / len(trips), 2)

    # Seferlerin durumlarına göre dağılımını döndürür
    def get_status_distribution(self):
        counts = {
            "planned": 0,
            "in_progress": 0,
            "completed": 0,
            "cancelled": 0,
        }
        for trip in self.repository.get_all():
            if trip.status in counts:
                counts[trip.status] += 1
        return counts

    # Seferlerin türlerine göre dağılımını döndürür
    def get_type_distribution(self):
        counts = {
            "delivery": 0,
            "passenger": 0,
            "service": 0,
        }
        for trip in self.repository.get_all():
            trip_type = trip.to_dict().get("trip_type")
            if trip_type in counts:
                counts[trip_type] += 1
        return counts

    # Araç bazlı sefer sayısı, toplam km ve batarya tüketimi özetini çıkarır
    def get_vehicle_summary(self):
        summary = {}
        for trip in self.repository.get_all():
            vid = trip.vehicle_id
            if vid not in summary:
                summary[vid] = {"trip_count": 0, "total_km": 0.0, "total_kwh": 0.0}
            summary[vid]["trip_count"] += 1
            summary[vid]["total_km"] = round(summary[vid]["total_km"] + trip.distance_km, 2)
            summary[vid]["total_kwh"] = round(
                summary[vid]["total_kwh"] + trip.calculate_battery_consumption(), 2
            )
        return summary

    # Sürücü bazlı sefer sayısı, toplam km ve tamamlanan sefer özetini çıkarır
    def get_driver_summary(self):
        summary = {}
        for trip in self.repository.get_all():
            driver = trip.driver_name
            if driver not in summary:
                summary[driver] = {"trip_count": 0, "completed_count": 0, "total_km": 0.0}
            summary[driver]["trip_count"] += 1
            if trip.status == "completed":
                summary[driver]["completed_count"] += 1
            summary[driver]["total_km"] = round(summary[driver]["total_km"] + trip.distance_km, 2)
        return summary

    # En fazla sefer yapan aracın ID'sini döndürür
    def get_most_active_vehicle(self):
        summary = self.get_vehicle_summary()
        if not summary:
            return None
        return max(summary, key=lambda vid: summary[vid]["trip_count"])

    # En fazla mesafe yapan sürücünün adını döndürür
    def get_top_driver_by_distance(self):
        summary = self.get_driver_summary()
        if not summary:
            return None
        return max(summary, key=lambda name: summary[name]["total_km"])

    # En uzun mesafeli seferi döndürür
    def get_longest_trip(self):
        trips = self.repository.get_all()
        if not trips:
            return None
        return max(trips, key=lambda trip: trip.distance_km)

    # Birim kWh fiyatına göre tahmini toplam enerji maliyetini hesaplar
    def estimate_energy_cost(self, unit_price_per_kwh=3.5, status=None):
        if isinstance(unit_price_per_kwh, bool) or not isinstance(unit_price_per_kwh, (int, float)) or unit_price_per_kwh < 0:
            raise InvalidTripDataError("unit_price_per_kwh", "Birim fiyat 0 veya daha büyük bir sayı olmalıdır.")
        total_kwh = self.get_total_battery_consumption(status)
        return round(total_kwh * unit_price_per_kwh, 2)

    # Tüm istatistikleri tek bir özet raporda birleştirir
    def generate_full_report(self, unit_price_per_kwh=3.5):
        longest = self.get_longest_trip()
        return {
            "total_trips": self.repository.count(),
            "total_distance_km": self.get_total_distance(),
            "average_distance_km": self.get_average_distance(),
            "total_battery_kwh": self.get_total_battery_consumption(),
            "estimated_energy_cost": self.estimate_energy_cost(unit_price_per_kwh),
            "status_distribution": self.get_status_distribution(),
            "type_distribution": self.get_type_distribution(),
            "most_active_vehicle": self.get_most_active_vehicle(),
            "top_driver_by_distance": self.get_top_driver_by_distance(),
            "longest_trip_id": longest.trip_id if longest else None,

          
        }
