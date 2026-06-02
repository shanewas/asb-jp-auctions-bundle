"""Default JP persona configuration."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

_DEFAULT_YAML = Path(__file__).with_name("jp_default.yaml")


@dataclass(frozen=True, slots=True)
class PersonaConfig:
    name: str
    display_name: str
    locale: str
    timezone: str
    proxy: str | None
    extra_headers: dict[str, str] = field(default_factory=dict)
    warm_up_enabled: bool = True
    warm_up_duration_s: int = 300
    cooldown_after_n: int = 100
    cooldown_duration_s: int = 14400
    cooldown_on_429_s: int = 3600
    cooldown_on_503_s: int = 3600
    cooldown_on_captcha_s: int = 86400


def load_persona(path: str | Path | None = None) -> PersonaConfig:
    """Load persona from YAML path or bundled default."""
    yaml_path = Path(path) if path else _DEFAULT_YAML
    if not yaml_path.is_file():
        home = Path.home() / ".asb-jp-auctions" / "persona.yaml"
        yaml_path = home if home.is_file() else _DEFAULT_YAML
    with yaml_path.open(encoding="utf-8") as fh:
        data: dict[str, Any] = yaml.safe_load(fh) or {}
    persona = data.get("persona", {})
    warm = data.get("warm_up", {})
    cool = data.get("cooldown", {})
    headers = persona.get("headers", {}).get("extra", {}) or {}
    return PersonaConfig(
        name=str(persona.get("name", "default")),
        display_name=str(persona.get("display_name", "宮崎 30代男性")),
        locale=str(persona.get("locale", "ja-JP")),
        timezone=str(persona.get("timezone", "Asia/Tokyo")),
        proxy=persona.get("residential_proxy"),
        extra_headers={str(k): str(v) for k, v in headers.items()},
        warm_up_enabled=bool(warm.get("enabled", True)),
        warm_up_duration_s=int(warm.get("duration_s", 300)),
        cooldown_after_n=int(cool.get("after_n_searches", 100)),
        cooldown_duration_s=int(cool.get("duration_s", 14400)),
        cooldown_on_429_s=int(cool.get("on_429", 3600)),
        cooldown_on_503_s=int(cool.get("on_503", 3600)),
        cooldown_on_captcha_s=int(cool.get("on_captcha", 86400)),
    )