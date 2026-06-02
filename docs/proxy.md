# JP residential proxy

The bundle does **not** harvest or sell proxies. Pass your own JP residential endpoint:

```python
Watcher(proxy="http://user:pass@resi-jp.example.com:8080")
```

Or in `~/.asb-jp-auctions/persona.yaml`:

```yaml
persona:
  residential_proxy: "http://user:pass@resi-jp.example.com:8080"
```