"""yfinance üzerinden günlük OHLCV verisi indirme ve yerel cache yönetimi.

Kullanım (repo kökünden):
    PYTHONPATH=src python -m tradesense.data_loader
    pip install -e . && python -m tradesense.data_loader
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "settings.yaml"
OHLCV_COLUMNS = ["open", "high", "low", "close", "adj_close", "volume"]


def load_settings(path: str | Path | None = None) -> dict:
    """YAML konfigürasyonunu okur."""
    config_path = Path(path) if path else DEFAULT_CONFIG
    with config_path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _normalize(raw: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """yfinance çıktısını planın standart sütun düzenine getirir."""
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = [str(col[0]).strip() for col in raw.columns]
    else:
        raw.columns = [str(col).strip() for col in raw.columns]
    raw.columns = [col.lower().replace(" ", "_") for col in raw.columns]
    if isinstance(raw.index, pd.DatetimeIndex):
        raw = raw.reset_index()
    raw.columns = [str(col).strip().lower().replace(" ", "_") for col in raw.columns]
    raw = raw.rename(columns={"datetime": "date"})
    if "adj_close" not in raw.columns and "close" in raw.columns:
        raw["adj_close"] = raw["close"]

    missing = [col for col in OHLCV_COLUMNS if col not in raw.columns]
    if missing:
        raise ValueError(f"Eksik OHLCV sütunu {missing} ({ticker})")
    if "date" not in raw.columns:
        raise ValueError(f"Tarih sütunu bulunamadı ({ticker})")

    raw["date"] = pd.to_datetime(raw["date"])
    raw["ticker"] = ticker
    columns = ["date", "ticker"] + OHLCV_COLUMNS
    return raw[columns].dropna(subset=["close"]).sort_values("date").reset_index(drop=True)


def download_ohlcv(ticker: str, start: str, end: str, interval: str = "1d") -> pd.DataFrame:
    """yfinance'dan tek hisse için ham OHLCV verisi indirir (end dahil)."""
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("yfinance kurulu değil: pip install -r requirements.txt") from exc

    # yfinance end sınırını hariç tutar; config'teki bitiş tarihinin dahil olması için +1 gün.
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    raw = yf.download(
        ticker,
        start=start,
        end=end_exclusive,
        interval=interval,
        auto_adjust=False,
        actions=False,
        progress=False,
        threads=False,
    )
    if raw.empty:
        raise ValueError(f"{ticker} için {start} - {end} aralığında veri bulunamadı")
    return _normalize(raw, ticker)


def cache_path(ticker: str, raw_dir: str | Path, fmt: str = "csv") -> Path:
    """Hisse için yerel ham veri dosya yolunu döndürür."""
    directory = Path(raw_dir)
    if not directory.is_absolute():
        directory = PROJECT_ROOT / directory
    suffix = ".parquet" if fmt == "parquet" else ".csv"
    return directory / f"{ticker.replace('.', '_')}{suffix}"


def load_cached(path: Path) -> pd.DataFrame:
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    return pd.read_csv(path, parse_dates=["date"])


def save_raw(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".parquet":
        df.to_parquet(path, index=False)
    else:
        df.to_csv(path, index=False)


def load_ticker(
    ticker: str,
    settings: dict,
    refresh: bool = False,
    fmt: str | None = None,
) -> pd.DataFrame:
    """Cache varsa ondan okur, yoksa (veya refresh=True ise) yeniden indirir."""
    data_cfg = settings["data"]
    fmt = fmt or data_cfg.get("cache_format", "csv")
    path = cache_path(ticker, data_cfg["raw_dir"], fmt)
    if path.exists() and not refresh:
        return load_cached(path)

    df = download_ohlcv(
        ticker,
        start=data_cfg["start"],
        end=data_cfg["end"],
        interval=data_cfg.get("interval", "1d"),
    )
    save_raw(df, path)
    return df


def load_all(
    settings: dict,
    refresh: bool = False,
    fmt: str | None = None,
) -> dict[str, pd.DataFrame]:
    """Config'teki tüm hisseler için veri yükler."""
    return {
        ticker: load_ticker(ticker, settings, refresh=refresh, fmt=fmt)
        for ticker in settings["data"]["tickers"]
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="TradeSense ham günlük OHLCV veri çekici")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="settings.yaml yolu")
    parser.add_argument("--refresh", action="store_true", help="Var olan cache'i yeniden indir")
    parser.add_argument("--format", choices=["csv", "parquet"], default=None, help="Cache formatı")
    args = parser.parse_args(argv)

    settings = load_settings(args.config)
    frames = load_all(settings, refresh=args.refresh, fmt=args.format)
    for ticker, df in frames.items():
        null_counts = df.isna().sum().to_dict()
        dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}
        print(
            f"{ticker}: {len(df)} satır | "
            f"{df['date'].min().date()} -> {df['date'].max().date()} | "
            f"null={null_counts}"
        )
        print(f"  sütun tipleri: {dtypes}")


if __name__ == "__main__":
    main()
