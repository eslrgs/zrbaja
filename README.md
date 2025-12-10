# Baja California Zircon Analysis

Python code for analyzing zircon U-Pb age data from Baja California (2018-2022).

## Structure

```
zrbaja/
├── processing.py    # Load data, export MDA/KDE/age proportions
├── plotting.py      # KDE plots, age proportions, MDA ranges
└── main.py          # Full analysis
```

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for dependency management.

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync
```

## Usage

Run the full analysis:
```bash
uv run ./src/zrbaja/main.py
```

Or use the Jupyter notebook:
`notebooks/zrbaja.ipynb`

## Output

Results saved to `Output/` (following `detritalpy` convention):
- `mda_2018_2022.csv` - Maximum depositional ages
- `kde_2018_2022.csv` - KDE distributions
- `age_proportions_2018_2022.csv` - Age proportions by time bin
