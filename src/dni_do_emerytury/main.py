import datetime
import argparse
import json
from pathlib import Path
import sys
import yaml
import holidays
from dateutil.relativedelta import relativedelta

CONFIG_DIR = Path.home() / ".config"
CONFIG_FILE = CONFIG_DIR / "dni-do-emerytury.yaml"
RETIREMENT_AGE_M = 65
RETIREMENT_AGE_W = 60
HOURS_PER_WORK_DAY = 8

class ConfigError(Exception):
    """The configuration file cannot be read or holds invalid values."""

def _as_date_str(value):
    """YAML loads unquoted dates (birth_date: 1980-01-01) as date objects."""
    if isinstance(value, datetime.date):
        return value.strftime("%Y-%m-%d")
    return str(value)

def _parse_date(config, key):
    try:
        value = _as_date_str(config[key])
        return datetime.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as e:
        raise ConfigError(f"niepoprawna data w polu {key} (oczekiwany format YYYY-MM-DD)") from e

def load_config():
    """Returns the saved configuration or an empty dict if there is none."""
    if not CONFIG_FILE.is_file():
        return {}
    try:
        with open(CONFIG_FILE, "r", encoding='utf-8') as f:
            config = yaml.safe_load(f) or {}
    except (OSError, ValueError, yaml.YAMLError) as e:
        raise ConfigError(f"nie można odczytać {CONFIG_FILE}: {e}") from e
    if not isinstance(config, dict):
        raise ConfigError(f"{CONFIG_FILE} nie zawiera listy ustawień (klucz: wartość)")
    return config

def get_config(force_reconfigure=False):
    """
    Reads or creates and returns the configuration.
    If force_reconfigure is True, it prompts the user for all values,
    suggesting the current values as defaults.
    """
    try:
        existing_config = load_config()
    except ConfigError as e:
        if not force_reconfigure:
            raise
        print(f"Pomijam uszkodzoną konfigurację: {e}")
        existing_config = {}

    if not force_reconfigure and existing_config:
        return existing_config

    print("Proszę podać dane konfiguracyjne. Wciśnij Enter, aby zaakceptować domyślną wartość w nawiasach.")
    CONFIG_DIR.mkdir(exist_ok=True)
    
    while True:
        try:
            default = _as_date_str(existing_config.get('birth_date', ''))
            prompt = f"Podaj datę urodzenia (YYYY-MM-DD) [{default}]: "
            birth_date_str = input(prompt) or default
            datetime.datetime.strptime(birth_date_str, "%Y-%m-%d")
            break
        except ValueError:
            print("Niepoprawny format daty. Proszę użyć YYYY-MM-DD.")
    
    while True:
        try:
            default = _as_date_str(existing_config.get('work_start_date', ''))
            prompt = f"Podaj datę rozpoczęcia pracy (YYYY-MM-DD) [{default}]: "
            work_start_date_str = input(prompt) or default
            datetime.datetime.strptime(work_start_date_str, "%Y-%m-%d")
            break
        except ValueError:
            print("Niepoprawny format daty. Proszę użyć YYYY-MM-DD.")

    while True:
        default = str(existing_config.get('gender') or 'M')
        prompt = f"Podaj płeć (M/K) [{default}]: "
        gender = (input(prompt) or default).upper()
        if gender in ["M", "K"]:
            break
        else:
            print("Niepoprawna płeć. Proszę wpisać M lub K.")

    default_age = existing_config.get('retirement_age', RETIREMENT_AGE_M if gender == 'M' else RETIREMENT_AGE_W)
    while True:
        try:
            prompt = f"Podaj docelowy wiek emerytalny [{default_age}]: "
            age_str = input(prompt) or str(default_age)
            retirement_age = int(age_str)
            if retirement_age > 0:
                break
            else:
                print("Wiek musi być liczbą dodatnią.")
        except ValueError:
            print("Niepoprawna wartość. Wpisz liczbę całkowitą.")

    config = {
        "birth_date": birth_date_str,
        "work_start_date": work_start_date_str,
        "gender": gender,
        "retirement_age": retirement_age
    }

    with open(CONFIG_FILE, "w", encoding='utf-8') as f:
        yaml.dump(config, f)
    
    print(f"Konfiguracja zapisana w {CONFIG_FILE}")
    return config

def calculate_working_days(start_date, end_date):
    """
    Calculates the number of working days between two dates,
    excluding weekends and Polish public holidays.
    """
    if start_date > end_date:
        return 0
        
    pl_holidays = holidays.PL()
    working_days = 0
    current_date = start_date
    
    while current_date <= end_date:
        if current_date.weekday() < 5 and current_date not in pl_holidays:
            working_days += 1
        current_date += datetime.timedelta(days=1)
        
    return working_days

def compute(config, today):
    """Calculates the summary for a given configuration and current date."""
    birth_date = _parse_date(config, "birth_date")
    work_start_date = _parse_date(config, "work_start_date")
    gender = config["gender"]

    # Use configured retirement age, with fallback for old configs
    default_statutory_age = RETIREMENT_AGE_M if gender == 'M' else RETIREMENT_AGE_W
    retirement_age = config.get("retirement_age", default_statutory_age)

    try:
        retirement_date = birth_date + relativedelta(years=retirement_age)
    except (ValueError, OverflowError) as e:
        raise ConfigError(f"niepoprawny wiek emerytalny: {retirement_age}") from e

    if today >= retirement_date:
        return {"retired": True, "retirement_date": retirement_date}

    # Replicating shell script logic with precise datetime objects
    days_to_retirement = (retirement_date - today).days
    days_worked = max(0, (today - work_start_date).days)

    total_work_period_days = (retirement_date - work_start_date).days
    work_percentage = (days_worked / total_work_period_days) * 100 if total_work_period_days > 0 else 0

    age_in_days = (today - birth_date).days
    life_work_percentage = (days_worked / age_in_days) * 100 if age_in_days > 0 else 0

    # The retirement day itself is not worked, hence the day before it.
    working_days_left = calculate_working_days(today, retirement_date - datetime.timedelta(days=1))

    return {
        "retired": False,
        "retirement_date": retirement_date,
        "days_to_retirement": days_to_retirement,
        "years_to_retirement": days_to_retirement / 365.25,  # More accurate than 365
        "working_days_left": working_days_left,
        "working_hours_left": working_days_left * HOURS_PER_WORK_DAY,
        "days_worked": days_worked,
        "years_worked": days_worked / 365.25,
        "work_percentage": work_percentage,
        "life_work_percentage": life_work_percentage,
    }

def print_summary(result):
    if result["retired"]:
        print("Gratulacje, jesteś już na emeryturze!")
        return

    print("\n--- Podsumowanie Twojej drogi do emerytury ---")
    print(f"Data Twojej emerytury: {result['retirement_date'].strftime('%Y-%m-%d')}")
    print(f"\nPozostało {result['days_to_retirement']} dni ({result['years_to_retirement']:.2f} lat(a)) do emerytury.")
    print(f"W tym {result['working_days_left']} dni roboczych ({result['working_hours_left']:,} godzin roboczych).")

    print(f"\nPracujesz już {result['days_worked']} dni ({result['years_worked']:.2f} lat(a)).")
    print(f"Ukończono {result['work_percentage']:.2f}% planowanego okresu pracy.")
    print(f"Praca stanowi {result['life_work_percentage']:.2f}% Twojego dotychczasowego życia.")

def print_json(result):
    data = dict(result, retirement_date=result["retirement_date"].isoformat())
    print(json.dumps(data, indent=2))

def main():
    """Main function of the application."""
    parser = argparse.ArgumentParser(description="Oblicz dni do emerytury.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        '--json',
        action='store_true',
        help='Wypisz wyniki w formacie JSON (wymaga zapisanej konfiguracji).'
    )
    mode.add_argument(
        '--reconfigure',
        action='store_true',
        help='Uruchom ponowną konfigurację programu.'
    )
    args = parser.parse_args()

    try:
        if args.json:
            # Never prompt here: stdout has to stay machine readable.
            config = load_config()
            if not config:
                print("Brak konfiguracji. Uruchom program raz bez flagi --json.", file=sys.stderr)
                sys.exit(1)
        else:
            config = get_config(force_reconfigure=args.reconfigure)
        result = compute(config, datetime.date.today())
        if args.json:
            print_json(result)
        else:
            print_summary(result)
    except (ConfigError, TypeError, KeyError, AttributeError) as e:
        print(f"Błąd w pliku konfiguracyjnym: {e}. Uruchom program z flagą --reconfigure, aby go naprawić.",
              file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Wystąpił nieoczekiwany błąd: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
