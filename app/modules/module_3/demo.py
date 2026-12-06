from app.modules.module_3.analytics import TripAnalytics
from app.modules.module_3.exceptions import TripError
from app.modules.module_3.service import TripService


# Örnek sefer verilerini sisteme tek seferde yükler
def load_sample_trips(service):
    samples = [
        {
            "trip_id": "TRP101",
            "vehicle_id": "EV01",
            "driver_name": "Ahmet Yılmaz",
            "distance_km": 42.5,
            "trip_date": "2026-12-06",
            "trip_type": "delivery",
            "extra_value": 12,
        },
        {
            "trip_id": "TRP102",
            "vehicle_id": "EV02",
            "driver_name": "Ayşe Demir",
            "distance_km": 28.0,
            "trip_date": "2026-12-06",
            "trip_type": "passenger",
            "extra_value": 4,
        },
        {
            "trip_id": "TRP103",
            "vehicle_id": "EV03",
            "driver_name": "Mehmet Kaya",
            "distance_km": 65.0,
            "trip_date": "2026-12-07",
            "trip_type": "service",
            "extra_value": "İlkadım-Atakum",
        },
    ]
    result = service.bulk_create_trips(samples)
    print(f"{len(result['created'])} örnek sefer yüklendi, {len(result['failed'])} kayıt atlandı.")


# Tek bir seferin özet bilgisini ekrana yazdırır
def print_trip(trip):
    data = trip.to_dict()
    kwh = trip.calculate_battery_consumption()
    print(
        f"[{trip.trip_id}] Tür: {data.get('trip_type')} | Araç: {trip.vehicle_id} | "
        f"Sürücü: {trip.driver_name} | Mesafe: {trip.distance_km} km | "
        f"Tarih: {trip.trip_date} | Durum: {trip.status} | Batarya: {kwh} kWh"
    )


# Kullanıcıdan bilgi alarak yeni sefer oluşturur
def handle_create_trip(service):
    trip_id = input("Sefer ID (örn. TRP201): ").strip()
    vehicle_id = input("Araç ID (örn. EV01): ").strip()
    driver_name = input("Sürücü Adı: ").strip()
    distance_km = float(input("Mesafe (km): ").strip())
    trip_date = input("Tarih (YYYY-AA-GG): ").strip()
    trip_type = input("Sefer Türü (delivery / passenger / service): ").strip().lower()

    if trip_type == "delivery":
        extra_value = int(input("Teslimat Sayısı: ").strip())
    elif trip_type == "passenger":
        extra_value = int(input("Yolcu Sayısı: ").strip())
    else:
        extra_value = input("Hizmet Bölgesi: ").strip()

    trip = service.create_trip(
        trip_id=trip_id,
        vehicle_id=vehicle_id,
        driver_name=driver_name,
        distance_km=distance_km,
        trip_date=trip_date,
        trip_type=trip_type,
        extra_value=extra_value,
    )
    print("Sefer başarıyla oluşturuldu:")
    print_trip(trip)


# Tüm seferleri listeler
def handle_list_trips(service):
    trips = service.list_trips()
    if not trips:
        print("Kayıtlı sefer bulunamadı.")
        return
    print(f"\n--- Toplam {len(trips)} Sefer ---")
    for trip in trips:
        print_trip(trip)


# Sefer durumunu başlatma, tamamlama veya iptal olarak günceller
def handle_status_change(service):
    trip_id = input("İşlem yapılacak Sefer ID: ").strip()
    action = input("İşlem (start / complete / cancel): ").strip().lower()

    if action == "start":
        trip = service.start_trip(trip_id)
    elif action == "complete":
        trip = service.complete_trip(trip_id)
    elif action == "cancel":
        trip = service.cancel_trip(trip_id)
    else:
        print("Geçersiz işlem seçimi.")
        return
    print(f"Sefer güncellendi -> Yeni durum: {trip.status}")


# Analiz ve maliyet raporunu ekrana yazdırır
def handle_show_report(analytics):
    report = analytics.generate_full_report()
    print("\n--- Filo Sefer Özeti ---")
    print(f"Toplam Sefer        : {report['total_trips']}")
    print(f"Toplam Mesafe       : {report['total_distance_km']} km")
    print(f"Ortalama Mesafe     : {report['average_distance_km']} km")
    print(f"Toplam Batarya      : {report['total_battery_kwh']} kWh")
    print(f"Tahmini Enerji Mal. : {report['estimated_energy_cost']} TL")
    print(f"En Aktif Araç       : {report['most_active_vehicle']}")
    print(f"En Çok KM Sürücü    : {report['top_driver_by_distance']}")
    print(f"Durum Dağılımı      : {report['status_distribution']}")
    print(f"Tür Dağılımı        : {report['type_distribution']}")


# İnteraktif konsol menüsünü çalıştırır
def run_demo():
    service = TripService()
    analytics = TripAnalytics(service.repository)

    while True:
        print("\n=== MODULE 3: SEFER YÖNETİMİ MENÜSÜ ===")
        print("1. Örnek Seferleri Yükle")
        print("2. Yeni Sefer Oluştur")
        print("3. Tüm Seferleri Listele")
        print("4. Sefer Durumu Değiştir (Başlat / Tamamla / İptal)")
        print("5. İstatistik ve Maliyet Raporu Göster")
        print("6. JSON Kaydet")
        print("7. JSON'dan Yükle")
        print("8. CSV Raporu Dışa Aktar")
        print("0. Çıkış")

        choice = input("Seçiminiz: ").strip()
        try:
            if choice == "1":
                load_sample_trips(service)
            elif choice == "2":
                handle_create_trip(service)
            elif choice == "3":
                handle_list_trips(service)
            elif choice == "4":
                handle_status_change(service)
            elif choice == "5":
                handle_show_report(analytics)
            elif choice == "6":
                count = service.save_all()
                print(f"{count} sefer JSON dosyasına kaydedildi.")
            elif choice == "7":
                count = service.load_all()
                print(f"{count} yeni sefer JSON dosyasından yüklendi.")
            elif choice == "8":
                count = service.export_trips_csv()
                print(f"{count} sefer CSV dosyasına aktarıldı.")
            elif choice == "0":
                print("Programdan çıkılıyor.")
                break
            else:
                print("Geçersiz seçim, tekrar deneyin.")
        except (TripError, ValueError) as err:
            print(f"Hata: {err}")


if __name__ == "__main__":
    run_demo()
