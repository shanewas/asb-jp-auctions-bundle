"""Persona configuration tests."""

from asb_jp_auctions.persona.jp_default import load_persona


def test_load_default_persona() -> None:
    p = load_persona()
    assert p.locale == "ja-JP"
    assert p.timezone == "Asia/Tokyo"
    assert "宮崎" in p.display_name
    assert p.warm_up_enabled is True


def test_cooldown_defaults() -> None:
    p = load_persona()
    assert p.cooldown_after_n == 100
    assert p.cooldown_on_captcha_s == 86400