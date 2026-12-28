import json
import sys

import pytest
import yaml

from dni_do_emerytury import main as app

VALID = {"birth_date": "2000-06-15", "work_start_date": "2020-01-01", "gender": "M", "retirement_age": 65}


def run_json(monkeypatch, config_file, config):
    if config is not None:
        config_file.parent.mkdir(parents=True, exist_ok=True)
        config_file.write_text(yaml.dump(config), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["dni-do-emerytury", "--json"])
    monkeypatch.setattr("builtins.input", lambda prompt="": pytest.fail("--json nie może pytać o dane"))
    app.main()


def test_json_output(config_file, monkeypatch, capsys):
    run_json(monkeypatch, config_file, VALID)
    data = json.loads(capsys.readouterr().out)
    assert data["retired"] is False
    assert data["retirement_date"] == "2065-06-15"
    assert data["working_hours_left"] == data["working_days_left"] * 8


def test_json_output_when_retired(config_file, monkeypatch, capsys):
    run_json(monkeypatch, config_file, {**VALID, "birth_date": "1900-01-01"})
    assert json.loads(capsys.readouterr().out) == {"retired": True, "retirement_date": "1965-01-01"}


@pytest.mark.parametrize("config", [None, {}, {"gender": "M"}])
def test_json_without_usable_config_fails_without_prompting(config_file, monkeypatch, capsys, config):
    with pytest.raises(SystemExit) as exit_info:
        run_json(monkeypatch, config_file, config)
    assert exit_info.value.code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err
