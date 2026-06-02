# asb-jp-auctions-bundle

**English** | [日本語](#日本語)

Drop-in **read-only** monitor for Japanese auction and flea-market sites, built on patterns from [`agentic-stealth-browser`](https://github.com/example/agentic-stealth-browser). v0.1 ships **Yahoo Auctions JP** and **Mercari JP** only.

```python
from asb_jp_auctions import Watcher

async with Watcher() as w:
    async for item in w.search("セイコー 5スポーツ", max_price=20000):
        print(item.site, item.title, item.price_jpy, item.url)
```

## Features (v0.1)

- Search, watch (poll for new listings), seller watch
- JP default persona (宮崎 30代男性, vintage Seiko collector)
- JP time-of-day pacing and anti-block cooldowns
- HTTP-first (Yahoo); optional browser extra for Mercari JS pages
- Telegram / Discord / webhook notifiers (library-only)

## Not in v0.1

- Suruga-ya, Rakuma (planned — see [docs/sites.md](docs/sites.md))
- Auto-bid, purchase, account creation, CAPTCHA solving, proxy harvesting

## Install

```bash
pip install asb-jp-auctions-bundle

# Mercari browser fallback (optional)
pip install "asb-jp-auctions-bundle[browser]"
```

## CLI

```bash
asb-jp-auctions search "セイコー 5スポーツ" --max-price 20000 --site yahoo
python -m asb_jp_auctions --version
```

## Proxy

Provide a **JP residential proxy** you control:

```python
async with Watcher(proxy="http://user:pass@resi-jp.example.com:8080") as w:
    ...
```

See [docs/proxy.md](docs/proxy.md).

## License

MIT — see [LICENSE](LICENSE).

---

## 日本語

日本のオークション・フリマサイト向け **読み取り専用** モニターです。v0.1 は **Yahoo!オークション** と **メルカリ** の2サイトのみ対応します。

### インストール

```bash
pip install asb-jp-auctions-bundle
pip install "asb-jp-auctions-bundle[browser]"  # メルカリ用（任意）
```

### 使い方

```python
from asb_jp_auctions import Watcher

async with Watcher(proxy="http://...") as w:
    async for item in w.search("セイコー 5スポーツ", max_price=20000):
        print(item.title, item.price_jpy)
```

### v0.1 に含まれないもの

- 駿河屋・ラクマ（未実装）
- 自動入札・購入・アカウント作成

詳細: [docs/index.md](docs/index.md)