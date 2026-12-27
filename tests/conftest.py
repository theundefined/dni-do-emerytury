import pytest

from dni_do_emerytury import main as app


@pytest.fixture(autouse=True)
def config_file(tmp_path, monkeypatch):
    """Każdy test dostaje własny katalog konfiguracji - prawdziwy ~/.config jest nietykalny.

    CONFIG_DIR i CONFIG_FILE są liczone przy imporcie, więc sama zmiana HOME by nie wystarczyła.
    """
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    path = home / ".config" / "dni-do-emerytury.yaml"
    monkeypatch.setattr(app, "CONFIG_DIR", path.parent)
    monkeypatch.setattr(app, "CONFIG_FILE", path)
    return path
