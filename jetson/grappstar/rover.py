"""Rover drive hook. The rover's drive train and its controller are not known yet, so the
mission never drives the rover itself unless a RoverDrive subclass says it can.

Before the first pull the mission calls tow_start(), then tow_assist() each time the line has reached the tension limit.
The default OperatorRover asks the operator to drive the rover by hand (RC transmitter or whatever drives it today): the
wheels turn slowly WHILE the winch winds. How much that helps nobody has measured (docs/rover/ROVER_FIT.md 5.3b). Not
faster than the line comes in (about 5 cm a second), or the line goes slack and gets under a wheel. One person watches the
rear wheels: nothing on board feels the rover tip.

To automate later: subclass RoverDrive, implement drive(speed, seconds) and stop() for the real drive (for example a
serial motor controller), set can_drive = True, and pass it to the App (app.App(rover=MyRover())).
"""
from __future__ import annotations

from typing import Optional


WATCH = "One person watches only the rear wheels. They lift: STOP."


class RoverDrive:
    can_drive = False
    name = "none"

    def drive(self, speed: float, seconds: float) -> None:
        """speed -1..1 (positive = toward the dart). Blocks for seconds, then stops."""
        raise NotImplementedError("no rover drive interface: drive by hand")

    def stop(self) -> None:
        pass

    def tow_start(self, mission, max_n: float) -> str:
        """Called once before the first pull, max_n = the most it will pull. Return "go", "done" (no tow, let the dart go)
        or "abort"."""
        cfg = getattr(mission, "cfg", None)
        untested = (f" The tipping test is missing: {cfg.untested_tow_n:g} N is the most until it is done."
                    if cfg is not None and not getattr(cfg, "tip_pull_n", 0.0) else "")
        c = mission.ask(f"The line pulls next, with {max_n:g} N at most.{untested}\n"
                        "1. Take the rover's controls in your hand, then press Start pulling.\n"
                        "2. Turn the wheels slowly while the line winds in. It helps; how much, we measure.\n"
                        "3. Toward the dart, not faster than the line (about 5 cm each second): a slack line gets under a wheel.\n"
                        f"4. {WATCH}", ["Start pulling", "Let the dart go", "Abort"])
        return {"Start pulling": "go", "Let the dart go": "done"}.get(c, "abort")

    def tow_assist(self, mission, tension_n: Optional[float]) -> str:
        """Called with the line held at the limit. Return "slack" (take up line again), "done" (rover free) or
        "abort"."""
        t = f"{tension_n:.0f} N" if tension_n is not None else "the limit"
        soft = ("\nNever drive away from the dart: its arms may stand half way."
                if (getattr(mission, "shot", None) or {}).get("pull_cap_n") else "")
        c = mission.ask(f"Line is holding at {t}, the motor is off.\n"
                        "Not free yet: start the wheels slowly and press Take up slack at once. Turn the wheels slowly while the "
                        "line winds in, not faster than the line.\n"
                        f"Free: stop the wheels and press Rover free.\n{WATCH}{soft}",
                        ["Take up slack", "Rover free", "Abort"])
        return {"Take up slack": "slack", "Rover free": "done"}.get(c, "abort")


class OperatorRover(RoverDrive):
    name = "operator"


class AutoRover(RoverDrive):
    """Template for a drivable rover: drives forward a little each time the line holds, a fixed number of times. (Better, once
    the drive is known: wheels that turn at 5 cm/s while the winch winds.)"""
    can_drive = True
    name = "auto"

    def __init__(self, speed: float = 0.3, step_s: float = 1.0, max_steps: int = 10):
        self.speed, self.step_s, self.max_steps, self.steps = speed, step_s, max_steps, 0

    def tow_start(self, mission, max_n):
        return "go"

    def tow_assist(self, mission, tension_n):
        if self.steps >= self.max_steps:
            return "done"
        self.steps += 1
        self.drive(self.speed, self.step_s)
        return "slack"
