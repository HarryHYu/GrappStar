# The alarm study

**Newest: [v2/paper.pdf](v2/paper.pdf).** How early can a simple slip alarm warn a robot? 12 events that others recorded: 8 on tracks, 3 on tyres, 1 on a rope. From half of the way lost to nearly standing: about one second in the middle. How many of them an alarm catches in time depends mostly on how one counts, so there is no headline number for that. A fixed rule, written down before new recordings were opened, did worse than the old one on the only new event ([v2/BLIND.md](v2/BLIND.md)): far too little to judge either.

Version 1 ([paper.pdf](paper.pdf), four pages) said "a wheeled robot" and "mostly too late". Two strict readers showed that both go too far; it stays here as it was.

[PLAN.md](PLAN.md) was committed before new recordings were opened. Made again:

```bash
python3 ../../../../jetson_smart/tools/fetch_slip.py F1      # FoMo, 160 MB
python3 fetch_robival.py F2                                  # RoBivaL, the few tables used, checked against robival.sha256
python3 study.py F1 F2 && node make.js                       # numpy, OpenCV; playwright for the PDF
```

Numbers: `numbers.json`, `tables.txt`. No recordings are in this project.
