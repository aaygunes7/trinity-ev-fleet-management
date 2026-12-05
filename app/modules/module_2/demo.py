from .implementations import (
    SlowChargingSession,
    FastChargingSession,
    SolarChargingSession,
    ChargingService,
)
from .repository import ChargingRepository


def run_demo() -> None:
    print("=== ELEKTRİKLİ ARAÇ FİLO YÖNETİMİ - MODÜL 2 DEMO ===\n")

    # 1. Veri deposu ve servis katmanını başlat
    repository = ChargingRepository()
    service = ChargingService(repository)

    # 2. Farklı şarj türlerinde oturumlar oluştur
    slow_session = SlowChargingSession(
        session_id="CHG-001",
        vehicle_id="EV-101",
        station_id="ST-AC-01",
        initial_soc=20.0,
        target_soc=80.0,
        battery_capacity_kwh=60.0,
    )

    fast_session = FastChargingSession(
        session_id="CHG-002",
        vehicle_id="EV-102",
        station_id="ST-DC-05",
        initial_soc=15.0,
        target_soc=90.0,
        battery_capacity_kwh=75.0,
    )

    solar_session = SolarChargingSession(
        session_id="CHG-003",
        vehicle_id="EV-101",
        station_id="ST-SOLAR-02",
        initial_soc=30.0,
        target_soc=85.0,
        battery_capacity_kwh=60.0,
        solar_ratio=0.75,
    )

    # 3. Oturumları sisteme planla (ekle)
    for session in (slow_session, fast_session, solar_session):
        service.schedule_session(session)
        print(f"[PLANLANDI] {session.session_id} -> Araç: {session.vehicle_id}")

    print("\n--- Oturum Durum Geçişleri ---")
    # 4. Oturumları başlat ve tamamla
    service.start_session("CHG-001")
    print(f"[BAŞLATILDI] CHG-001 | Durum: {slow_session.status}")

    service.start_session("CHG-002")
    service.complete_session("CHG-002")
    print(f"[TAMAMLANDI] CHG-002 | Durum: {fast_session.status}")

    # 5. Araç bazlı geçmiş sorgulama
    print("\n--- EV-101 Aracı Şarj Geçmişi ---")
    ev101_history = service.get_vehicle_history("EV-101")
    for s in ev101_history:
        print(f"- {s.session_id} | Maliyet: {s.calculate_cost()} TL")

    # 6. Sistem özet raporu
    print("\n--- Genel Özet Raporu ---")
    report = service.generate_summary_report()
    for key, value in report.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    run_demo()