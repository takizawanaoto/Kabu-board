"""Rebuilds web/stocks_data.js from JPX's public listed-company master file.

JPX publishes this list for free (no auth) as an Excel sheet. Re-run this
occasionally (e.g. monthly) to pick up new listings / delistings / renames.
"""

import json
import requests
import pandas as pd

JPX_URL = "https://www.jpx.co.jp/markets/statistics-equities/misc/tvdivq0000001vg2-att/data_j.xls"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
}
SEGMENT_LABELS = {
    "プライム（内国株式）": "東証プライム",
    "スタンダード（内国株式）": "東証スタンダード",
    "グロース（内国株式）": "東証グロース",
}


def main():
    resp = requests.get(JPX_URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()

    df = pd.read_excel(pd.io.common.BytesIO(resp.content))
    df = df[df["市場・商品区分"].isin(SEGMENT_LABELS.keys())].copy()
    df["コード"] = df["コード"].astype(str).str.strip()

    stocks = [
        {"code": row["コード"], "name": str(row["銘柄名"]).strip(), "market": SEGMENT_LABELS[row["市場・商品区分"]]}
        for _, row in df.iterrows()
    ]
    stocks.sort(key=lambda x: x["code"])

    with open("web/stocks_data.js", "w", encoding="utf-8") as f:
        f.write("var ALL_STOCKS = ")
        json.dump(stocks, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    print(f"wrote web/stocks_data.js ({len(stocks)} stocks)")


if __name__ == "__main__":
    main()
