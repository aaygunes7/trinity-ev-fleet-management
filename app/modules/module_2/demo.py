from .implementations import (
    SlowChargingSession,
    FastChargingSession,
    SolarChargingSession,
    ChargingService,
)
from .repository import ChargingRepository


def run_demo():
    repo = ChargingRepository()
    service = ChargingService(repo)

    # 1. Farklı şarj oturumları oluştur
    slow_session = SlowChargingSession(
        session_id="CHG-001",
        vehicle_id="EV-101",
        station_name="Merkez Otopark AC",
        session_date="2026-12-08",
        start_level=20.0,
        target_level=80.0,
    )

    fast_session = FastChargingSession(
        session_id="CHG-002",
        vehicle_id="EV-102",
        station_name="Otoyol DC Hızlı",
        session_date="2026-12-08",
        start_level=15.0,
        target_level=85.0,
    )

    solar_session = SolarChargingSession(
        session_id="CHG-003",
        vehicle_id="EV-101",
        station_name="Güneş Enerjili İstasyon",
        session_date="2026-12-08",
        start_level=30.0,
        target_level=90.0,
    )

    # 2. Oturumları servis üzerinden planla
    for session in (slow_session, fast_session, solar_session):
        service.plan_session(session)

    # 3. Durum geçişlerini test et
    service.start_session("CHG-001")
    service.complete_session("CHG-001")

    service.start_session("CHG-002")
    service.cancel_session("CHG-003")

    # 4. Oturum detaylarını, tahmini süre ve maliyetleri yazdır
    print("=== ŞARJ OTURUMLARI ===")
    for s in repo.list_all():
        duration = s.calculate_estimated_duration(battery_capacity_kwh=75.0)
        cost = s.calculate_cost(battery_capacity_kwh=75.0)
        print(f"{s} | Süre: {duration} dk | Maliyet: {cost} TL")

    # 5. Özet raporu yazdır
    print("\n=== ÖZET RAPOR ===")
    report = service.generate_summary_report(battery_capacity_kwh=75.0)
    print(f"Toplam Oturum: {report['total_sessions']}")
    print(f"Durum Dağılımı: {report['status_counts']}")
    print(f"Toplam Maliyet (İptaller Hariç): {report['total_cost_tl']} TL")


if __name__ == "__main__":
    run_demo()