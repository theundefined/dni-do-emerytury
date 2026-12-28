# Dni do Emerytury

Narzędzie CLI (Command Line Interface) do obliczania pozostałych dni i godzin roboczych do emerytury. Program uwzględnia polskie święta oraz pozwala na konfigurowanie wieku emerytalnego.

## Funkcjonalności

- Oblicza dni i godziny robocze pozostałe do emerytury.
- Uwzględnia polskie święta państwowe (za pomocą biblioteki `holidays`), w tym Wigilię od 2025 roku.
- Sam dzień przejścia na emeryturę nie jest liczony jako dzień roboczy.
- Konfigurowalny wiek emerytalny (domyślnie 60 dla kobiet, 65 dla mężczyzn).
- Zapisuje konfigurację (datę urodzenia, datę rozpoczęcia pracy, płeć, wiek emerytalny) w pliku `~/.config/dni-do-emerytury.yaml`.
- Opcja `--reconfigure` do łatwej zmiany ustawień.

## Instalacja

Możesz zainstalować `dni-do-emerytury` za pomocą `pipx` (zalecane dla narzędzi CLI):

```bash
pipx install dni-do-emerytury
```

Jeśli nie masz `pipx`, możesz zainstalować go za pomocą `pip`:

```bash
pip install pipx
pipx ensurepath
pipx install dni-do-emerytury
```

Wymagany Python 3.9 lub nowszy.

## Użycie

Po zainstalowaniu, uruchom program wpisując:

```bash
dni-do-emerytury
```

Przy pierwszym uruchomieniu zostaniesz poproszony o podanie daty urodzenia, daty rozpoczęcia pracy, płci oraz docelowego wieku emerytalnego. Dane te zostaną zapisane w pliku `~/.config/dni-do-emerytury.yaml`.

### Wynik w JSON

```bash
dni-do-emerytury --json
```

Wypisuje te same liczby w formacie JSON, np. do skryptów lub paska stanu: `retired`, `retirement_date`,
`days_to_retirement`, `years_to_retirement`, `working_days_left`, `working_hours_left`, `days_worked`,
`years_worked`, `work_percentage`, `life_work_percentage`. Po przejściu na emeryturę zwracane są tylko
`retired` i `retirement_date`. Flaga nie pyta o dane - konfiguracja musi już istnieć (w przeciwnym razie
komunikat trafia na stderr, a kod wyjścia to 1).

### Ponowna konfiguracja

Aby zmienić ustawienia, użyj flagi `--reconfigure`:

```bash
dni-do-emerytury --reconfigure
```

Program wyświetli aktualne wartości jako domyślne, a Ty możesz je zaakceptować (wciskając `Enter`) lub wprowadzić nowe.

## Rozwój

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/ruff check .
.venv/bin/pytest
```

Projekt jest dostępny na GitHubie: [https://github.com/theundefined/dni-do-emerytury](https://github.com/theundefined/dni-do-emerytury)

## Licencja

Ten projekt jest udostępniany na licencji MIT. Zobacz plik [LICENSE](LICENSE) po więcej szczegółów.

## Uwaga

Ten program został stworzony z dużą pomocą sztucznej inteligencji Gemini. Chociaż dołożono wszelkich starań, aby zapewnić jego poprawność, zawsze zachowaj ostrożność i zweryfikuj wyniki, zwłaszcza w kwestiach finansowych lub prawnych. Używasz go na własne ryzyko.