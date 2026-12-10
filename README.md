# Elektrikli Araç Filo Yönetim Sistemi (EV Fleet Management System)

Hitit Üniversitesi Bilgisayar Mühendisliği Bölümü Nesne Yönelimli Programlama dersi dönem projesi.

## Ekip Bilgileri

- **Ekip No / Adı:** 29 - TRİNİTY
- **Muhammet Emin Gürbüz** — Modül 1: Araç Yönetim Modülü (`app/modules/module_1`)
- **Talha Efe May** — Modül 2: Şarj Yönetim Modülü (`app/modules/module_2`)
- **Abdul Hamit Aygüneş** — Modül 3: Sefer Yönetim Modülü (`app/modules/module_3`)

## Bağımlılıklar

- Python 3.10 ve üzeri
- Ek üçüncü parti kütüphane gerekmemektedir; yalnızca Python standart kütüphanesi (`abc`, `unittest`, `json`, `csv`, `os`, `tempfile`) kullanılmıştır.

## Çalıştırma

Tüm komutlar projenin ana dizininden çalıştırılır.

### Ana Entegrasyon Senaryosu
```bash
python main.py
```

### Modül Demoları
```bash
python -m app.modules.module_1.demo
python -m app.modules.module_2.demo
python -m app.modules.module_3.demo
```

### Testler
```bash
python -m unittest app/modules/module_1/test.py -v
python -m unittest discover -s app/modules/module_3/tests -v
```

## Üyelerin Yazdığı Bölümler
- **Muhammet Emin Gürbüz (module_1):** `app/modules/module_2/` altındaki `base.py` (`ChargingSessionBase`), `implementations.py` (`SlowChargingSession`, `FastChargingSession`, `SolarChargingSession`, `ChargingService`), `repository.py` (`ChargingRepository`), `demo.py`; `main.py` içinde 4. adım (şarj oturumu planlama ve tamamlama).

- **Talha Efe May (module_2):** `app/modules/module_1/` altındaki `base.py` (`VehicleBase`), `implementations.py` (`ElectricCar`, `ElectricVan`, `ElectricMinibus`, `ElectricTruck`, `ElectricScooter`, `VehicleService`), `repository.py` (`VehicleRepository`), `demo.py`, `test.py`; `main.py` içinde 1. adım (araç kaydı ve durum güncelleme).

- **Abdul Hamit Aygüneş (module_3):** `app/modules/module_3/` altındaki `base.py` (`TripBase`), `implementations.py` (`DeliveryTrip`, `PassengerTrip`, `ServiceTrip`), `exceptions.py`, `validators.py` (`TripValidator`), `repository.py` (`TripRepository`), `storage.py` (`TripStorage`), `service.py` (`TripService`), `analytics.py` (`TripAnalytics`), `demo.py`, `tests/test_module_3.py`; `main.py` içinde 2. ve 3. adımlar (sefer oluşturma, başlatma, tamamlama ve batarya tüketimi entegrasyonu).