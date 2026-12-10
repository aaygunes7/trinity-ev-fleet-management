# Module 3 - Sefer Yönetimi

Elektrikli araç filosu projesi için hazırlanan sefer yönetim modülü. Sefer oluşturma, durum takibi, JSON/CSV kaydetme ve temel raporlama işlemlerini yapar.

## Dosyalar

- `base.py`: `TripBase` soyut sınıfı ve temel özellikler.
- `implementations.py`: `DeliveryTrip`, `PassengerTrip` ve `ServiceTrip` sınıfları.
- `exceptions.py`: Modül için özel hata sınıfları.
- `validators.py`: ID, tarih, mesafe ve batarya kontrolleri.
- `repository.py`: Seferleri saklama, silme ve filtreleme.
- `storage.py`: Seferleri JSON dosyasına kaydetme/okuma ve CSV alma.
- `service.py`: Sefer başlatma, tamamlama, iptal etme, çakışma kontrolü ve işlem geçmişi.
- `analytics.py`: Toplam mesafe, batarya tüketimi ve maliyet hesapları.
- `demo.py`: Terminalden denemek için basit menü.

## Çalıştırma

Demo menüsü için:
```bash
python -m app.modules.module_3.demo
```

Testleri çalıştırmak için:
```bash
python -m unittest discover -s app/modules/module_3/tests -v
```