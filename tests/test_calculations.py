import datetime

import pytest

from dni_do_emerytury import main as app

D = datetime.date


def config(**overrides):
    base = {
        "birth_date": "1980-06-15",
        "work_start_date": "2000-01-01",
        "gender": "M",
        "retirement_age": 65,
    }
    base.update(overrides)
    return base


# Te same przypadki co w testach wersji web (calculate_working_days: oba końce włącznie).
@pytest.mark.parametrize(
    "start, end, expected",
    [
        (D(2026, 9, 28), D(2050, 1, 1), 5857),
        (D(2024, 12, 20), D(2025, 1, 10), 12),
        (D(2030, 3, 1), D(2061, 2, 28), 7802),
        (D(2026, 1, 1), D(2026, 12, 31), 253),
    ],
)
def test_working_days_match_web_version(start, end, expected):
    assert app.calculate_working_days(start, end) == expected


def test_interval_bounds():
    monday = D(2026, 9, 28)
    assert app.calculate_working_days(monday, monday) == 1
    assert app.calculate_working_days(monday, monday - datetime.timedelta(days=1)) == 0
    assert app.calculate_working_days(D(2026, 10, 3), D(2026, 10, 4)) == 0


def test_christmas_eve_is_a_holiday_since_2025():
    assert app.calculate_working_days(D(2024, 12, 24), D(2024, 12, 24)) == 1
    assert app.calculate_working_days(D(2025, 12, 24), D(2025, 12, 24)) == 0
    assert app.calculate_working_days(D(2026, 12, 24), D(2026, 12, 24)) == 0


def test_retirement_day_is_not_a_working_day():
    # 2045-06-15 to zwykły czwartek
    result = app.compute(config(), D(2045, 6, 14))
    assert result["retirement_date"] == D(2045, 6, 15)
    assert result["days_to_retirement"] == 1
    assert result["working_days_left"] == 1
    assert result["working_hours_left"] == 8


@pytest.mark.parametrize("today", [D(2045, 6, 15), D(2060, 1, 1)])
def test_retired_on_and_after_retirement_date(today):
    assert app.compute(config(), today) == {"retired": True, "retirement_date": D(2045, 6, 15)}


@pytest.mark.parametrize("age, expected", [(65, D(2037, 2, 28)), (60, D(2032, 2, 29))])
def test_born_on_29_february(age, expected):
    result = app.compute(config(birth_date="1972-02-29", retirement_age=age), D(2026, 1, 1))
    assert result["retirement_date"] == expected


@pytest.mark.parametrize("gender, year", [("M", 2045), ("K", 2040)])
def test_default_retirement_age_for_old_config(gender, year):
    cfg = config(gender=gender)
    del cfg["retirement_age"]
    assert app.compute(cfg, D(2026, 1, 1))["retirement_date"] == D(year, 6, 15)


def test_work_start_in_the_future_is_not_negative():
    result = app.compute(config(work_start_date="2030-01-01"), D(2026, 1, 1))
    assert result["days_worked"] == 0
    assert result["work_percentage"] == 0
    assert result["life_work_percentage"] == 0


def test_dates_loaded_by_yaml_as_date_objects():
    cfg = config(birth_date=D(1980, 6, 15), work_start_date=D(2000, 1, 1))
    assert app.compute(cfg, D(2026, 1, 1)) == app.compute(config(), D(2026, 1, 1))


@pytest.mark.parametrize(
    "overrides",
    [{"birth_date": "15.06.1980"}, {"work_start_date": "2023-02-30"}, {"retirement_age": 100000}],
)
def test_invalid_values_raise_config_error(overrides):
    with pytest.raises(app.ConfigError):
        app.compute(config(**overrides), D(2026, 1, 1))
