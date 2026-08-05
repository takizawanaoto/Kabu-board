import json
import os
import sys

import webview

import yahoo


def resource_path(*parts):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


def data_dir():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    path = os.path.join(base, "KabuBoard")
    os.makedirs(path, exist_ok=True)
    return path


WATCHLIST_PATH = os.path.join(data_dir(), "watchlist.json")
SETTINGS_PATH = os.path.join(data_dir(), "settings.json")


def to_symbol(code):
    return f"{code}.T"


class Api:
    def get_snapshots(self, codes):
        symbols = [to_symbol(c) for c in codes]
        raw = yahoo.get_snapshots(symbols)
        return {sym[:-2]: val for sym, val in raw.items()}

    def get_range(self, code, range_key):
        try:
            return {"ok": True, **yahoo.get_series(to_symbol(code), range_key)}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    def get_snapshot(self, code):
        try:
            return {"ok": True, **yahoo.get_snapshot(to_symbol(code))}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}

    def load_watchlist(self):
        try:
            with open(WATCHLIST_PATH, "r", encoding="utf-8") as f:
                codes = json.load(f)
            if isinstance(codes, list):
                return [str(c) for c in codes]
        except FileNotFoundError:
            pass
        except Exception:  # noqa: BLE001
            pass
        return None

    def save_watchlist(self, codes):
        try:
            with open(WATCHLIST_PATH, "w", encoding="utf-8") as f:
                json.dump(codes, f, ensure_ascii=False)
            return True
        except Exception:  # noqa: BLE001
            return False

    def load_settings(self):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                settings = json.load(f)
            if isinstance(settings, dict):
                return settings
        except FileNotFoundError:
            pass
        except Exception:  # noqa: BLE001
            pass
        return {}

    def save_settings(self, settings):
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False)
            return True
        except Exception:  # noqa: BLE001
            return False


def main():
    api = Api()
    webview.create_window(
        "マイ銘柄ボード",
        resource_path("web", "index.html"),
        js_api=api,
        width=1240,
        height=860,
        min_size=(760, 560),
        background_color="#0b0d13",
    )
    webview.start(http_server=True)


if __name__ == "__main__":
    main()
