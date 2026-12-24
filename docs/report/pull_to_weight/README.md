# Open data: how hard a stuck machine must be pulled, divided by its weight

[pull_to_weight.csv](pull_to_weight.csv): 17 published numbers. 9 are for a vehicle that is stuck, 8 for comparison: single wheels in laboratories and vehicles that roll. 9 are measured, 8 are rules of thumb. **A collection, not a survey. None is from us, and none is a small dug in rover.** The sheet that uses them: [HOW_HARD_TO_PULL.md](../HOW_HARD_TO_PULL.md), the chart: [chart.py](chart.py).

Columns with the same name mean the same as in our other two tables, the [stuck robots](../../next_version/who_gets_stuck/cases.csv) and the [small anchors](../paper/anchors_table.csv): `no`, `name`, `kind`, `state`, `mass_kg`, `mass_as_printed`, `soil`, `depth_mm`, `who`, `year`, `place_in_source`, `link`, `note`.

| New column | Meaning |
|---|---|
| `share` | pull divided by weight, level ground. Empty when the source gives only a range |
| `low_share`, `high_share` | lowest and highest value |
| `share_as_printed` | what the source prints, before our division |
| `state` | `measured` or `rule of thumb` |
| `pulls` | how many pulls, when the source says it |
| `wheels` | `locked`, `dead`, `can roll`, `driven`, `tracks driven`, `not said` |
| `stuck` | `yes` or `no`, as the source tells it. Single wheels in a laboratory are `no`: they were not dug in |
| `depth_as_printed` | how deep, in the words of the source, shortened |
| `how_measured` | the instrument, or `rule` |

`mass_kg` for one wheel is the load on that wheel. Empty = the source does not say it. Pulls that a rover club makes with [MEASURE_IT](../MEASURE_IT.md) have their own table, [club.csv](../measure_it/club.csv).
