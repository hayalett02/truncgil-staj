# TradeSense

Seçili hisse senetleri için günlük OHLCV verisi çeken, teknik göstergelerle al-sat sinyalleri üreten ve bu sinyalleri geçmiş veri üzerinde backtest ederek buy-and-hold ile karşılaştıran staj projesi.

> **Uyarı:** Bu proje yatırım tavsiyesi üretmez; veri analizi, özellik mühendisliği ve strateji simülasyonu çalışmasıdır.

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .               # requirements.txt + tradesense paketi
```

## Ham veri çekme

```bash
python -m tradesense.data_loader          # config/settings.yaml üzerinden, cache varsa kullanır
python -m tradesense.data_loader --refresh # cache'i yeniden indirir
```

Ham veriler `data/raw/` altına kaydedilir (gitignore ile hariç tutulur).

## Yapı

```text
config/settings.yaml      # hisseler, tarih aralığı, parametreler, split tarihleri
data/raw/                 # yfinance ham verisi (gitignore)
data/processed/           # temizlenmiş veri setleri (gitignore)
notebooks/                # 01..04 analiz notebook'ları
src/tradesense/           # data_loader, features, strategies, backtest, metrics, plots
reports/                  # figures/ ve summary.md
tests/                    # pytest birim testleri
```

Detaylı kapsam, kabul kriterleri ve 6 haftalık plan için [`implementation_plan.md`](implementation_plan.md) dosyasına bakın.
