# Anti-block cooldown

Default rules (override via `Watcher(cooldown_rules={...})`):

| Trigger | Cooldown |
|---------|----------|
| 100 listings fetched | 4 hours |
| HTTP 429 | 1 hour |
| HTTP 503 | 1 hour |
| CAPTCHA detected | 24 hours |

Per-site search limits are enforced in adapters (Yahoo/Mercari). JP time-of-day pacing (9–18 JST vs night) is always on in v0.1.