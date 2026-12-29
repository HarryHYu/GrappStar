# Rovers sunk in sand: does it come out first, or tip first?

29 December 2026. **All of this is a computer simulation; nothing is built or tested.** MuJoCo moves the car; the sand is our own force law (not grains). Code: [sim/six.py](sim/six.py). Follows [ROVERS.md](ROVERS.md).

**Short answer.** How deep the wheels are changes little about **whether** it tips; what the wheels do changes much. With wheels **turning slowly** with the pull, a rover almost never tips up to 30 cm. With **locked** wheels, most tip from 18 or 30 cm on.

![What comes first](six.svg)

## The table

Line pulled level, straight ahead; height above the hard ground the wheels would stand on. **The number is the highest pull ÷ the rover's weight** until the first of the two happens; multiply by the rover's mass to get kg. "out": dragged 0.68 of the axle distance; "TIPS": goes over. 3 fillings each; depth 0 means standing on the sand, else pressed in.

| Rover | wheels deep (radii) | wheels | 8 cm | 18 cm | 30 cm | 55 cm |
|---|---|---|---|---|---|---|
| Husky A200 | 0 | roll freely | out 0.26 | out 0.26 | out 0.26 | out 0.26 |
| Husky A200 | 0 | turning slowly | out 0.09 | out 0.09 | out 0.09 | out 0.09 |
| Husky A200 | 0 | locked | out 0.88 | out 0.93 | **TIPS 0.94** | **TIPS 0.51** |
| Husky A200 | 0.4 | roll freely | out 0.65 | out 0.65 | out 0.64 | out 0.60 |
| Husky A200 | 0.4 | turning slowly | out 0.48 | out 0.48 | out 0.47 | out 0.44 |
| Husky A200 | 0.4 | locked | out 1.79 | out 1.65 | **TIPS 1.17** | **TIPS 0.62** |
| Husky A200 | 1 | roll freely | out 0.76 | out 0.76 | out 0.76 | out 0.71 |
| Husky A200 | 1 | turning slowly | out 0.59 | out 0.59 | out 0.59 | out 0.60 |
| Husky A200 | 1 | locked | out 2.47 | tips 1/3, 2.28 | **TIPS 1.49** | **TIPS 0.83** |
| TRX-4 toy car | 0 | roll freely | out 0.43 | out 0.46 | out 0.64 | **TIPS 0.36** |
| TRX-4 toy car | 0 | turning slowly | out 0.14 | out 0.14 | out 0.15 | out 0.25 |
| TRX-4 toy car | 0 | locked | out 1.89 | **TIPS 1.04** | **TIPS 0.63** | **TIPS 0.35** |
| TRX-4 toy car | 0.4 | roll freely | out 0.57 | out 0.60 | out 0.64 | **TIPS 0.36** |
| TRX-4 toy car | 0.4 | turning slowly | out 0.29 | out 0.28 | out 0.26 | out 0.35 |
| TRX-4 toy car | 0.4 | locked | out 1.92 | **TIPS 1.07** | **TIPS 0.64** | **TIPS 0.35** |
| TRX-4 toy car | 1 | roll freely | out 0.75 | out 0.77 | out 0.69 | **TIPS 0.42** |
| TRX-4 toy car | 1 | turning slowly | out 0.48 | out 0.49 | out 0.49 | out 0.37 |
| TRX-4 toy car | 1 | locked | out 1.96 | **TIPS 1.19** | **TIPS 0.72** | **TIPS 0.42** |
| Sojourner | 0 | roll freely | out 0.83 | out 0.82 | **TIPS 0.75** | **TIPS 0.52** |
| Sojourner | 0 | turning slowly | out 0.34 | out 0.34 | out 0.34 | tips 2/3, 0.46 |
| Sojourner | 0 | locked | out 1.52 | **TIPS 0.99** | **TIPS 0.75** | **TIPS 0.47** |
| Sojourner | 0.4 | roll freely | out 0.84 | out 0.83 | **TIPS 0.74** | **TIPS 0.52** |
| Sojourner | 0.4 | turning slowly | out 0.34 | out 0.34 | out 0.34 | tips 2/3, 0.46 |
| Sojourner | 0.4 | locked | out 1.55 | **TIPS 0.99** | **TIPS 0.75** | **TIPS 0.47** |
| Sojourner | 1 | roll freely | out 0.86 | out 0.85 | **TIPS 0.74** | **TIPS 0.52** |
| Sojourner | 1 | turning slowly | out 0.41 | out 0.39 | out 0.36 | tips 2/3, 0.46 |
| Sojourner | 1 | locked | out 1.59 | **TIPS 1.00** | **TIPS 0.75** | **TIPS 0.50** |
| Open Source Rover | 0 | roll freely | out 0.47 | out 0.48 | tips 1/3, 0.59 | **TIPS 0.46** |
| Open Source Rover | 0 | turning slowly | out 0.16 | out 0.16 | out 0.16 | out 0.19 |
| Open Source Rover | 0 | locked | out 1.82 | **TIPS 1.28** | **TIPS 0.83** | **TIPS 0.46** |
| Open Source Rover | 0.4 | roll freely | out 0.58 | out 0.60 | tips 1/3, 0.68 | **TIPS 0.47** |
| Open Source Rover | 0.4 | turning slowly | out 0.29 | out 0.28 | out 0.26 | tips 1/3, 0.23 |
| Open Source Rover | 0.4 | locked | out 1.86 | **TIPS 1.29** | **TIPS 0.85** | **TIPS 0.48** |
| Open Source Rover | 1 | roll freely | out 0.75 | out 0.77 | tips 1/3, 0.83 | **TIPS 0.47** |
| Open Source Rover | 1 | turning slowly | out 0.48 | out 0.48 | out 0.47 | tips 2/3, 0.50 |
| Open Source Rover | 1 | locked | out 2.01 | **TIPS 1.36** | **TIPS 0.89** | **TIPS 0.49** |
| Leo Rover | 0 | roll freely | out 0.35 | out 0.36 | out 0.42 | **TIPS 0.30** |
| Leo Rover | 0 | turning slowly | out 0.11 | out 0.11 | out 0.11 | out 0.13 |
| Leo Rover | 0 | locked | out 1.44 | **TIPS 0.91** | **TIPS 0.55** | **TIPS 0.30** |
| Leo Rover | 0.4 | roll freely | out 0.55 | out 0.57 | out 0.58 | **TIPS 0.30** |
| Leo Rover | 0.4 | turning slowly | out 0.31 | out 0.31 | out 0.30 | tips 1/3, 0.32 |
| Leo Rover | 0.4 | locked | out 1.74 | **TIPS 0.98** | **TIPS 0.59** | **TIPS 0.31** |
| Leo Rover | 1 | roll freely | out 0.75 | out 0.75 | **TIPS 0.63** | **TIPS 0.30** |
| Leo Rover | 1 | turning slowly | out 0.52 | out 0.52 | out 0.54 | **TIPS 0.33** |
| Leo Rover | 1 | locked | **TIPS 2.23** | **TIPS 1.06** | **TIPS 0.62** | **TIPS 0.32** |
| Student rover, arm folded | 0 | roll freely | out 0.51 | out 0.52 | out 0.54 | tips 2/3, 0.77 |
| Student rover, arm folded | 0 | turning slowly | out 0.18 | out 0.18 | out 0.18 | out 0.18 |
| Student rover, arm folded | 0 | locked | out 1.90 | out 1.63 | **TIPS 1.26** | **TIPS 0.79** |
| Student rover, arm folded | 0.4 | roll freely | out 0.60 | out 0.60 | out 0.62 | tips 2/3, 0.77 |
| Student rover, arm folded | 0.4 | turning slowly | out 0.28 | out 0.28 | out 0.27 | out 0.25 |
| Student rover, arm folded | 0.4 | locked | out 1.99 | tips 1/3, 1.65 | **TIPS 1.27** | **TIPS 0.79** |
| Student rover, arm folded | 1 | roll freely | out 0.77 | out 0.77 | out 0.79 | tips 2/3, 0.81 |
| Student rover, arm folded | 1 | turning slowly | out 0.47 | out 0.47 | out 0.46 | out 0.45 |
| Student rover, arm folded | 1 | locked | out 2.21 | tips 1/3, 1.71 | **TIPS 1.32** | **TIPS 0.83** |

## The outlines, and what is assumed

| Rover | axle distance / nose ahead / nose height / wheel, cm | from |
|---|---|---|
| Husky A200 | 51.2 / 23.9 / 13 / 33\* | [Clearpath manual](https://docs.clearpathrobotics.com/docs_robots/outdoor_robots/husky/a200/user_manual_husky), opened |
| TRX-4 toy car | 32.4 / 13.1 / 8 / 11.5\* | [Traxxas](https://traxxas.com/trx-4-land-rover-defender-82256-4), opened |
| Leo Rover | 29.5 / 6.45 / 10.8 / 12.5 | [Fictionlab specification](https://docs.fictionlab.pl/leo-rover/documentation/specification) and [wheels](https://docs.fictionlab.pl/leo-rover/documentation/leo-rover-wheels), opened; its overview page gives slightly other sizes |
| Sojourner | 55\* / 6.5\* / 17 / 13 | [Wilcox and Nguyen](https://www-robotics.jpl.nasa.gov/media/documents/ICESpaper.pdf), [PDS](https://pds.nasa.gov/data/mpfr-m-apxs-2-edr-v1.0/mprv_0001/document/insthost.htm), opened |
| Open Source Rover | 45\* / 8\* / 12\* / 15\* | footprint 61 x 30.5 cm of the base model: [New Atlas](https://newatlas.com/jpl-open-source-rover-project/55774/), opened |
| Student rover (USU SOPHIA), arm folded | 80\* / 5\* / 30\* / 25\* | [size and mass](https://engineering.usu.edu/mae/students/senior-projects/fall2024-spring2025/projects/usu-mars-rover-2025-sophia), opened; nothing else is stated |

\* = our assumption. The nose is (length - axle distance) / 2. **The farm robot of ROVERS.md is replaced by the Leo Rover:** on opening its pages, the 48 inch figure turned out to be only an example, and the clearance page now redirects elsewhere. The delivery robot's size is confirmed (697 x 569 x 571 mm, 35 kg, [Wevolver](https://wevolver.com/specs/starship-technologies-starship-robot)), but no axle distance, so it stays without a verdict.

## Trust least

A pressed hole (no heap, no track). The nose does not weigh anything. "Turning slowly" assumes motors that hold a slow speed under load. Balance point in the middle.
