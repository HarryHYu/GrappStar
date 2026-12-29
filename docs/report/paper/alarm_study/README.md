# The alarm study

**Newest: [v2/paper.pdf](v2/paper.pdf), five pages. How early can a simple slip alarm warn a robot?** 12 events that others recorded: 8 on tracks, 3 on tyres, 1 on a rope. From "half lost" to standstill 1.1 s in the middle. Speed averaged over 1 s: in time in 5 of 12. Over 0.3 s: 10 of 12, with false calls up from 3.3 to 7.1 per 10 minutes (added after the results were known). Too few events to rank rules.

Version 1 ([paper.pdf](paper.pdf), four pages) said "a wheeled robot" and "mostly too late". Two strict readers showed that both go too far; it stays here as it was.

[PLAN.md](PLAN.md) was committed before new recordings were opened. Made again:

```bash
python3 ../../../../jetson_smart/tools/fetch_slip.py F1      # FoMo, 160 MB
python3 fetch_robival.py F2                                  # RoBivaL, the few tables used, checked against robival.sha256
python3 study.py F1 F2 && node make.js                       # numpy, OpenCV; playwright for the PDF
```

Numbers: `numbers.json`, `tables.txt`. No recordings are in this project.
