#!/usr/bin/env python3
"""
Precise Moon Phase Calculator using the PyEphem library
Provides accurate lunar phase calculations with exact timestamps
"""

import ephem
from datetime import datetime, timedelta, timezone
from enum import Enum
import time


def get_local_utcoffset():
    return -time.timezone // 3600


class MoonPhase(Enum):
    NEW_MOON = "New Moon"
    WAXING_CRESCENT = "Waxing Crescent"
    FIRST_QUARTER = "First Quarter"
    WAXING_GIBBOUS = "Waxing Gibbous"
    FULL_MOON = "Full Moon"
    WANING_GIBBOUS = "Waning Gibbous"
    LAST_QUARTER = "Last Quarter"
    WANING_CRESCENT = "Waning Crescent"


MOON_CHARS = {
    MoonPhase.NEW_MOON: "\U0001F311",
    MoonPhase.WAXING_CRESCENT: "\U0001F312",
    MoonPhase.FIRST_QUARTER: "\U0001F313",
    MoonPhase.WAXING_GIBBOUS: "\U0001F314",
    MoonPhase.FULL_MOON: "\U0001F315",
    MoonPhase.WANING_GIBBOUS: "\U0001F316",
    MoonPhase.LAST_QUARTER: "\U0001F317",
    MoonPhase.WANING_CRESCENT: "\U0001F318",
}


class MoonPhaseCalculator:
    UTC_OFFSET = get_local_utcoffset()

    def calculate_phase(self, date: datetime) -> tuple[MoonPhase, float]:
        date_utc = date.astimezone(timezone.utc) if date.tzinfo else date.replace(tzinfo=timezone.utc)
        date_str = date_utc.strftime('%Y/%m/%d %H:%M:%S')

        obs = ephem.Observer()
        obs.date = date_str
        obs.lat = '0'
        obs.lon = '0'

        moon = ephem.Moon(obs)
        illumination = moon.phase

        prev_new = ephem.previous_new_moon(date_str)
        next_new = ephem.next_new_moon(date_str)

        prev_new_dt = ephem.Date(prev_new).datetime().replace(tzinfo=timezone.utc)
        next_new_dt = ephem.Date(next_new).datetime().replace(tzinfo=timezone.utc)

        cycle_length = (next_new_dt - prev_new_dt).total_seconds()
        into_cycle = (date_utc - prev_new_dt).total_seconds()
        cycle_position = (into_cycle / cycle_length) * 100

        moon_phase = self._get_phase_from_percent(cycle_position)
        return moon_phase, illumination

    def _get_phase_from_percent(self, percent: float) -> MoonPhase:
        if percent < 6.25:
            return MoonPhase.NEW_MOON
        elif percent < 18.75:
            return MoonPhase.WAXING_CRESCENT
        elif percent < 31.25:
            return MoonPhase.FIRST_QUARTER
        elif percent < 43.75:
            return MoonPhase.WAXING_GIBBOUS
        elif percent < 56.25:
            return MoonPhase.FULL_MOON
        elif percent < 68.75:
            return MoonPhase.WANING_GIBBOUS
        elif percent < 81.25:
            return MoonPhase.LAST_QUARTER
        elif percent < 93.75:
            return MoonPhase.WANING_CRESCENT
        else:
            return MoonPhase.NEW_MOON

    def get_illumination(self, phase_percent: float) -> float:
        return phase_percent

    def get_next_phase(self, start_date: datetime, phase_type: str) -> datetime:
        date_utc = start_date.astimezone(timezone.utc) if start_date.tzinfo else start_date.replace(tzinfo=timezone.utc)
        date_str = date_utc.strftime('%Y/%m/%d %H:%M:%S')

        if phase_type == 'new':
            next_phase = ephem.next_new_moon(date_str)
        elif phase_type == 'full':
            next_phase = ephem.next_full_moon(date_str)
        elif phase_type == 'first_quarter':
            next_phase = ephem.next_first_quarter_moon(date_str)
        elif phase_type == 'last_quarter':
            next_phase = ephem.next_last_quarter_moon(date_str)
        else:
            return date_utc

        result = ephem.Date(next_phase).datetime()
        return result.replace(tzinfo=timezone.utc)

    def days_until_phase(self, date: datetime, target_phase: MoonPhase) -> int:
        phase_map = {
            MoonPhase.NEW_MOON: 'new',
            MoonPhase.FIRST_QUARTER: 'first_quarter',
            MoonPhase.FULL_MOON: 'full',
            MoonPhase.LAST_QUARTER: 'last_quarter',
        }
        phase_type = phase_map.get(target_phase, 'full')

        date_utc = date.astimezone(timezone.utc) if date.tzinfo else date.replace(tzinfo=timezone.utc)
        next_phase = self.get_next_phase(date_utc, phase_type)
        delta = next_phase - date_utc
        return delta.days

    def get_next_phase_datetime(self, date: datetime, target_phase: MoonPhase) -> datetime:
        phase_map = {
            MoonPhase.NEW_MOON: 'new',
            MoonPhase.FIRST_QUARTER: 'first_quarter',
            MoonPhase.FULL_MOON: 'full',
            MoonPhase.LAST_QUARTER: 'last_quarter',
        }
        phase_type = phase_map.get(target_phase, 'full')

        date_utc = date.astimezone(timezone.utc) if date.tzinfo else date.replace(tzinfo=timezone.utc)
        next_phase_utc = self.get_next_phase(date_utc, phase_type)
        return next_phase_utc.astimezone(timezone(timedelta(hours=self.UTC_OFFSET)))

    def predict_next_phases(self, start_date: datetime, days: int = 30) -> list[tuple[datetime, MoonPhase, float]]:
        results = []
        date_utc = start_date.astimezone(timezone.utc) if start_date.tzinfo else start_date.replace(tzinfo=timezone.utc)
        end_date = date_utc + timedelta(days=days)

        current = date_utc
        seen_phases = set()

        phase_percentages = {
            MoonPhase.NEW_MOON: 0,
            MoonPhase.FIRST_QUARTER: 25,
            MoonPhase.FULL_MOON: 50,
            MoonPhase.LAST_QUARTER: 75,
        }

        while current <= end_date + timedelta(days=30):
            phase, percent = self.calculate_phase(current)

            if phase not in seen_phases or phase in [MoonPhase.FULL_MOON, MoonPhase.NEW_MOON]:
                results.append((current, phase, percent))
                seen_phases.add(phase)

            if len(results) >= days and len(seen_phases) >= 8:
                break

            current = current + timedelta(days=1)

        return results[:days]

    def predict_quarter_moons(self, start_date: datetime, days: int = 30) -> list[tuple[datetime, MoonPhase]]:
        date_utc = start_date.astimezone(timezone.utc) if start_date.tzinfo else start_date.replace(tzinfo=timezone.utc)
        end_date = date_utc + timedelta(days=days)

        quarter_dates = []
        current_str = date_utc.strftime('%Y/%m/%d %H:%M:%S')

        fq = ephem.Date(ephem.next_first_quarter_moon(current_str)).datetime().replace(tzinfo=timezone.utc)
        lq = ephem.Date(ephem.next_last_quarter_moon(current_str)).datetime().replace(tzinfo=timezone.utc)

        for _ in range(100):
            if fq <= end_date:
                quarter_dates.append((fq, MoonPhase.FIRST_QUARTER))
            if lq <= end_date:
                quarter_dates.append((lq, MoonPhase.LAST_QUARTER))
            fq_str = fq.strftime('%Y/%m/%d %H:%M:%S')
            lq_str = lq.strftime('%Y/%m/%d %H:%M:%S')
            fq = ephem.Date(ephem.next_first_quarter_moon(fq_str)).datetime().replace(tzinfo=timezone.utc)
            lq = ephem.Date(ephem.next_last_quarter_moon(lq_str)).datetime().replace(tzinfo=timezone.utc)

        quarter_dates.sort()

        results = []
        seen = None
        for q_date, phase in quarter_dates:
            if phase != seen:
                results.append((q_date, phase))
                seen = phase

        return results

    def ascii_moon(self, phase_percent: float) -> str:
        lines = []
        for row in range(7):
            line = ""
            for col in range(15):
                x = (col - 7) / 7
                y = (row - 3) / 3

                dist_sq = x * x + y * y
                if dist_sq > 1:
                    line += " "
                    continue

                lit = False

                if phase_percent <= 50:
                    if x < 0 or x < abs(2 * phase_percent / 100 - 1):
                        lit = True
                else:
                    if x > 0 or abs(x) < abs(2 * phase_percent / 100 - 1):
                        lit = True

                if dist_sq < 0.9 and lit:
                    line += "\u2588"
                else:
                    line += " "
            lines.append(line)

        return "\n".join(lines)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Precise Moon Phase Calculator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  moon.py                    Show today's moon phase
  moon.py --date 2024-07-04 Show phase for specific date
  moon.py -s                Show short form with unicode moon chars
  moon.py --predict          Show upcoming phases
  moon.py --quarter         Show upcoming quarter moons
        """
    )
    parser.add_argument(
        "--date",
        type=str,
        help="Date to calculate (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--predict",
        action="store_true",
        help="Show upcoming moon phases",
    )
    parser.add_argument(
        "--quarter",
        action="store_true",
        help="Show upcoming quarter moons (half moon)",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Number of days to predict (default: 30)",
    )
    parser.add_argument(
        "-s", "--short",
        action="store_true",
        help="Show upcoming phases in short form with unicode moon characters",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0 (using PyEphem)",
    )

    args = parser.parse_args()

    calc = MoonPhaseCalculator()

    if args.date:
        target_date = datetime.strptime(args.date, "%Y-%m-%d")
    else:
        target_date = datetime.now(timezone(timedelta(hours=calc.UTC_OFFSET)))

    if args.predict:
        target_date_utc = target_date.astimezone(timezone.utc) if target_date.tzinfo else target_date.replace(tzinfo=timezone.utc)
        print(f"Upcoming moon phases for the next {args.days} days:\n")
        predictions = calc.predict_next_phases(target_date_utc, args.days)
        for pred_date, phase, percent in predictions:
            pred_local = pred_date.astimezone(timezone(timedelta(hours=calc.UTC_OFFSET)))
            print(f"{pred_local.strftime('%Y-%m-%d')}: {phase.value} ({percent:.1f}% illuminated)")

    elif args.short:
        target_date_utc = target_date.astimezone(timezone.utc) if target_date.tzinfo else target_date.replace(tzinfo=timezone.utc)
        target_date_local = target_date_utc.astimezone(timezone(timedelta(hours=calc.UTC_OFFSET)))

        phase_now, percent_now = calc.calculate_phase(target_date_utc)
        tz_name = f"UTC{'+' if calc.UTC_OFFSET >= 0 else ''}{calc.UTC_OFFSET}"
        print(f"{MOON_CHARS[phase_now]} NOW: {phase_now.value:<16s} {percent_now:5.1f}%  ({target_date_local.strftime('%b %d')})")

        phases_to_show = [
            ("Full Moon", MoonPhase.FULL_MOON),
            ("New Moon", MoonPhase.NEW_MOON),
            ("First Quarter", MoonPhase.FIRST_QUARTER),
            ("Last Quarter", MoonPhase.LAST_QUARTER),
        ]
        phase_dates = []
        for name, moon_phase in phases_to_show:
            base_date = target_date_utc
            for _ in range(3):
                phase_date = calc.get_next_phase_datetime(base_date, moon_phase)
                days = calc.days_until_phase(base_date, moon_phase)
                if days >= 0:
                    phase_dates.append((phase_date, name, moon_phase, days))
                base_date = phase_date + timedelta(hours=1)

        phase_dates.sort(key=lambda x: x[0])

        seen = set()
        for phase_date, name, moon_phase, days in phase_dates:
            if name not in seen:
                label = "today" if days == 0 else f"{days:2d} days"
                print(f"{MOON_CHARS[moon_phase]} {name:<16s} {phase_date.strftime('%b %d')}  ({label})")
                seen.add(name)
                if len(seen) >= 4:
                    break

    elif args.quarter:
        target_date_utc = target_date.astimezone(timezone.utc) if target_date.tzinfo else target_date.replace(tzinfo=timezone.utc)
        print(f"Upcoming quarter moons for the next {args.days} days:\n")
        quarter_moons = calc.predict_quarter_moons(target_date_utc, args.days)
        for q_date, phase in quarter_moons:
            q_local = q_date.astimezone(timezone(timedelta(hours=calc.UTC_OFFSET)))
            print(f"{q_local.strftime('%Y-%m-%d %H:%M')}: {phase.value} (Half Moon)")

    else:
        target_date_utc = target_date.astimezone(timezone.utc) if target_date.tzinfo else target_date.replace(tzinfo=timezone.utc)
        target_date_local = target_date_utc.astimezone(timezone(timedelta(hours=calc.UTC_OFFSET)))
        phase, percent = calc.calculate_phase(target_date_utc)
        illumination = calc.get_illumination(percent)

        tz_name = f"UTC{'+' if calc.UTC_OFFSET >= 0 else ''}{calc.UTC_OFFSET}"
        print(f"Moon Phase for {target_date_local.strftime('%Y-%m-%d %H:%M')} {tz_name}")
        print("=" * 55)
        print(f"Phase: {phase.value}")
        print(f"Illumination: {illumination:.1f}%")
        print()

        print("Upcoming Moon Phases:")
        print("-" * 55)

        phases_to_show = [
            ("Full Moon", MoonPhase.FULL_MOON),
            ("New Moon", MoonPhase.NEW_MOON),
            ("First Quarter", MoonPhase.FIRST_QUARTER),
            ("Last Quarter", MoonPhase.LAST_QUARTER),
        ]

        phase_dates = []
        for name, moon_phase in phases_to_show:
            base_date = target_date_utc
            for _ in range(3):
                phase_date = calc.get_next_phase_datetime(base_date, moon_phase)
                days = calc.days_until_phase(base_date, moon_phase)
                if days > 0:
                    phase_dates.append((phase_date, name, moon_phase, days))
                base_date = phase_date + timedelta(hours=1)

        phase_dates.sort(key=lambda x: x[0])

        future_phases = []
        seen = set()
        for phase_date, name, moon_phase, days in phase_dates:
            if name not in seen:
                future_phases.append((phase_date, name, moon_phase, days))
                seen.add(name)
                if len(future_phases) >= 4:
                    break

        for phase_date, name, moon_phase, days in future_phases:
            print(f"{name}:")
            print(f"  Date: {phase_date.strftime('%Y-%m-%d %H:%M')} {tz_name}")
            print(f"  Days until: {days}")
            print()

        print(calc.ascii_moon(percent))


if __name__ == "__main__":
    main()
