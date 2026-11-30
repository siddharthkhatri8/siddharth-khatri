Siddharth Khatri  
1272250363@mitwpu.edu.in  
Video: https://drive.google.com/file/d/1LldlCdCGBlBXZG6lt4Hcnx8315SFoxQO/view?usp=sharing  
Run: python checker.py /path/to/extracted_data_pack

# Weather Network Data Quality Audit

An evidence-led checker for the Ridgeline Schools Weather Network assignment. It reads the extracted data pack, checks station metadata, weather observations, timestamps and GPS RMC clock agreement, then writes `flags.csv` in the current working directory.

## Setup

Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

From the repository root, run:

```bash
python checker.py /path/to/extracted_data_pack
```

Replace `/path/to/extracted_data_pack` with the location of your extracted data pack. For example, on my computer:

```bash
python checker.py '/Users/sidddharthkhatri/Desktop/ridgeline_data_pack (2)'
```

## Checks performed

- Required file, metadata-column and weather-column validation.
- Duplicate logger timestamps and missing expected timestamps at the station's configured cadence.
- Broad physical plausibility checks for humidity, pressure, wind, rain and irradiance.
- Common temperature sentinel values (-40 and 85°C), treated separately from ordinary extremes.
- Sustained near-saturation humidity, flagged for inspection rather than automatic rejection.
- GPS RMC sentence time/date compared with logger timestamps.
- Maintenance-note cues for pressure-board replacement, anemometer replacement, radiation-shield changes and rain-gauge obstruction.

## Output

The checker writes `flags.csv` in the current working directory with these columns:

`station_id, channel, start_utc, end_utc, issue, action, note`

Actions mean:

- `exclude`: Do not use the affected channel or interval until the issue is resolved.
- `correct`: Apply only when a defensible correction method and reference are available.
- `keep`: Retain the observations, but preserve the quality caveat for interpretation.

## Tests

Run the tests from the repository root:

```bash
pytest -q
```
