import sys

import pytest
import yaml

from dni_do_emerytury import main as app

VALID = {"birth_date": "1980-06-15", "work_start_date": "2000-01-01", "gender": "M", "retirement_age": 65}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def answer(monkeypatch, *answers):
    replies = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(replies))


def run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["dni-do-emerytury", *args])
    app.main()


def test_first_run_asks_and_saves(config_file, monkeypatch):
    answer(monkeypatch, "zle", "1980-06-15", "2000-01-01", "x", "k", "-1", "")
    saved = app.get_config()
    assert saved == {**VALID, "gender": "K", "retirement_age": 60}
    assert yaml.safe_load(config_file.read_text(encoding="utf-8")) == saved


def test_reconfigure_keeps_defaults_from_unquoted_dates(config_file, monkeypatch):
    write(config_file, "birth_date: 1980-06-15\nwork_start_date: 2000-01-01\ngender: M\nretirement_age: 65\n")
    answer(monkeypatch, "", "", "", "")
    assert app.get_config(force_reconfigure=True) == VALID


@pytest.mark.parametrize(
    "broken",
    ["birth_date: [", "- a\n- b\n", "zwykły tekst", "birth_date: 1980-13-40\n"],
)
def test_reconfigure_repairs_broken_file(config_file, monkeypatch, broken):
    write(config_file, broken)
    answer(monkeypatch, "1980-06-15", "2000-01-01", "M", "65")
    assert app.get_config(force_reconfigure=True) == VALID
    assert app.load_config() == VALID


@pytest.mark.parametrize(
    "broken",
    [
        "birth_date: [",
        "- a\n- b\n",
        "birth_date: 1980-13-40\n",
        "birth_date: '15.06.1980'\nwork_start_date: '2000-01-01'\ngender: M\n",
        "gender: M\n",
    ],
)
def test_broken_file_exits_with_error(config_file, monkeypatch, capsys, broken):
    write(config_file, broken)
    with pytest.raises(SystemExit) as exit_info:
        run(monkeypatch)
    assert exit_info.value.code == 1
    assert "--reconfigure" in capsys.readouterr().err
    assert config_file.read_text(encoding="utf-8") == broken


def test_main_prints_summary(config_file, monkeypatch, capsys):
    write(config_file, yaml.dump({**VALID, "birth_date": "2000-06-15"}))
    run(monkeypatch)
    assert "Data Twojej emerytury: 2065-06-15" in capsys.readouterr().out
