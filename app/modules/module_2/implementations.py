from .base import ChargingSessionBase

from typing import Dict, List
from .repository import ChargingRepository


# AC (Alternatif Akım) yavaş şarj oturumlarını temsil eden alt sınıf.
class SlowChargingSession(ChargingSessionBase):
    DEFAULT_POWER_KW = 11.0
    DEFAULT_UNIT_PRICE_TL = 7.50
    NIGHT_DISCOUNT_RATE = 0.15

    # Yavaş şarj oturumu nesnesini güç, birim fiyat ve gece tarifesi bilgisiyle oluşturur.
    def __init__(self, session_id: str, vehicle_id: str, station_name: str,
                 session_date: str, start_level: float, target_level: float,
                 power_kw: float = DEFAULT_POWER_KW,
                 unit_price_tl: float = DEFAULT_UNIT_PRICE_TL,
                 is_night_tariff: bool = False,
                 status: str = "planned"):
        super().__init__(
            session_id=session_id,
            vehicle_id=vehicle_id,
            station_name=station_name,
            session_date=session_date,
            start_level=start_level,
            target_level=target_level,
            status=status,
        )
        self.power_kw = power_kw
        self.unit_price_tl = unit_price_tl
        self.is_night_tariff = bool(is_night_tariff)

    # AC şarj gücünü (kW) döndürür.
    @property
    def power_kw(self) -> float:
        return self._power_kw

    # AC şarj gücünü geçerli aralıkta (3.7 - 22 kW) doğrular ve atar.
    @power_kw.setter
    def power_kw(self, value: float):
        if not (3.7 <= value <= 22.0):
            raise ValueError("AC yavaş şarj gücü 3.7 kW ile 22.0 kW arasında olmalıdır.")
        self._power_kw = float(value)

    # kWh başına birim fiyatı (TL) döndürür.
    @property
    def unit_price_tl(self) -> float:
        return self._unit_price_tl

    # Birim fiyatın sıfırdan büyük olduğunu doğrular ve atar.
    @unit_price_tl.setter
    def unit_price_tl(self, value: float):
        if value <= 0:
            raise ValueError("Birim enerji fiyatı sıfırdan büyük olmalıdır.")
        self._unit_price_tl = float(value)

    # Yavaş şarj için tahmini süreyi dakika cinsinden hesaplar (%90 verimlilik varsayımıyla).
    def calculate_estimated_duration(self, battery_capacity_kwh: float = 75.0) -> float:
        energy_kwh = self.calculate_energy_kwh(self.get_charge_delta(), battery_capacity_kwh)
        effective_power = self._power_kw * 0.90
        duration_minutes = (energy_kwh / effective_power) * 60.0
        return round(duration_minutes, 1)

    # Yavaş şarj oturumunun toplam maliyetini TL cinsinden hesaplar.
    def calculate_cost(self, battery_capacity_kwh: float = 75.0) -> float:
        energy_kwh = self.calculate_energy_kwh(self.get_charge_delta(), battery_capacity_kwh)
        total_cost = energy_kwh * self._unit_price_tl
        if self.is_night_tariff:
            total_cost *= (1.0 - self.NIGHT_DISCOUNT_RATE)
        return round(total_cost, 2)

    # Yavaş şarj oturumunun özet metnini döndürür.
    def __str__(self) -> str:
        tariff_label = "Gece Tarifesi" if self.is_night_tariff else "Standart Tarife"
        return f"{super().__str__()} | Tip: AC Yavaş ({self._power_kw} kW, {tariff_label})"


# DC (Doğru Akım) hızlı şarj oturumlarını temsil eden alt sınıf.
class FastChargingSession(ChargingSessionBase):
    DEFAULT_POWER_KW = 120.0
    DEFAULT_UNIT_PRICE_TL = 11.20
    DEFAULT_SERVICE_FEE_TL = 25.0

    # Hızlı şarj oturumu nesnesini DC güç, birim fiyat ve sabit hizmet ücretiyle oluşturur.
    def __init__(self, session_id: str, vehicle_id: str, station_name: str,
                 session_date: str, start_level: float, target_level: float,
                 power_kw: float = DEFAULT_POWER_KW,
                 unit_price_tl: float = DEFAULT_UNIT_PRICE_TL,
                 service_fee_tl: float = DEFAULT_SERVICE_FEE_TL,
                 status: str = "planned"):
        super().__init__(
            session_id=session_id,
            vehicle_id=vehicle_id,
            station_name=station_name,
            session_date=session_date,
            start_level=start_level,
            target_level=target_level,
            status=status,
        )
        self.power_kw = power_kw
        self.unit_price_tl = unit_price_tl
        self.service_fee_tl = service_fee_tl

    # DC şarj gücünü (kW) döndürür.
    @property
    def power_kw(self) -> float:
        return self._power_kw

    # DC şarj gücünü geçerli aralıkta (50 - 350 kW) doğrular ve atar.
    @power_kw.setter
    def power_kw(self, value: float):
        if not (50.0 <= value <= 350.0):
            raise ValueError("DC hızlı şarj gücü 50.0 kW ile 350.0 kW arasında olmalıdır.")
        self._power_kw = float(value)

    # kWh başına birim fiyatı (TL) döndürür.
    @property
    def unit_price_tl(self) -> float:
        return self._unit_price_tl

    # Birim fiyatın sıfırdan büyük olduğunu doğrular ve atar.
    @unit_price_tl.setter
    def unit_price_tl(self, value: float):
        if value <= 0:
            raise ValueError("Birim enerji fiyatı sıfırdan büyük olmalıdır.")
        self._unit_price_tl = float(value)

    # Sabit hızlı şarj hizmet ücretini (TL) döndürür.
    @property
    def service_fee_tl(self) -> float:
        return self._service_fee_tl

    # Sabit hizmet ücretinin negatif olmadığını doğrular ve atar.
    @service_fee_tl.setter
    def service_fee_tl(self, value: float):
        if value < 0:
            raise ValueError("Hizmet ücreti negatif olamaz.")
        self._service_fee_tl = float(value)

    # Hızlı şarj için tahmini süreyi dakika cinsinden hesaplar (%80 üstü yavaşlama payı ekler).
    def calculate_estimated_duration(self, battery_capacity_kwh: float = 75.0) -> float:
        energy_kwh = self.calculate_energy_kwh(self.get_charge_delta(), battery_capacity_kwh)
        effective_power = self._power_kw * 0.85
        duration_minutes = (energy_kwh / effective_power) * 60.0
        if self.target_level > 80.0:
            duration_minutes += (self.target_level - 80.0) * 0.8
        return round(duration_minutes, 1)

    # Hızlı şarj oturumunun toplam maliyetini (enerji + hizmet ücreti) TL cinsinden hesaplar.
    def calculate_cost(self, battery_capacity_kwh: float = 75.0) -> float:
        energy_kwh = self.calculate_energy_kwh(self.get_charge_delta(), battery_capacity_kwh)
        total_cost = (energy_kwh * self._unit_price_tl) + self._service_fee_tl
        return round(total_cost, 2)

    # Hızlı şarj oturumunun özet metnini döndürür.
    def __str__(self) -> str:
        return f"{super().__str__()} | Tip: DC Hızlı ({self._power_kw} kW, Hizmet: {self._service_fee_tl} TL)"


    # Güneş enerjisi destekli şarj oturumlarını temsil eden alt sınıf.
class SolarChargingSession(ChargingSessionBase):
    DEFAULT_POWER_KW = 22.0
    DEFAULT_UNIT_PRICE_TL = 4.20
    DEFAULT_SOLAR_RATIO = 0.70

    # Güneş enerjili şarj oturumu nesnesini güç, güneş oranı ve birim fiyatla oluşturur.
    def __init__(self, session_id: str, vehicle_id: str, station_name: str,
                 session_date: str, start_level: float, target_level: float,
                 power_kw: float = DEFAULT_POWER_KW,
                 solar_ratio: float = DEFAULT_SOLAR_RATIO,
                 unit_price_tl: float = DEFAULT_UNIT_PRICE_TL,
                 status: str = "planned"):
        super().__init__(
            session_id=session_id,
            vehicle_id=vehicle_id,
            station_name=station_name,
            session_date=session_date,
            start_level=start_level,
            target_level=target_level,
            status=status,
        )
        self.power_kw = power_kw
        self.solar_ratio = solar_ratio
        self.unit_price_tl = unit_price_tl

    # Güneş destekli şarj gücünü (kW) döndürür.
    @property
    def power_kw(self) -> float:
        return self._power_kw

    # Şarj gücünü geçerli aralıkta (7.4 - 50 kW) doğrular ve atar.
    @power_kw.setter
    def power_kw(self, value: float):
        if not (7.4 <= value <= 50.0):
            raise ValueError("Güneş enerjili şarj gücü 7.4 kW ile 50.0 kW arasında olmalıdır.")
        self._power_kw = float(value)

    # Enerjinin güneşten karşılanma oranını (0.0 - 1.0) döndürür.
    @property
    def solar_ratio(self) -> float:
        return self._solar_ratio

    # Güneş enerjisi oranını 0 ile 1 aralığında doğrular ve atar.
    @solar_ratio.setter
    def solar_ratio(self, value: float):
        if not (0.0 <= value <= 1.0):
            raise ValueError("Güneş enerjisi oranı 0.0 ile 1.0 arasında olmalıdır.")
        self._solar_ratio = float(value)

    # Şebeke/güneş karışık kWh birim fiyatını (TL) döndürür.
    @property
    def unit_price_tl(self) -> float:
        return self._unit_price_tl

    # Birim fiyatın sıfırdan büyük olduğunu doğrular ve atar.
    @unit_price_tl.setter
    def unit_price_tl(self, value: float):
        if value <= 0:
            raise ValueError("Birim enerji fiyatı sıfırdan büyük olmalıdır.")
        self._unit_price_tl = float(value)

    # Güneş enerjili şarj için tahmini süreyi dakika cinsinden hesaplar.
    def calculate_estimated_duration(self, battery_capacity_kwh: float = 75.0) -> float:
        energy_kwh = self.calculate_energy_kwh(self.get_charge_delta(), battery_capacity_kwh)
        efficiency = 0.92 - (0.07 * self._solar_ratio)
        effective_power = self._power_kw * efficiency
        duration_minutes = (energy_kwh / effective_power) * 60.0
        return round(duration_minutes, 1)

    # Güneş katkısına göre indirimli toplam şarj maliyetini TL cinsinden hesaplar.
    def calculate_cost(self, battery_capacity_kwh: float = 75.0) -> float:
        energy_kwh = self.calculate_energy_kwh(self.get_charge_delta(), battery_capacity_kwh)
        discount_factor = 1.0 - (self._solar_ratio * 0.50)
        total_cost = energy_kwh * self._unit_price_tl * discount_factor
        return round(total_cost, 2)

    # Güneş enerjili şarj oturumunun özet metnini döndürür.
    def __str__(self) -> str:
        solar_pct = int(self._solar_ratio * 100)
        return f"{super().__str__()} | Tip: Güneş Enerjili ({self._power_kw} kW, %{solar_pct} Solar)"


    # Şarj oturumlarının iş mantığını, durum geçişlerini ve raporlamasını yöneten servis sınıfı.
class ChargingService:
    # Servisi bir ChargingRepository örneği ile başlatır.
    def __init__(self, repository: ChargingRepository):
        self._repository = repository

    # Yeni bir şarj oturumunu depoya ekleyerek planlar.
    def plan_session(self, session: ChargingSessionBase) -> ChargingSessionBase:
        self._repository.add(session)
        return session

    # Belirtilen ID'ye sahip planlı oturumu başlatır.
    def start_session(self, session_id: str) -> ChargingSessionBase:
        session = self._repository.get_by_id(session_id)
        if session is None:
            raise ValueError(f"'{session_id}' kimlikli oturum bulunamadı.")
        session.start_session()
        return session

    # Devam eden şarj oturumunu tamamlanmış durumuna geçirir.
    def complete_session(self, session_id: str) -> ChargingSessionBase:
        session = self._repository.get_by_id(session_id)
        if session is None:
            raise ValueError(f"'{session_id}' kimlikli oturum bulunamadı.")
        session.complete_session()
        return session

    # Tamamlanmamış bir oturumu iptal eder.
    def cancel_session(self, session_id: str) -> ChargingSessionBase:
        session = self._repository.get_by_id(session_id)
        if session is None:
            raise ValueError(f"'{session_id}' kimlikli oturum bulunamadı.")
        if session.status == "completed":
            raise ValueError("Tamamlanmış bir oturum iptal edilemez.")
        session.status = "cancelled"
        return session

    # Belirli bir araca ait tüm şarj oturumlarını listeler.
    def get_vehicle_sessions(self, vehicle_id: str) -> List[ChargingSessionBase]:
        return self._repository.filter_by_vehicle(vehicle_id)

    # İptal edilmemiş tüm oturumların toplam maliyetini TL cinsinden hesaplar.
    def calculate_total_cost(self, battery_capacity_kwh: float = 75.0) -> float:
        total = sum(
            s.calculate_cost(battery_capacity_kwh)
            for s in self._repository.list_all()
            if s.status != "cancelled"
        )
        return round(total, 2)

    # Depodaki tüm oturumlar için özet istatistik raporu üretir.
    def generate_summary_report(self, battery_capacity_kwh: float = 75.0) -> Dict:
        sessions = self._repository.list_all()
        status_counts = {status: 0 for status in ChargingSessionBase.VALID_STATUSES}
        for s in sessions:
            status_counts[s.status] += 1

        return {
            "total_sessions": len(sessions),
            "status_counts": status_counts,
            "total_cost_tl": self.calculate_total_cost(battery_capacity_kwh),
        }