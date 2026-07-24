import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OvnSektion:
    ramp_rate: int
    target_temp: int
    hold_minutes: int
    beskrivelse: str

    def output_values(self) -> tuple[int, int, int]:
        return self.ramp_rate, self.target_temp, self.hold_minutes


def round_to_int(value: float) -> int:
    """Afrund et positivt tal til nærmeste hele tal (0,5 rundes op)."""
    if not math.isfinite(value) or value < 0:
        raise ValueError("Værdien skal være et endeligt, positivt tal.")
    return int(value + 0.5)


def hours_to_minutes(hours: float) -> int:
    if not math.isfinite(hours) or hours < 0:
        raise ValueError("Tid skal være et endeligt tal og må ikke være negativ.")
    return round_to_int(hours * 60)


def calculate_ramp_rate(start_temp: int, target_temp: int, ramp_hours: float) -> int:
    """Beregn en positiv ramp-rate som et helt antal °C/time."""
    if not math.isfinite(ramp_hours) or ramp_hours <= 0:
        raise ValueError("Rampetid skal være et endeligt tal større end 0.")
    temperature_diff = abs(target_temp - start_temp)
    return round_to_int(temperature_diff / ramp_hours)


def serialize_schedule(sections: list[OvnSektion]) -> str:
    values: list[str] = []
    for section in sections:
        values.extend(str(value) for value in section.output_values())
    return "\n".join(values) + "\n"


def parse_float(value: str) -> float:
    return float(value.strip().replace(",", "."))


def read_float(
    prompt: str,
    *,
    minimum: float | None = None,
    strictly_positive: bool = False,
) -> float:
    while True:
        try:
            value = parse_float(input(prompt))
        except ValueError:
            print("Ugyldigt tal. Brug fx 2,5 eller 2.5.")
            continue

        if not math.isfinite(value):
            print("Værdien skal være et almindeligt, endeligt tal.")
            continue
        if strictly_positive and value <= 0:
            print("Værdien skal være større end 0.")
            continue
        if minimum is not None and value < minimum:
            print(f"Værdien skal være mindst {minimum:g}.")
            continue
        return value


def read_int(prompt: str, *, minimum: int | None = None) -> int:
    while True:
        raw_value = input(prompt).strip()
        try:
            value = int(raw_value)
        except ValueError:
            print("Ugyldigt heltal. Brug kun hele tal.")
            continue

        if minimum is not None and value < minimum:
            print(f"Værdien skal være mindst {minimum}.")
            continue
        return value


def read_yes_no(prompt: str) -> bool:
    while True:
        answer = input(prompt).strip().lower()
        if answer in {"ja", "j"}:
            return True
        if answer in {"nej", "n"}:
            return False
        print("Svar venligst ja eller nej.")


def is_valid_filename(filename: str) -> bool:
    if not filename or filename in {".", ".."}:
        return False
    if "/" in filename or "\\" in filename:
        return False
    # Ovnprogrammet kræver et filnavn helt uden extension.
    if "." in filename:
        return False
    return True


def read_filename() -> Path:
    while True:
        filename = input("\nHvad skal filen hedde (uden extension)? ").strip()
        if not is_valid_filename(filename):
            print("Filnavnet skal være uden punktum, extension og mappesti.")
            continue

        path = Path(filename)
        if path.exists() and not read_yes_no(
            f"Filen '{filename}' findes allerede. Overskriv den? (ja/nej): "
        ):
            continue
        return path


def print_preview(sections: list[OvnSektion], total_time: float) -> None:
    print("\nKontrollér ovnkurven før den gemmes:")
    for index, section in enumerate(sections, start=1):
        print(f"  {index}. {section.beskrivelse}")
        print(
            "     Output: "
            f"{section.ramp_rate}, {section.target_temp}, {section.hold_minutes}"
        )
    print(f"\nSamlet tid: {total_time:.2f} timer.")


def build_schedule() -> tuple[list[OvnSektion], float]:
    delayed_start_hours = read_float(
        "Hvor lang tid (i timer) for forskudt start? (0 = ingen): ",
        minimum=0,
    )
    current_temp = read_int(
        "Indtast starttemperatur. Den temperatur som omgiver ovnen inden start (°C): "
    )
    num_steps = read_int("Hvor mange steps vil du indtaste? ", minimum=1)

    sections: list[OvnSektion] = []
    total_time = 0.0

    if delayed_start_hours > 0:
        delayed_minutes = hours_to_minutes(delayed_start_hours)
        sections.append(
            OvnSektion(
                ramp_rate=9999,
                target_temp=3,
                hold_minutes=delayed_minutes,
                beskrivelse=f"Forskudt start i {delayed_minutes} minutter",
            )
        )
        total_time += delayed_start_hours

    for step_number in range(1, num_steps + 1):
        print(f"\n--- Step {step_number} ---")
        ramp_time_hours = read_float(
            "Hvor lang tid (i timer) til at nå temperaturen? ",
            strictly_positive=True,
        )
        target_temp = read_int("Hvad er sluttemperaturen (°C)? ")
        hold_time_hours = read_float(
            "Hvor lang holdetid (i timer) ved denne temperatur? ",
            minimum=0,
        )

        ramp_rate = calculate_ramp_rate(
            current_temp,
            target_temp,
            ramp_time_hours,
        )
        hold_minutes = hours_to_minutes(hold_time_hours)
        direction = "opvarmning" if target_temp >= current_temp else "nedkøling"

        sections.append(
            OvnSektion(
                ramp_rate=ramp_rate,
                target_temp=target_temp,
                hold_minutes=hold_minutes,
                beskrivelse=(
                    f"{direction.capitalize()} fra {current_temp} °C til "
                    f"{target_temp} °C ved {ramp_rate} °C/time; "
                    f"hold {hold_minutes} minutter"
                ),
            )
        )
        total_time += ramp_time_hours + hold_time_hours
        current_temp = target_temp

    if read_yes_no("\nSkal der være afkøling før støbning? (ja/nej): "):
        cooling_temp = read_int("Hvilken temperatur skal der køles til? ")
        cooling_hold_hours = read_float(
            "Hvor lang holdetid (i timer) ved den temperatur? ",
            minimum=0,
        )
        cooling_rate = 100
        cooling_time = abs(cooling_temp - current_temp) / cooling_rate
        cooling_hold_minutes = hours_to_minutes(cooling_hold_hours)

        sections.append(
            OvnSektion(
                ramp_rate=cooling_rate,
                target_temp=cooling_temp,
                hold_minutes=cooling_hold_minutes,
                beskrivelse=(
                    f"Afkøling fra {current_temp} °C til {cooling_temp} °C "
                    f"ved {cooling_rate} °C/time; hold "
                    f"{cooling_hold_minutes} minutter"
                ),
            )
        )
        total_time += cooling_time + cooling_hold_hours

    return sections, total_time


def main() -> None:
    print("Velkommen til ovn_script!")
    try:
        sections, total_time = build_schedule()
        print_preview(sections, total_time)

        if not read_yes_no("\nVil du gemme denne ovnkurve? (ja/nej): "):
            print("Ovnkurven blev ikke gemt.")
            return

        path = read_filename()
        path.write_text(serialize_schedule(sections), encoding="utf-8")
    except (KeyboardInterrupt, EOFError):
        print("\nProgrammet blev afbrudt. Ingen fil blev gemt.")
        return
    except OSError as error:
        print(f"\nFilen kunne ikke gemmes: {error}")
        return

    print(f"\nData gemt i filen '{path.name}' uden fil-endelse.")


if __name__ == "__main__":
    main()
