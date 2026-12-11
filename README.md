# Elektrikli Araç Filo Yönetim Sistemi

Hitit Üniversitesi Bilgisayar Mühendisliği Bölümü NYP dönem projesi.

## Ekip ve Modüller

Ekip: 29 - TRİNİTY

- Talha Efe May: Modül 1 - Araç Yönetimi (`app/modules/module_1`)
- Muhammet Emin Gürbüz: Modül 2 - Şarj Yönetimi (`app/modules/module_2`)
- Abdul Hamit Aygüneş: Modül 3 - Sefer Yönetimi (`app/modules/module_3`)

## Gereksinimler

Python 3.10 veya üstü. Harici kütüphane yok, sadece Python'un kendi kütüphaneleri kullanıldı.

## Nasıl Çalıştırılır

Komutlar projenin ana klasöründen çalıştırılır.

Ana program (entegrasyon):
```bash
python main.py
```

Modül demoları:
```bash
python -m app.modules.module_1.demo
python -m app.modules.module_2.demo
python -m app.modules.module_3.demo
```

Testler:
```bash
python -m unittest app/modules/module_1/test.py -v
python -m unittest discover -s app/modules/module_3/tests -v
```

## Kim Neyi Yazdı

- **Talha Efe May (module_1):** `base.py` (`VehicleBase`), `implementations.py` (`ElectricCar`, `ElectricVan`, `ElectricMinibus`, `ElectricTruck`, `ElectricScooter`, `VehicleService`), `repository.py` (`VehicleRepository`), `demo.py`, `test.py` ve `main.py` araç ekleme/durum kısmı.
- **Muhammet Emin Gürbüz (module_2):** `base.py` (`ChargingSessionBase`), `implementations.py` (`SlowChargingSession`, `FastChargingSession`, `SolarChargingSession`, `ChargingService`), `repository.py` (`ChargingRepository`), `demo.py` ve `main.py` şarj kısmı.
- **Abdul Hamit Aygüneş (module_3):** `base.py` (`TripBase`), `implementations.py` (`DeliveryTrip`, `PassengerTrip`, `ServiceTrip`), `exceptions.py`, `validators.py` (`TripValidator`), `repository.py` (`TripRepository`), `storage.py` (`TripStorage`), `service.py` (`TripService`), `analytics.py` (`TripAnalytics`), `demo.py`, `tests/test_module_3.py` ve `main.py` sefer kısmı.