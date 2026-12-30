# 買い物リスト アプリアイコン

**採用：B案 カート（`cart/`）**。アプリに入れるのは `cart/` の中身です。

`preview.png` で見比べられます。A: `bag/`（紙袋・ピンク） / B: `cart/`（カート・ミント） / C: `basket/`（かご・イエロー）

## 各フォルダの中身
| ファイル | 用途 |
|---|---|
| apple-touch-icon.png (180px) | iPhone「ホーム画面に追加」用。角丸は iOS が自動で付けます |
| icon-192.png / icon-512.png | Android（manifest の purpose: any）。角丸・背景透過 |
| icon-maskable-512.png | Android（purpose: maskable）。端まで塗った版、丸や角丸に切り抜かれても欠けません |
| favicon-32.png / icon.svg | ブラウザのタブ用 |
| icon-1024.png | 元画像（ストア申請やSNS用） |

## 組み込み方（Firebase Hosting の公開フォルダに置く場合）
選んだフォルダの中身を公開フォルダ（例: `public/` や Vite なら `public/`）の `icons/` にコピーして、

index.html の `<head>`：
```html
<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">
<link rel="icon" type="image/svg+xml" href="/icons/icon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/icons/favicon-32.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="買い物リスト">
```

manifest.webmanifest：
```json
{
  "name": "買い物リスト",
  "short_name": "買い物リスト",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#D8F6EA",
  "theme_color": "#A3E4CB",
  "icons": [
    { "src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },
    { "src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" },
    { "src": "/icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
```
色はカート案（ミント）に合わせています。

※ すでにホーム画面に追加済みの端末は、一度削除して追加し直さないとアイコンが変わらないことがあります。
