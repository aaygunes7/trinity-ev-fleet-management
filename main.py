from app.modules.module_1.implementations import ElectricCar, VehicleService
from app.modules.module_1.repository import VehicleRepository
from app.modules.module_2.implementations import ChargingService, FastChargingSession
from app.modules.module_2.repository import ChargingRepository
from app.modules.module_3.service import TripService


# Araç, sefer ve şarj modüllerini tek bir akışta birleştiren entegrasyon senaryosunu çalıştırır.
def main():
    print("=== ELEKTRİKLİ ARAÇ FİLO YÖNETİM SİSTEMİ (ENTEGRASYON) ===\n")

    vehicle_repo = VehicleRepository()
    vehicle_service = VehicleService(vehicle_repo)
    charging_repo = ChargingRepository()
    charging_service = ChargingService(charging_repo)
    trip_service = TripService()

    # 1. Adım: Araç sisteme kaydedilir (Modül 1 - Araç Yönetimi)
    car = ElectricCar(
        vehicle_id="V001",
        plate="34ABC123",
        model="Tesla Model 3",
        battery_capacity_kwh=75.0,
        seat_count=5,
        battery_level=40.0,
    )
    vehicle_service.add_vehicle(car)
    print(f"[1] Araç kaydedildi: {car.vehicle_id} | {car.model} | Batarya: %{car.battery_level}")

    # 2. Adım: Sefer öncesi aracın uygunluğu ve batarya seviyesi kontrol edilir (Modül 3 -> Modül 1)
    if not car.is_available():
        print(f"Araç sefer için uygun değil. Durum: {car.status}, Batarya: %{car.battery_level}")
        return

    available_kwh = car.battery_capacity_kwh * (car.battery_level / 100.0)
    trip = trip_service.create_trip(
        trip_id="TRP100",
        vehicle_id=car.vehicle_id,
        driver_name="Ahmet Yılmaz",
        distance_km=90.0,
        trip_date="2026-12-10",
        trip_type="delivery",
        extra_value=10,
        available_battery_kwh=available_kwh,
    )
    vehicle_service.change_status(car.vehicle_id, "on_trip")
    trip_service.start_trip(trip.trip_id)
    print(f"[2] Sefer başlatıldı: {trip.trip_id} | Araç durumu: {car.status}")

    # 3. Adım: Sefer tamamlanır ve tüketime göre aracın bataryası düşürülür (Modül 3 -> Modül 1)
    trip_service.complete_trip(trip.trip_id)
    consumed_kwh = trip.calculate_battery_consumption()
    consumed_percent = (consumed_kwh / car.battery_capacity_kwh) * 100.0
    car.battery_level = max(0.0, round(car.battery_level - consumed_percent, 1))
    vehicle_service.change_status(car.vehicle_id, "available")
    print(
        f"[3] Sefer tamamlandı: {trip.trip_id} | Tüketim: {consumed_kwh:.1f} kWh "
        f"| Kalan batarya: %{car.battery_level}"
    )

    # 4. Adım: Batarya seviyesi düşükse şarj oturumu planlanır ve tamamlanır (Modül 3 -> Modül 2)
    if car.battery_level < 25.0:
        session = FastChargingSession(
            session_id="CHG-100",
            vehicle_id=car.vehicle_id,
            station_name="ST-DC-01",
            session_date="2026-12-10",
            start_level=car.battery_level,
            target_level=80.0,
        )
        charging_service.schedule_session(session)
        vehicle_service.change_status(car.vehicle_id, "charging")
        charging_service.start_session(session.session_id)
        charging_service.complete_session(session.session_id)
        car.battery_level = session.target_level
        vehicle_service.change_status(car.vehicle_id, "available")
        cost = session.calculate_cost(car.battery_capacity_kwh)
        print(
            f"[4] Düşük batarya nedeniyle şarj tamamlandı: {session.session_id} "
            f"| Yeni batarya: %{car.battery_level} | Maliyet: {cost} TL"
        )


if __name__ == "__main__":
    main()