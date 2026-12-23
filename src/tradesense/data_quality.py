"""Ham OHLCV verisi için kalite kontrolleri ve özet raporu.

Kontroller: eksik iş günü, null oranı, yinelenen satır, sıfır/negatif fiyat,
minimum veri uzunluğu, sütun tipleri ve OHLC tutarlılığı.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .data_loader import DEFAULT_CONFIG, load_all, load_settings

PRICE_COLUMNS = ["open", "high", "low", "close", "adj_close"]
REQUIRED_COLUMNS = ["date", "ticker"] + PRICE_COLUMNS + ["volume"]


def check_quality(df: pd.DataFrame, ticker: str, min_rows: int = 250) -> dict:
    """Tek hisse için kalite kontrol sonuçlarını döndürür."""
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Eksik sütunlar ({ticker}): {missing_cols}")

    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    null_rates = {col: round(float(out[col].isna().mean()), 6) for col in REQUIRED_COLUMNS}
    duplicate_rows = int(out.duplicated(subset=["date", "ticker"]).sum())

    # Hafta sonu hariç takvim günleri (borsa tatilleri de eksik gün olarak görünür)
    expected_days = pd.bdate_range(out["date"].min(), out["date"].max())
    present_days = pd.DatetimeIndex(out["date"].unique()).normalize()
    missing_business_days = int(len(expected_days.difference(present_days)))
    # Borsa tatilleri (~9-10 gün/yıl) normal kabul edilir; eşiğin üstü gerçek eksik gün sayılır.
    missing_day_threshold = max(1, int(0.06 * len(expected_days)))

    non_positive = {
        col: int((pd.to_numeric(out[col], errors="coerce") <= 0).sum())
        for col in PRICE_COLUMNS
    }
    dtype_ok = pd.api.types.is_datetime64_any_dtype(out["date"]) and all(
        pd.api.types.is_numeric_dtype(out[col]) for col in PRICE_COLUMNS + ["volume"]
    )
    ohlc_consistent = bool(
        (
            (out["high"] >= out["low"])
            & (out["high"] >= out["close"])
            & (out["low"] <= out["close"])
        ).all()
    )

    issues: list[str] = []
    if duplicate_rows:
        issues.append(f"{duplicate_rows} yinelenen satır")
    if missing_business_days > missing_day_threshold:
        issues.append(
            f"{missing_business_days} eksik iş günü (eşik: {missing_day_threshold}, tatiller dahil)"
        )
    if any(value > 0 for value in null_rates.values()):
        issues.append("null değer var")
    if any(value > 0 for value in non_positive.values()):
        issues.append("sıfır/negatif fiyat var")
    if len(out) < min_rows:
        issues.append(f"yetersiz veri uzunluğu ({len(out)} < {min_rows})")
    if not dtype_ok:
        issues.append("sütun tipi beklenenin dışında")
    if not ohlc_consistent:
        issues.append("OHLC tutarsızlığı (high < low)")

    return {
        "ticker": ticker,
        "rows": int(len(out)),
        "start": out["date"].min().date().isoformat(),
        "end": out["date"].max().date().isoformat(),
        "missing_business_days": missing_business_days,
        "missing_day_threshold": missing_day_threshold,
        "duplicate_rows": duplicate_rows,
        "null_rates": null_rates,
        "non_positive_prices": non_positive,
        "dtypes": {col: str(out[col].dtype) for col in REQUIRED_COLUMNS},
        "dtype_ok": bool(dtype_ok),
        "ohlc_consistent": ohlc_consistent,
        "issues": issues,
        "ok": not issues,
    }


def quality_report(frames: dict[str, pd.DataFrame], min_rows: int = 250) -> pd.DataFrame:
    """Tüm hisseler için tek satırlık özet tablosu üretir."""
    rows = []
    for ticker, df in frames.items():
        result = check_quality(df, ticker, min_rows=min_rows)
        rows.append(
            {
                "ticker": result["ticker"],
                "rows": result["rows"],
                "start": result["start"],
                "end": result["end"],
                "missing_business_days": result["missing_business_days"],
                "duplicate_rows": result["duplicate_rows"],
                "total_null": sum(result["null_rates"].values()),
                "non_positive_prices": sum(result["non_positive_prices"].values()),
                "dtype_ok": result["dtype_ok"],
                "ohlc_consistent": result["ohlc_consistent"],
                "ok": result["ok"],
                "issues": "; ".join(result["issues"]) or "-",
            }
        )
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="TradeSense ham veri kalite kontrolü")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="settings.yaml yolu")
    parser.add_argument("--min-rows", type=int, default=250)
    args = parser.parse_args(argv)

    settings = load_settings(args.config)
    frames = load_all(settings)
    print(quality_report(frames, min_rows=args.min_rows).to_string(index=False))


if __name__ == "__main__":
    main()
