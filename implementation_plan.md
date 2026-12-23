# TradeSense — Implementation Plan

**Proje:** Hisse Senetleri için Al-Sat Sinyali Üretimi ve Backtest Simülasyon Sistemi  
**Süre:** 6 hafta (MVP)  
**Tarih:** 23.12.2026  
**Hazırlayan:** Yasin Kahraman  
**GitHub Repo:** https://github.com/hayalett02/truncgil-staj

---

## 1. Proje Özeti

TradeSense, seçili hisseler için günlük OHLCV verisini çekip temizleyen, teknik göstergelerle al-sat sinyalleri üreten ve bu sinyalleri geçmiş veri üzerinde backtest ederek buy-and-hold benchmark ile karşılaştıran uçtan uca bir analiz/simülasyon projesidir.

**Bu proje yatırım tavsiyesi üretmez.** Amaç; veri analizi, özellik mühendisliği, strateji simülasyonu ve raporlama becerilerini göstermek.

---

## 2. MVP Kapsamı

### Dahil
- 3–5 hisse (BIST veya ABD; mentor onayı ile netleşir)
- Günlük OHLCV veri, son 5 yıl
- Veri çekme: `yfinance`
- Özellikler: SMA(20/50), RSI(14), günlük getiri, volatilite (ops. MACD)
- Strateji A: SMA Crossover (20/50)
- Strateji B: RSI Mean Reversion (14, 30/70)
- Benchmark: Buy & Hold
- Backtest: long-only, tek pozisyon, sinyal `t` / işlem `t+1`
- İşlem maliyeti senaryosu: %0 ve %0.1 (komisyon/slippage)
- Turnover (işlem devir hızı) analizi ve maliyet etkisi raporu
- Validation / test ayrımı: parametre seçimi validation’da, test tek seferlik final rapor
- Equity curve, drawdown, işlem günlüğü (trade log), basit exact pozisyon muhasebesi
- Metrikler: toplam getiri, CAGR, max drawdown, Sharpe, win rate, işlem sayısı
- Çıktılar: notebook’lar, grafikler, metrik tablosu, README, sunum

### Dahil değil (MVP dışı)
- Gerçek para ile otomatik işlem / canlı trading
- Yatırım tavsiyesi
- Dakikalık/saniyelik veri, HFT
- Türev ürünler / kaldıraç
- Karmaşık deep learning
- Production-grade canlı alarm sistemi

### Opsiyonel (zaman kalırsa)
- Strateji C: Logistic Regression / Random Forest yön tahmini sinyali
- Streamlit mini dashboard
- Basit cron ile günlük rapor üretimi

---

## 3. Başarı Kriterleri

| Kriter | Hedef | Ölçüm |
|---|---|---|
| Uçtan uca pipeline | Veri → sinyal → backtest → rapor çalışır | Tek komutla çalıştırılabilir demo |
| Veri kalitesi | Eksik/tutarsız veri kontrol edilir | Veri kontrol notu + temiz veri seti |
| Strateji sayısı | En az 2 strateji + 1 benchmark | Karşılaştırma tablosu |
| Bias önleme | Look-ahead bias yok | Sinyal `t`, işlem `t+1` kuralı kodda + birim testle doğrulanır |
| Maliyet gerçekçiliği | Komisyon/slippage etkisi ölçülür | %0 ve %0.1 senaryosu + turnover raporu |
| Validation disiplini | Test verisi seçime karışmaz | Parametre seçimi validation’da, test tek seferlik final |
| Gerçekçi backtest | Pozisyon muhasebesi izlenebilir | Equity curve, drawdown, trade log, exact pozisyon takibi |
| Tekrar üretilebilirlik | Başkası repoyu çalıştırabilir | README + requirements + sabit config |

---

## 4. Repo Yapısı

```text
truncgil-staj/
├── README.md
├── requirements.txt
├── implementation_plan.md
├── .gitignore
├── config/
│   └── settings.yaml              # hisseler, tarih aralığı, parametreler
├── data/
│   ├── raw/                       # indirilen ham veri (gitignore)
│   └── processed/                 # temizlenmiş/veri setleri (gitignore)
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_eda_features.ipynb
│   ├── 03_signals_backtest.ipynb
│   └── 04_ml_signal_optional.ipynb
├── src/
│   └── tradesense/
│       ├── __init__.py
│       ├── data_loader.py         # yfinance veri çekme/cache
│       ├── features.py            # SMA, RSI, MACD, volatilite
│       ├── strategies.py          # sinyal kuralları
│       ├── backtest.py            # exact pozisyon muhasebesi + simülasyon
│       ├── metrics.py             # performans metrikleri + turnover
│       └── plots.py               # grafik fonksiyonları
├── reports/
│   ├── figures/
│   └── summary.md
├── tests/
│   ├── test_features.py
│   ├── test_strategies.py
│   └── test_backtest.py           # t/t+1 ve maliyet testleri dahil
└── docs/
    └── TradeSense_Proje_Onerisi.pdf
```

---

## 5. Teknik Kararlar

| Konu | Karar | Gerekçe |
|---|---|---|
| Dil | Python 3.11+ | Veri ekosistemi, hızlı prototipleme |
| Veri kaynağı | `yfinance` | Ücretsiz, hızlı MVP için yeterli |
| Veri işleme | Pandas / NumPy | Standart, okunabilir |
| Görselleştirme | Matplotlib + Plotly | Statik rapor + interaktif inceleme |
| Model (ops.) | scikit-learn (LogReg, RF) | Basit, açıklanabilir baseline |
| Config | YAML | Hisse/tarih/parametre değişimi kolay |
| Test | pytest | Kritik hesapların doğruluğu (özellikle bias/maliyet) |
| Versiyonlama | Git + GitHub | Staj teslimi ve portföy |

**Tasarım prensibi:** Strateji/sinyal mantığı ile backtest motoru ayrılacak. `strategies.py` sinyal üretir, `backtest.py` sinyali alıp simülasyon yapar. Böylece yeni strateji eklemek kolay olur.

---

## 6. Veri ve Özellik Planı

### Ham veri sütunları
- `date`, `ticker`, `open`, `high`, `low`, `close`, `adj_close`, `volume`

### Türetilen özellikler
- `return_1d` = close.pct_change()
- `sma_20`, `sma_50`
- `sma_diff` = sma_20 - sma_50
- `rsi_14`
- `volatility_20` = return_1d.rolling(20).std()
- (ops.) `macd`, `macd_signal`
- (ops. ML) `target_up` = (close.shift(-1) > close).astype(int)

### Veri kalitesi kontrolleri
- Eksik tarih/gün kontrolü
- Null oranı kontrolü
- Yinelenen satır kontrolü
- Sıfır/negatif fiyat kontrolü
- Hisse bazında minimum veri uzunluğu kontrolü

---

## 7. Strateji Kuralları

### Strateji A — SMA Crossover
- **AL:** SMA20, SMA50’yi yukarı keser (golden cross)
- **ÇIK:** SMA20, SMA50’yi aşağı keser (death cross)
- **Parametre:** 20/50 (config’den değiştirilebilir)

### Strateji B — RSI
- **AL:** RSI(14) < 30 (aşırı satım bölgesinden dönüş)
- **ÇIK:** RSI(14) > 70
- **Parametre:** period=14, buy=30, sell=70

### Strateji C (Opsiyonel) — ML Direction
- **Model:** Logistic Regression (baseline)
- **Girdi:** sma_diff, rsi_14, return_1d, volatility_20
- **Hedef:** next-day direction (up/down)
- **Split:** zaman bazlı (validation/test ayrımı aşağıdaki kurallara göre)
- **Sinyal:** predict_proba > eşik ise AL, değilse ÇIK (eşikler config)

---

## 8. Backtest Kuralları

- Zaman dilimi: günlük
- Long-only (short yok)
- Aynı anda hisse başına tek pozisyon
- Sinyal oluşumu: `t` kapanışında
- İşlem uygulama: `t+1` fiyatında (MVP’de bir sonraki günün kapanışı; kural sabit ve dokümante edilir)
- İşlem maliyeti: varsayılan %0, senaryo %0.1 (komisyon + slippage toplamı)
- Başlangıç sermayesi: 100.000 (varsayımsal)
- Benchmark: aynı dönemde buy-and-hold

### Hesaplanacak metrikler
- Total Return (%)
- CAGR (%)
- Max Drawdown (%)
- Sharpe Ratio (basit, günlük getiri üzerinden)
- Win Rate (%)
- Trade Count
- Average Trade Return (%)
- Turnover (toplam işlem hacmi / sermaye) ve maliyet etkisi
- Volatility (opsiyonel)

---

## 9. Model Doğrulama ve Gerçekçilik Kuralları (Zorunlu)

Bu bölüm, projenin güvenilir olması için MVP’de uygulanacak 4 zorunlu kuralı tanımlar.

### 9.1 Look-ahead / Bias Kontrolü
- Sinyal yalnızca `t` anında bilinen veriyle üretilir.
- İşlem `t+1` barında uygulanır (aynı bar’da al-sat yok).
- Tüm indikatörler geçmiş pencere ile hesaplanır; forward-looking kolon kullanılmaz.
- **Doğrulama:** Birim testte “yarının fiyatını bilseydi” senaryosunun mümkün olmadığı kontrol edilir; sinyal/pozisyon shift testi yazılır.

### 9.2 Maliyet Senaryosu ve Turnover Etkisi
- Her strateji iki senaryoda çalıştırılır: **%0** ve **%0.1** komisyon/slippage.
- Turnover hesaplanır (stratejinin ne kadar sık işlem yaptığı).
- Rapor, brüt getiri ile net getiriyi ve maliyetin performansı ne kadar aşındırdığını açıkça gösterir.
- **Doğrulama:** Maliyet arttığında net getirinin artmaması (beklenen davranış) test edilir.

### 9.3 Validation Disiplini
- Veri zaman sırasına göre bölünür: `train` (indikator/ısınma) + `validation` + `test`.
- Strateji parametreleri (SMA pencereleri, RSI eşikleri, ML eşikleri) **yalnızca validation** üzerinde seçilir.
- Test seti seçilmiş tek konfigürasyon için **tek seferlik final rapor** olarak çalıştırılır.
- Test sonuçlarına bakarak parametre değiştirilmez.
- **Doğrulama:** Seçilen konfigürasyon ve seçim gerekçesi `reports/summary.md` içinde kayıt altına alınır.

### 9.4 Daha Gerçekçi Backtest
- Vektörize metriklerin yanında **basit exact pozisyon muhasebesi** uygulanır (nakit, pozisyon adedi, işlem fiyatı).
- Her işlem için trade log tutulur: tarih, sembol, yön (buy/sell), fiyat, adet, komisyon, portföy değeri.
- Equity curve ve drawdown eğrisi üretilir.
- (Opsiyonel) Reinvestment: kâr/zararın sonraki pozisyon büyüklüğüne yansıması.
- **Doğrulama:** Trade log toplam işlem sayısı ile metrikteki işlem sayısı tutarlı olmalıdır.

---

## 10. 6 Haftalık Uygulama Planı

### Hafta 1 — Planlama, Kurulum, Veri Toplama
**Hedef:** Proje iskeleti ve ham veri hazır.

**Görevler:**
- [ ] Proje kapsamını mentor ile netleştir (BIST/ABD, hisse listesi)
- [ ] GitHub repo düzenini kur (https://github.com/hayalett02/truncgil-staj)
- [ ] `requirements.txt` ve `.gitignore` hazırla
- [ ] `config/settings.yaml` oluştur (tickers, dates, params, cost_scenarios, split_dates)
- [ ] `data_loader.py` ile yfinance veri çekme
- [ ] Ham veriyi `data/raw/` altına kaydetme
- [ ] Veri kontrolü: eksik gün, null, sütun tipleri

**Çıktı:** Çalışan veri çekme scripti + ham CSV/Parquet + proje planı.

**Kabul kriteri:** `python -m tradesense.data_loader` (veya notebook) ile 3 hisse için veri indirilebiliyor.

---

### Hafta 2 — Veri Temizleme, EDA, Feature Engineering
**Hedef:** Analize hazır veri seti ve ilk içgörüler.

**Görevler:**
- [ ] Temizleme fonksiyonları (null, duplicate, tarih hizalama)
- [ ] Günlük getiri, kümülatif getiri hesapla
- [ ] SMA(20/50), RSI(14), volatilite(20) hesapla
- [ ] EDA grafikleri: fiyat, getiri dağılımı, volatilite, korelasyon
- [ ] Hisse bazlı özet tablo (ortalama getiri, volatilite, min/max)
- [ ] `02_eda_features.ipynb` düzenle

**Çıktı:** `data/processed/` veri seti + EDA notebook + 5-8 grafik.

**Kabul kriteri:** Feature’lar doğru hesaplanıyor; grafikler rapora konabilir kalitede.

---

### Hafta 3 — Sinyal Üretimi + Bias Kontrolü
**Hedef:** Strateji kuralları kodlanmış, bias önleme testi yazılmış.

**Görevler:**
- [ ] `strategies.py` içinde SMA crossover sinyali
- [ ] `strategies.py` içinde RSI sinyali
- [ ] Sinyal sütunlarını DataFrame’e ekle (`signal`, `position`)
- [ ] Fiyat grafiği üzerinde al/sat noktalarını işaretle
- [ ] Sinyal sayısı ve dağılımını kontrol et
- [ ] **Look-ahead kontrolü:** sinyalin `t+1`e shift edildiğini birim testle doğrula
- [ ] Basit birim test: bilinen küçük veri ile sinyal doğrulama

**Çıktı:** Sinyal üreten modül + bias testi + görseller.

**Kabul kriteri:** Her strateji için sinyal üretiliyor; t/t+1 kuralı testle kanıtlanıyor.

---

### Hafta 4 — Backtest Motoru, Maliyet ve Metrikler
**Hedef:** Çalışan backtest MVP + maliyet/turnover analizi.

**Görevler:**
- [ ] `backtest.py`: exact pozisyon muhasebesi (nakit, adet, işlem fiyatı)
- [ ] İşlem günlüğü (trade log) üretimi
- [ ] Portföy değer eğrisi (equity curve) ve drawdown hesaplama
- [ ] Buy-and-hold benchmark hesaplama
- [ ] `metrics.py`: return, CAGR, max drawdown, Sharpe, win rate, trade count, turnover
- [ ] Komisyon/slippage senaryoları: %0 ve %0.1
- [ ] Hisse x strateji x maliyet senaryosu karşılaştırma tablosu
- [ ] Look-ahead bias kontrolü (sinyal shift testi) ve maliyet testi

**Çıktı:** Backtest notebook + trade log + metrik tablosu (CSV) + equity curve/drawdown grafikleri.

**Kabul kriteri:** 2 strateji + benchmark için metrik tablosu oluşuyor; %0 ve %0.1 maliyet farkı raporlanıyor.

---

### Hafta 5 — Validation Disiplini, İyileştirme, Raporlama
**Hedef:** Parametre seçimi validation’da yapılır; test tek seferlik raporlanır.

**Görevler:**
- [ ] Zaman bazlı bölme: train/validation/test tarihlerini config’e sabitle
- [ ] Parametre taraması (SMA/RSI eşikleri) **sadece validation** üzerinde
- [ ] Seçilen konfigürasyonu kaydet (config + summary notu)
- [ ] Test setinde tek seferlik final backtest çalıştır
- [ ] Hisse bazlı sonuçları karşılaştır (hangi strateji nerede iyi?)
- [ ] Turnover ve komisyon etkisini raporla
- [ ] `reports/summary.md` yaz (bulgular, yorum, sınırlılıklar)
- [ ] Grafikleri `reports/figures/` altına kaydet
- [ ] (Ops.) `04_ml_signal_optional.ipynb`: Logistic Regression baseline
- [ ] (Ops.) Streamlit mini dashboard

**Çıktı:** Validation seçim kaydı + final test raporu + özet rapor.

**Kabul kriteri:** Test sonucu parametre seçimi sonrası değiştirilmeden raporlanıyor.

---

### Hafta 6 — Sunum ve Teslim
**Hedef:** Staj sunumu ve teslim paketi hazır.

**Görevler:**
- [ ] README’yi tamamla (kurulum, çalıştırma, örnek çıktı)
- [ ] Notebook çıktılarını temizle/kontrol et
- [ ] Sunum slaytlarını hazırla (8–12 slayt)
- [ ] Demo akışı prova et (5–10 dk)
- [ ] Sınırlılıklar ve “sonraki adımlar” bölümünü net yaz
- [ ] Final repo kontrolü (gereksiz dosya yok, .gitignore doğru)
- [ ] Teslim: repo linki + PDF rapor + sunum

**Çıktı:** Final sunum + çalıştırılabilir repo + proje özeti.

**Kabul kriteri:** Demo sırasında pipeline çalışıyor; soru-cevap için metrikler açıklanabiliyor.

---

## 11. Sprint Takibi (Önerilen)

- **Araç:** GitHub Issues + GitHub Projects (Backlog / In Progress / Review / Done)
- **Çalışma düzeni:**
  - Haftalık hedef = 1 milestone
  - Günlük kısa not: ne yaptım, ne yapacağım, engel
  - Her iş için küçük commit
- **Önerilen branch akışı:** `main` + `feature/...` dalları
- **Commit örnekleri:**
  - `feat(data): add yfinance loader`
  - `feat(features): add sma and rsi indicators`
  - `feat(backtest): add exact position accounting and trade log`
  - `test(backtest): verify t+1 execution and cost scenarios`
  - `docs: add weekly summary`

---

## 12. Riskler ve Önlemler

| Risk | Etki | Önlem |
|---|---|---|
| Kapsam büyümesi | Teslim gecikir | MVP kilidi: 3 hisse + 2 strateji |
| Veri kalitesi | Yanlış analiz | Veri kontrol checklist’i (Hafta 1-2) |
| Look-ahead bias | Yanıltıcı performans | `t+1` işlem kuralı + birim test |
| Overfitting (parametre/ML) | Testte kötü performans | Validation’da seç, test’i tek sefer raporla; basit model |
| Maliyet/turnover göz ardı | Gerçekte çalışmayan strateji | %0/%0.1 senaryosu + turnover raporu zorunlu |
| yfinance erişim sorunu | Veri çekilemez | CSV cache, alternatif kaynak |
| Zaman yetmemesi | Eksik teslim | ML/dashboard’u kes, çekirdeği koru |
| Strateji sonuçları kötü görünür | Sunum zorlaşır | “Kötü sonuç da bulgudur” — nedenini analiz et |

---

## 13. Teslim Kontrol Listesi

- [ ] `README.md` (proje açıklaması, kurulum, çalıştırma)
- [ ] `requirements.txt`
- [ ] `implementation_plan.md`
- [ ] Veri çekme kodu
- [ ] EDA notebook
- [ ] Sinyal/backtest notebook veya script
- [ ] Metrik tablosu (CSV)
- [ ] Trade log (işlem günlüğü)
- [ ] Grafikler (equity curve, drawdown, sinyal grafiği)
- [ ] Özet rapor (`reports/summary.md`) — validation seçimi + final test sonuçları
- [ ] Sunum dosyası (PDF/PPT)
- [ ] (Ops.) Streamlit dashboard

---

## 14. Sonraki Adım (Bu Hafta)

1. Mentor ile kapsam onayı al (BIST/ABD, hisse sayısı).
2. GitHub reposunu düzenle (`https://github.com/hayalett02/truncgil-staj`).
3. Bu planı `implementation_plan.md` olarak repoya koy.
4. İlk veri çekme notebook’unu çalıştır.
5. Hafta 1 çıktısını kısa demo olarak göster.