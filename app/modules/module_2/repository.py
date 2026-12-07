from typing import List, Optional
from .base import ChargingSessionBase


# Şarj oturumlarını bellekte saklayan, sorgulayan ve yöneten depo (repository) sınıfı.
class ChargingRepository:
    # Boş oturum deposunu başlatır.
    def __init__(self):
        self._sessions: dict[str, ChargingSessionBase] = {}

    # Yeni bir şarj oturumunu depoya ekler; aynı ID varsa hata fırlatır.
    def add(self, session: ChargingSessionBase) -> None:
        if not isinstance(session, ChargingSessionBase):
            raise TypeError("Depoya yalnızca ChargingSessionBase türevi nesneler eklenebilir.")
        if session.session_id in self._sessions:
            raise ValueError(f"'{session.session_id}' kimlikli oturum zaten kayıtlı.")
        self._sessions[session.session_id] = session

    # Verilen oturum kimliğine sahip kaydı döndürür; bulunamazsa None döner.
    def get_by_id(self, session_id: str) -> Optional[ChargingSessionBase]:
        return self._sessions.get(session_id)

    # Verilen oturum kimliğine sahip kaydı depodan siler; silindiyse True döner.
    def remove(self, session_id: str) -> bool:
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    # Depodaki tüm şarj oturumlarını liste olarak döndürür.
    def list_all(self) -> List[ChargingSessionBase]:
        return list(self._sessions.values())

    # Belirli bir araca ait tüm şarj oturumlarını filtreler.
    def filter_by_vehicle(self, vehicle_id: str) -> List[ChargingSessionBase]:
        return [s for s in self._sessions.values() if s.vehicle_id == vehicle_id]

    # Belirli bir duruma (planned, charging, completed, cancelled) sahip oturumları filtreler.
    def filter_by_status(self, status: str) -> List[ChargingSessionBase]:
        if status not in ChargingSessionBase.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum filtresi: {status}")
        return [s for s in self._sessions.values() if s.status == status]

    # Belirli bir istasyondaki oturumları filtreler.
    def filter_by_station(self, station_name: str) -> List[ChargingSessionBase]:
        return [s for s in self._sessions.values() if s.station_name.lower() == station_name.lower()]

    # Depodaki toplam oturum sayısını döndürür.
    def count(self) -> int:
        return len(self._sessions)