from abc import ABC, abstractmethod
from datetime import datetime


# Elektrikli araç şarj oturumlarının temel soyut sınıfını tanımlar.
class ChargingSessionBase(ABC):
    VALID_STATUSES = ("planned", "charging", "completed", "cancelled")
    total_created_sessions = 0

    # Şarj oturumu nesnesini başlangıç değerleri ve doğrulamalarla oluşturur.
    def __init__(self, session_id: str, vehicle_id: str, station_name: str,
                 session_date: str, start_level: float, target_level: float,
                 status: str = "planned"):
        self.session_id = session_id
        self.vehicle_id = vehicle_id
        self.station_name = station_name
        self.session_date = session_date
        self.start_level = start_level
        self.target_level = target_level
        self.status = status
        ChargingSessionBase.total_created_sessions += 1

    # Oturum kimliğini döndürür.
    @property
    def session_id(self) -> str:
        return self._session_id

    # Oturum kimliğini boş olmayacak şekilde doğrular ve atar.
    @session_id.setter
    def session_id(self, value: str):
        if not value or not isinstance(value, str):
            raise ValueError("Oturum ID geçerli ve boş olmayan bir metin olmalıdır.")
        self._session_id = value.strip()

    # Araç kimliğini döndürür.
    @property
    def vehicle_id(self) -> str:
        return self._vehicle_id

    # Araç kimliğini doğrular ve atar.
    @vehicle_id.setter
    def vehicle_id(self, value: str):
        if not value or not isinstance(value, str):
            raise ValueError("Araç ID geçerli ve boş olmayan bir metin olmalıdır.")
        self._vehicle_id = value.strip()

    # İstasyon adını döndürür.
    @property
    def station_name(self) -> str:
        return self._station_name

    # İstasyon adını doğrular ve atar.
    @station_name.setter
    def station_name(self, value: str):
        if not value or not isinstance(value, str):
            raise ValueError("İstasyon adı boş bırakılamaz.")
        self._station_name = value.strip()

    # Oturum tarihini döndürür.
    @property
    def session_date(self) -> str:
        return self._session_date

    # Oturum tarihini YYYY-AA-GG formatında doğrular ve atar.
    @session_date.setter
    def session_date(self, value: str):
        if not self.is_valid_date(value):
            raise ValueError("Tarih YYYY-AA-GG formatında olmalıdır (Örn: 2026-12-01).")
        self._session_date = value

    # Başlangıç batarya yüzdesini döndürür.
    @property
    def start_level(self) -> float:
        return self._start_level

    # Başlangıç batarya yüzdesini 0-100 aralığında doğrular ve atar.
    @start_level.setter
    def start_level(self, value: float):
        if not (0 <= value <= 100):
            raise ValueError("Başlangıç batarya seviyesi 0 ile 100 arasında olmalıdır.")
        self._start_level = float(value)

    # Hedef batarya yüzdesini döndürür.
    @property
    def target_level(self) -> float:
        return self._target_level

    # Hedef batarya yüzdesini 0-100 aralığında ve başlangıçtan büyük olacak şekilde atar.
    @target_level.setter
    def target_level(self, value: float):
        if not (0 <= value <= 100):
            raise ValueError("Hedef batarya seviyesi 0 ile 100 arasında olmalıdır.")
        if value <= self._start_level:
            raise ValueError("Hedef batarya seviyesi başlangıç seviyesinden yüksek olmalıdır.")
        self._target_level = float(value)

    # Oturum durumunu döndürür.
    @property
    def status(self) -> str:
        return self._status

    # Oturum durumunu geçerli durum listesinden doğrular ve atar.
    @status.setter
    def status(self, value: str):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz oturum durumu: {value}. Geçerli değerler: {self.VALID_STATUSES}")
        self._status = value

    # Doldurulacak batarya yüzdesi farkını hesaplar.
    def get_charge_delta(self) -> float:
        return self._target_level - self._start_level

    # Oturumu başlatılmış (charging) durumuna geçirir.
    def start_session(self):
        if self._status != "planned":
            raise ValueError("Yalnızca 'planned' durumundaki oturumlar başlatılabilir.")
        self.status = "charging"

    # Oturumu tamamlanmış (completed) durumuna geçirir.
    def complete_session(self):
        if self._status != "charging":
            raise ValueError("Yalnızca 'charging' durumundaki oturumlar tamamlanabilir.")
        self.status = "completed"

    # Sistemde oluşturulan toplam oturum sayısını döndürür.
    @classmethod
    def get_total_sessions(cls) -> int:
        return cls.total_created_sessions

    # Sınıfın desteklediği geçerli oturum durumlarını döndürür.
    @classmethod
    def get_supported_statuses(cls) -> tuple:
        return cls.VALID_STATUSES

    # Verilen tarih metninin YYYY-AA-GG formatına uygunluğunu kontrol eder.
    @staticmethod
    def is_valid_date(date_text: str) -> bool:
        try:
            datetime.strptime(date_text, "%Y-%m-%d")
            return True
        except (ValueError, TypeError):
            return False

    # Kilowatt-saat cinsinden gereken enerji miktarını hesaplar.
    @staticmethod
    def calculate_energy_kwh(delta_percent: float, battery_capacity_kwh: float = 75.0) -> float:
        if battery_capacity_kwh <= 0:
            raise ValueError("Batarya kapasitesi sıfırdan büyük olmalıdır.")
        return round((delta_percent / 100.0) * battery_capacity_kwh, 2)

    # Alt sınıflarda tahmini şarj süresini dakika cinsinden hesaplayan soyut metot.
    @abstractmethod
    def calculate_estimated_duration(self, battery_capacity_kwh: float = 75.0) -> float:
        pass

    # Alt sınıflarda şarj oturumu maliyetini TL cinsinden hesaplayan soyut metot.
    @abstractmethod
    def calculate_cost(self, battery_capacity_kwh: float = 75.0) -> float:
        pass

    # Oturum nesnesinin okunabilir özet metnini döndürür.
    def __str__(self) -> str:
        return (f"[{self.session_id}] Araç: {self.vehicle_id} | İstasyon: {self.station_name} | "
                f"%{self.start_level} -> %{self.target_level} | Durum: {self.status}")