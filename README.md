# その場の一言 (Androidアプリ)

研究発表の抜けにその場で気づき、建設的な一言を返す練習をするアプリです。
問題はすべて架空です。ネット接続なしで動きます。

## ダウンロード

スマホのブラウザで次のリンクを開くと、最新版のAPKをダウンロードできます。

https://github.com/dfground/sonoba-hitokoto/releases/latest/download/sonoba-hitokoto.apk

カメラでこのQRコードを読み取っても、同じリンクが開きます。

<img src="docs/latest-apk-qr.png" width="240" alt="最新版APKのQRコード">

## 記録の書き出しと取り込み

最初の画面の「記録の書き出しと取り込み」で、学習の記録を文字として書き出し、取り込めます。
アプリをアンインストールすると記録も消えるので、その前に書き出してください。

## 署名鍵

Settings > Secrets and variables > Actions に次の2つを登録します。登録するまで、mainの最新版APKは作られません。

- `SIGNING_KEYSTORE_BASE64`: keystoreファイルをbase64にした文字列
- `SIGNING_STORE_PASSWORD`

仕様は [CLAUDE.md](CLAUDE.md) にあります。
