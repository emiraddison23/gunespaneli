# İki Panel Voltaj Ölçüm Sistemi

Arduino Mega kullanarak iki güneş panelinden voltaj okuma ve Python ile gerçek zamanlı grafik görselleştirme sistemi.

## 📋 Özellikler

- **İki Ayrı Panel Ölçümü**: A0 ve A1 analog pinlerinden eş zamanlı voltaj okuma
- **Gerçek Zamanlı Grafikler**: Her panel için ayrı grafik ile voltaj değişimini izleme
- **Otomatik Ölçekleme**: Grafikler veriye göre otomatik ölçeklenir
- **Basit Arayüz**: Kullanıcı dostu Python GUI arayüzü
- **Sistem Logu**: Tüm ölçümler ve işlemler loglanır

## 🔌 Donanım Gereksinimleri

- **Arduino Mega 2560** (veya uyumlu Arduino)
- **İki Voltaj Sensörü** (0-25V arası ölçüm yapabilen)
- **USB Kablosu**
- **Arduino IDE**

## 📦 Yazılım Gereksinimleri

- **Python 3.7+**
- **Arduino IDE**

### Python Kütüphaneleri

```bash
pip install -r requirements.txt
```

Gerekli kütüphaneler:
- `pyserial` - Seri port iletişimi
- `tkinter` - GUI arayüzü (genellikle Python ile birlikte gelir)
- `matplotlib` - Grafik çizimi
- `numpy` - Sayısal hesaplamalar

## 🚀 Kurulum

### 1. Arduino Kodunu Yükleme

1. `arduino_dual_panel.ino` dosyasını Arduino IDE'de açın
2. Arduino Mega'nızı bilgisayara USB ile bağlayın
3. Arduino IDE'de:
   - **Araçlar > Kart** menüsünden "Arduino Mega 2560" seçin
   - **Araçlar > Port** menüsünden Arduino'nuzun bağlı olduğu portu seçin
4. **Yükle** butonuna tıklayarak kodu Arduino'ya yükleyin

### 2. Bağlantılar

```
Panel 1 Voltaj Sensörü:
- VCC → 5V (Arduino)
- GND → GND (Arduino)
- OUT → A0 (Arduino)

Panel 2 Voltaj Sensörü:
- VCC → 5V (Arduino)
- GND → GND (Arduino)
- OUT → A1 (Arduino)
```

**Not**: Voltaj sensörleriniz 0-25V arası ölçüm yapıyorsa, çıkış voltajı 0-5V arası olacaktır. Arduino'nun analog pinleri 0-5V arası voltajları okur.

### 3. Python Arayüzünü Çalıştırma

```bash
python dual_panel_voltmeter_ui.py
```

## 📖 Kullanım

### 1. Bağlantı Kurma

1. Python arayüzünü çalıştırın
2. **"Portları Yenile"** butonuna tıklayın
3. Arduino'nuzun bağlı olduğu portu seçin (örn: COM3, COM4)
4. Baud rate'i kontrol edin (varsayılan: 9600)
5. **"Bağlan"** butonuna tıklayın
6. Bağlantı durumu yeşil "Bağlı" olarak görünecektir

### 2. Ölçüm Yapma

1. **"Ölçümü Başlat"** butonuna tıklayın
2. Arduino'dan gelen veriler otomatik olarak işlenecek
3. Her iki panelin voltaj değerleri:
   - Sol panelde **Son Değerler** bölümünde gösterilir
   - Sağ panelde **iki ayrı grafikte** görselleştirilir
4. Grafikler gerçek zamanlı olarak güncellenir
5. **"Durdur"** butonu ile ölçümü durdurabilirsiniz

### 3. Veri Formatı

Arduino'dan gelen veri formatı:
```
Panel 1 Voltaj: 12.34 V
Panel 2 Voltaj: 11.89 V
--------------------
```

## 🎨 Arayüz Özellikleri

### Sol Panel (Kontrol)
- **Bağlantı Kontrolü**: Port seçimi ve bağlantı durumu
- **Ölçüm Kontrolü**: Başlat/Durdur butonları
- **Son Değerler**: Her iki panelin anlık voltaj değerleri

### Sağ Panel (Grafikler)
- **Panel 1 Grafiği**: Mavi renkli voltaj grafiği
- **Panel 2 Grafiği**: Yeşil renkli voltaj grafiği
- **Sistem Logu**: Tüm işlemlerin kaydı

## ⚙️ Ayarlar

### Arduino Kodunda Ayarlama

`arduino_dual_panel.ino` dosyasında:

```cpp
const float Vref = 5.0;    // Referans voltaj (Arduino 5V)
const int ADCmax = 1023;   // ADC maksimum değeri (10-bit)
const float scale = 1;     // Sensör ölçeği (0-25V => 0-5V için 1)
```

**Sensör ölçeği ayarlama:**
- Eğer sensörünüz 0-30V ölçüyorsa ve 0-5V çıkış veriyorsa: `scale = 6` (30/5)
- Eğer sensörünüz 0-25V ölçüyorsa ve 0-5V çıkış veriyorsa: `scale = 5` (25/5)
- Eğer direkt 0-5V ölçüyorsanız: `scale = 1`

**Ölçüm hızı:**
```cpp
delay(1000);  // 1 saniye (1000ms) - İstediğiniz değere değiştirebilirsiniz
```

### Python Arayüzünde Ayarlama

`dual_panel_voltmeter_ui.py` dosyasında:

```python
self.max_data_points = 200  # Grafikte gösterilecek maksimum veri sayısı
```

## 🔧 Sorun Giderme

### Bağlantı Sorunları

**Problem**: "Bağlantı Yok" görünüyor
- Arduino'nun USB kablosu ile bağlı olduğundan emin olun
- Doğru portu seçtiğinizden emin olun
- Arduino IDE'de Serial Monitor'u kapatın (Python arayüzü portu kullanıyor olabilir)
- Arduino'yu çıkarıp tekrar takın

**Problem**: "Bağlantı Hatası" mesajı
- Port seçildiğinden emin olun
- Baud rate'in 9600 olduğunu kontrol edin
- Başka bir programın portu kullanmadığından emin olun

### Veri Okuma Sorunları

**Problem**: Grafikler güncellenmiyor
- Arduino kodunun yüklendiğinden emin olun
- Serial Monitor'da veri gelip gelmediğini kontrol edin
- Python arayüzündeki log bölümüne bakın
- Sensör bağlantılarını kontrol edin

**Problem**: Yanlış voltaj değerleri
- Sensör ölçeğini (`scale`) kontrol edin
- Referans voltajını (`Vref`) kontrol edin
- Sensör bağlantılarını kontrol edin

### Performans Sorunları

**Problem**: Arayüz yavaş çalışıyor
- Grafikte gösterilen veri sayısını azaltın (`max_data_points`)
- Arduino'daki `delay` değerini artırın
- Bilgisayar kaynaklarını kontrol edin

## 📊 Teknik Detaylar

### Voltaj Hesaplama

```
Voltaj = (ADC_Değeri / 1023) × Referans_Voltajı × Ölçek
```

### ADC Özellikleri

- **Çözünürlük**: 10-bit (0-1023)
- **Referans Voltaj**: 5V (varsayılan)
- **Minimum Çözünürlük**: ~4.88mV

### Veri Akışı

1. Arduino analog pinlerden (A0, A1) voltaj okur
2. ADC değerlerini voltaja çevirir
3. Serial port üzerinden Python'a gönderir
4. Python veriyi parse eder ve grafiklere ekler

## 📝 Dosya Yapısı

```
ardunio porje/
├── arduino_dual_panel.ino          # Arduino kodu
├── dual_panel_voltmeter_ui.py      # Python GUI arayüzü
├── requirements.txt                 # Python bağımlılıkları
└── README.md                        # Bu dosya
```

## 🔄 Güncellemeler

### v1.0 (İlk Sürüm)
- İki panel voltaj okuma
- Gerçek zamanlı grafik görselleştirme
- Basit GUI arayüzü

## 📞 Destek

Sorun yaşarsanız:
1. Sistem logunu kontrol edin
2. Arduino Serial Monitor'da veri gelip gelmediğini kontrol edin
3. Bağlantıları tekrar kontrol edin

## 📄 Lisans

Bu proje açık kaynak kodludur. Özgürce kullanabilir ve geliştirebilirsiniz.

---

**Not**: Bu sistem iki güneş panelinin voltaj değerlerini izlemek için tasarlanmıştır. Güvenlik için yüksek voltajlı sistemlerde dikkatli olun.

