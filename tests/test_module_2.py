import unittest
from app.modules.module_2.implementations import (
    SlowChargingSession,
    FastChargingSession,
    SolarChargingSession,
    ChargingService,
)
from app.modules.module_2.repository import ChargingRepository


class TestModule2Charging(unittest.TestCase):
    def setUp(self):
        self.repo = ChargingRepository()
        self.service = ChargingService(self.repo)

        self.slow = SlowChargingSession(
            session_id="TST-001",
            vehicle_id="EV-101",
            station_name="Merkez AC",
            session_date="2026-12-10",
            start_level=20.0,
            target_level=80.0,
        )
        self.fast = FastChargingSession(
            session_id="TST-002",
            vehicle_id="EV-102",
            station_name="Otoyol DC",
            session_date="2026-12-10",
            start_level=10.0,
            target_level=80.0,
        )
        self.solar = SolarChargingSession(
            session_id="TST-003",
            vehicle_id="EV-101",
            station_name="Solar Park",
            session_date="2026-12-10",
            start_level=30.0,
            target_level=90.0,
        )

    def test_repository_add_and_duplicate_error(self):
        self.repo.add(self.slow)
        self.assertEqual(self.repo.count(), 1)
        self.assertEqual(self.repo.get_by_id("TST-001"), self.slow)

        with self.assertRaises(ValueError):
            self.repo.add(self.slow)

    def test_repository_filters_and_remove(self):
        self.repo.add(self.slow)
        self.repo.add(self.fast)
        self.repo.add(self.solar)

        self.assertEqual(len(self.repo.filter_by_vehicle("EV-101")), 2)
        self.assertEqual(len(self.repo.filter_by_station("otoyol dc")), 1)
        self.assertEqual(len(self.repo.filter_by_status("planned")), 3)

        self.assertTrue(self.repo.remove("TST-002"))
        self.assertFalse(self.repo.remove("YOK-999"))
        self.assertEqual(self.repo.count(), 2)

    def test_service_lifecycle_and_cancel(self):
        self.service.plan_session(self.slow)
        self.service.start_session("TST-001")
        self.assertEqual(self.slow.status, "charging")

        self.service.complete_session("TST-001")
        self.assertEqual(self.slow.status, "completed")

        # Tamamlanmış oturum iptal edilemez
        with self.assertRaises(ValueError):
            self.service.cancel_session("TST-001")

    def test_cost_duration_and_summary_report(self):
        self.service.plan_session(self.slow)
        self.service.plan_session(self.fast)
        self.service.plan_session(self.solar)

        self.service.start_session("TST-001")
        self.service.complete_session("TST-001")
        self.service.cancel_session("TST-003")

        # Süre ve maliyet pozitif olmalı, hızlı şarj yavaş şarjdan kısa sürmeli
        slow_dur = self.slow.calculate_estimated_duration(75.0)
        fast_dur = self.fast.calculate_estimated_duration(75.0)
        self.assertGreater(slow_dur, fast_dur)
        self.assertGreater(self.slow.calculate_cost(75.0), 0)

        report = self.service.generate_summary_report(75.0)
        self.assertEqual(report["total_sessions"], 3)
        self.assertEqual(report["status_counts"]["completed"], 1)
        self.assertEqual(report["status_counts"]["planned"], 1)
        self.assertEqual(report["status_counts"]["cancelled"], 1)
        self.assertGreater(report["total_cost_tl"], 0)


if __name__ == "__main__":
    unittest.main()