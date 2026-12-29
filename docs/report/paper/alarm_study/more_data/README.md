# Second search for data (29 December 2026). The paper's own files are unchanged.

**Result: no new event.** Two open sets could be run with the unchanged plan (events and frozen "half lost, 50 %" rule imported from `../study.py`). Neither holds a hard slip.

| set run | ground | forward driving | events | calls (all with over 40 % lost) |
|---|---|---|---|---|
| Argo J8 skid-steer, 20 of 22 runs (Zenodo 10.5281/zenodo.24167489, CC BY 4.0, 3 MB; `argo.txt`) | firm concrete, slopes to about 10 degrees | 12.2 min | 0 | 7 (5.8 per 10 min); 6 of them in the first 14 s of their run |
| SPICE-HL3, Leo rover, trajectories B to E (Zenodo 10.5281/zenodo.13970077, CC BY 4.0, 69 GB whole, under 2 MB fetched; `spice.txt`) | lunar analogue | 2.5 min | 0 | 4 (16 per 10 min, on very little driving) |

Why those calls happen was not looked into. These are not dig-ins, so they count against the rule.

## What was looked at

| source | licence | size | wheel speed / independent position | soft ground | hard slips expected | state |
|---|---|---|---|---|---|---|
| Rover Mobility in a Lunar Analogue (Colorado School of Mines, 1,680 trials, slopes to 30 degrees; also motor current) | CC BY 4.0 (from its readme as the search showed it) | about 3 TB, AWS | encoders / motion capture | lunar simulant | **many: the best candidate** | **not fetched**: the storage address was not found outside its code page, which this session may not open |
| SPICE-HL3 | CC BY 4.0 | 69 GB | encoders (B to E have a single-photon camera record with odometry, A has none) / motion capture | lunar analogue | few | run, see above |
| Argo J8, firm slopes (Malaga) | CC BY 4.0 | 3 MB | encoders / 3D LiDAR | no | none | run, see above |
| Lazaro skid-steer (Zenodo 24193448) | CC BY 4.0 | 6 MB | encoders / 2D laser | no (tilted melamine board) | none | fetched, not run: only turns on the spot, the plan has no forward driving there |
| Rosario v2 (soybean field) | not read | not read | hall sensors / RTK and PPK | field soil | some possible | its file server did not answer |
| Rosario (2018) | not confirmed | not read | wheel odometry / RTK | field soil | few | not opened |
| FieldSAFE (grass mowing) | two different licences named (CC BY 4.0, CC BY-NC-SA 4.0) | not read | wheel odometry / RTK | grass, soil | none | not fetched |
| Sugar Beets 2016 (Bonn) | CC BY-SA 4.0 (search result) | very large | not confirmed | field soil | few | not fetched |
| TAIL (beach sand) | GPL-3.0 | not stated | wheel speed not confirmed / RTK | sand | some possible | downloads are share links; signals not confirmed |
| TartanDrive 2 (all-terrain vehicle) | CC BY 4.0 | very large, Google Drive | wheel RPM / GPS | mud, grass | few | not fetched |
| DLR Etna 2017, two runs of 1 km | not found on page | not found | wheel odometry / DGPS | volcanic soil | few | page opened, no direct file link |
| DLR Morocco 2018 | not found on page | not found | not confirmed | sand, dunes | unknown | page opened |
| Katwijk beach, BASEPROD (ESA) | not read | not read | wheel odometry / RTK | sand | some possible | server did not answer |
| Canadian Mars yard, Husky | not stated | not read | encoders / yes | sand | some | needs an IEEE DataPort account |
| BorealTC (Husky on snow) | listed differently in two places | not read | encoders and current / **none** | snow | cannot be scored | not used |
| Coyote 3 (Zenodo 20625085) | CC BY 4.0 | 124 GB | not confirmed | not confirmed | unknown | not fetched |
| Zenodo 7818731, Zenodo 1172620 | not read | small | no wheel slip data (GNSS in forest; touch sensors) | - | none | opened, unfit |
| M3DGR | not read | not read | wheels / RTK | wheel float, grass | some | data through links on its code page, not opened |
| DRIVE (Norlab) | not read | not read | wheels / yes | gravel, snow, ice | some | data in its code repository, not opened |
| RoBivaL, FoMo | CC BY 4.0 | - | yes / yes | yes | used | already in the paper |
| figshare (searches "wheel slip", "rover", "wheel odometry") | - | - | - | - | - | first 1,500 characters of each result list read: nothing fitting |

"Hard slips expected" is a guess from the description, not a count. "Not read" means the licence or size was not read, and must be before use.

## Again

    python3 argo_fetch.py argo_record.json FOLDER    (argo_record.json = https://zenodo.org/api/records/24167489; md5 checked against it)
    python3 argo.py FOLDER                           (argo.sha256)
    python3 spice_fetch.py . FOLDER A B C D E         (rz.py reads single files out of the large zips)
    python3 spice.py FOLDER                          (spice.sha256)
