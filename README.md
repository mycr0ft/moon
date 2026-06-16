# Moon Phase Calculator

A precise lunar phase calculator that displays the current moon phase, illumination percentage, and upcoming phase events using the [PyEphem](https://rhodesmill.org/pyephem/) astronomy library.

## Features

- Current moon phase with illumination percentage
- ASCII art representation of the moon's illuminated face
- Upcoming full moon, new moon, and quarter moon predictions
- Short compact display with Unicode moon characters
- Phase prediction for a given date range
- Quarter moon (half moon) tracking

## Requirements

- Python 3.8+
- [PyEphem](https://rhodesmill.org/pyephem/) 4.x (`ephem`)

## Installation

```bash
pip install ephem
```

Make the script executable:

```bash
chmod +x moon.py
```

## Usage

### Show today's moon phase

```bash
./moon.py
```

Example output:

```
Moon Phase for 2026-06-16 14:00 UTC+2
=======================================================
Phase: Waxing Gibbous
Illumination: 62.3%

Upcoming Moon Phases:
-------------------------------------------------------
Full Moon:
  Date: 2026-06-29 12:34 UTC+2
  Days until: 13

New Moon:
  Date: 2026-07-14 03:21 UTC+2
  Days until: 28

First Quarter:
  Date: 2026-06-21 08:45 UTC+2
  Days until: 5

Last Quarter:
  Date: 2026-07-06 14:12 UTC+2
  Days until: 20

      ████
    ████████
   ██████████
   ██████████
   ██████████
    ████████
      ████
```

### Phase for a specific date

```bash
./moon.py --date 2026-12-25
```

### Compact short view

```bash
./moon.py --short
```

```
🌔 NOW: Waxing Gibbous   62.3%  (Jun 16)
🌕 Full Moon       Jun 29  (13 days)
🌑 New Moon        Jul 14  (28 days)
🌓 First Quarter   Jun 21  (5 days)
🌗 Last Quarter    Jul 06  (20 days)
```

### Predict upcoming phases

```bash
./moon.py --predict
./moon.py --predict --days 60
```

### Show upcoming quarter moons

```bash
./moon.py --quarter
./moon.py --quarter --days 90
```

### Version

```bash
./moon.py --version
```

## CLI Reference

| Argument | Description |
|---|---|
| *(no args)* | Show current phase, upcoming phases, and ASCII moon |
| `--date YYYY-MM-DD` | Calculate phase for a specific date |
| `-s`, `--short` | Compact 5-line view with Unicode moon characters |
| `--predict` | List daily phase changes for the next N days (default: 30) |
| `--quarter` | List upcoming first-quarter and last-quarter moons |
| `--days N` | Prediction window in days (used with `--predict` or `--quarter`) |
| `--version` | Show version number |

## Architecture

The project is a single module (`moon.py`) with three main components:

### `MoonPhase` Enum

Defines the eight traditional lunar phases: New Moon, Waxing Crescent, First Quarter, Waxing Gibbous, Full Moon, Waning Gibbous, Last Quarter, and Waning Crescent. Each maps to a Unicode moon character in `MOON_CHARS`.

### `MoonPhaseCalculator` Class

The core calculation engine that wraps PyEphem:

- **`calculate_phase(date)`** — Computes the phase and illumination for a given datetime. Determines the position within the current lunation cycle by measuring elapsed time since the previous new moon vs. the total cycle length.
- **`_get_phase_from_percent(percent)`** — Maps a 0–100 cycle position to one of the eight phases using equal 12.5% bins.
- **`get_next_phase(start_date, phase_type)`** — Uses PyEphem's built-in `next_new_moon()`, `next_full_moon()`, `next_first_quarter_moon()`, and `next_last_quarter_moon()` for exact timestamps.
- **`predict_next_phases(start_date, days)`** — Iterates day-by-day collecting phase transitions over a date range.
- **`predict_quarter_moons(start_date, days)`** — Finds exact first- and last-quarter moon timestamps.
- **`ascii_moon(phase_percent)`** — Generates a 7×15 ASCII rendering of the illuminated face based on the cycle position.

### `main()` CLI

Uses `argparse` to parse arguments and dispatch to display modes. Dates are converted to UTC for calculations and displayed in the local timezone.

## License

GNU General Public License v3.0 or later. See [LICENSE](LICENSE) for details.
