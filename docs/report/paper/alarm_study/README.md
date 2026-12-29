# The alarm study

**[paper.pdf](paper.pdf), 4 pages: how early can a simple slip alarm warn a wheeled robot? On public records: mostly too late.** 12 events; "half lost" to standstill 1.1 s in the middle. Too few events to rank rules.

[PLAN.md](PLAN.md) was committed before new recordings were opened. Made again:

```bash
python3 ../../../../jetson_smart/tools/fetch_slip.py F1      # FoMo, 160 MB
python3 fetch_robival.py F2                                  # RoBivaL, the few tables used, checked against robival.sha256
python3 study.py F1 F2 && node make.js                       # numpy, OpenCV; playwright for the PDF
```

Numbers: `numbers.json`, `tables.txt`. No recordings are in this project.
