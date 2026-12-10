from app.modules.module_3.analytics import TripAnalytics
from app.modules.module_3.service import TripService


def run_module_3():
    service = TripService()
    analytics = TripAnalytics(service.repository)

    print("--- Module 3: Sefer Yönetimi ---")

    trips = [
        {
            "trip_id": "TRP501",
            "vehicle_id": "EV01",
            "driver_name": "Ahmet Yılmaz",
            "distance_km": 48.0,
            "trip_date": "2026-12-09",
            "trip_type": "delivery",
            "extra_value": 14,
            "available_battery_kwh": 60.0,
        },
        {
            "trip_id": "TRP502",
            "vehicle_id": "EV02",
            "driver_name": "Ayşe Demir",
            "distance_km": 32.5,
            "trip_date": "2026-12-09",
            "trip_type": "passenger",
            "extra_value": 4,
            "available_battery_kwh": 50.0,
        },
        {
            "trip_id": "TRP503",
            "vehicle_id": "EV03",
            "driver_name": "Mehmet Kaya",
            "distance_km": 55.0,
            "trip_date": "2026-12-10",
            "trip_type": "service",
            "extra_value": "Atakum",
            "available_battery_kwh": 70.0,
        },
    ]

    result = service.bulk_create_trips(trips)
    print(f"Eklenen sefer sayısı: {len(result['created'])}")

    service.start_trip("TRP501")
    service.complete_trip("TRP501")
    service.start_trip("TRP502")

    report = analytics.generate_full_report(unit_price_per_kwh=3.5)
    print("\nSefer Özeti:")
    print(f"Toplam sefer: {report['total_trips']}")
    print(f"Toplam mesafe: {report['total_distance_km']} km")
    print(f"Toplam batarya: {report['total_battery_kwh']} kWh")
    print(f"Tahmini maliyet: {report['estimated_energy_cost']} TL")
    print(f"En aktif araç: {report['most_active_vehicle']}")
    print(f"Durumlar: {report['status_distribution']}")


if __name__ == "__main__":
    run_module_3()