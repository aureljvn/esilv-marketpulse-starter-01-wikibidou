# MarketPulse - Team wikibidou

ESILV A4 - Python, Git, Linux (MESIFI472326).
Team repository forked from [tawounfouet/esilv-marketpulse](https://github.com/tawounfouet/esilv-marketpulse).

MarketPulse compares one instrument with its benchmark over the same period, from several provider stages, and shows the same result in the terminal and in a Dash dashboard.

## Market

| Role | Ticker | Name |
|---|---|---|
| Instrument | AAPL | Apple Inc. |
| Benchmark | SP500 | S&P 500 |

- Lookback: 1 month
- Interval: Daily
- Results: period return of each series, relative performance (percentage points), base-100 comparison

## Provider

Default: **Bloomberg stage - APPROVED_SAMPLE**.
Data comes from the instructor-approved fixture `data/sample/bloomberg_reference_sample.json`.
Live Bloomberg connectivity is **not** demonstrated.

The source is selected with `DATA_SOURCE` in `src/main.py`:

| DATA_SOURCE | Provider | Requirement |
|---|---|---|
| `bloomberg` (default) | Bloomberg stage, APPROVED_SAMPLE | none |
| `yahoo` | Yahoo Finance via yfinance | internet access |
| `csv` | Local sample files | none |

Identifier mapping: AAPL -> `AAPL US Equity` (Bloomberg) / `AAPL` (Yahoo), SP500 -> `SPX Index` (Bloomberg) / `^GSPC` (Yahoo). See `docs/BLOOMBERG_FIELD_MAPPING.md`.

## Installation

Python 3.10+ is required.

```bash
git clone https://github.com/aureljvn/esilv-marketpulse-starter-01-wikibidou.git
cd esilv-marketpulse-starter-01-wikibidou
python -m pip install -r requirements.txt
```

Direct dependencies: `yfinance`, `dash`, `plotly`.

## Run

Terminal:

```bash
python src/main.py
```

Dashboard (then open http://127.0.0.1:8050 in a browser, Ctrl + C to stop):

```bash
python src/dashboard.py
```

## Architecture

```text
providers/ (yahoo, bloomberg)  ->  canonical rows
analytics.py                   ->  alignment, period return, base 100, relative performance
main.py build_market_snapshot  ->  one shared result
main.py main() / dashboard.py  ->  terminal / Dash presentation
```

`analytics.py` contains no provider identifier. `dashboard.py` calls no provider and contains no formula.

## Continuous integration and releases

Every pull request and every push (except on `main`) runs `.github/workflows/ci.yml`:

1. `lint`: `ruff check .` and `ruff format --check .`
2. `test`: `pytest -q`, only if `lint` is green (`needs: lint`)

Each merge into `main` runs `.github/workflows/release.yml`: it calls the same CI, then
`scripts/next_version.sh` computes the next version from the Conventional Commit messages
since the last tag, and an annotated tag is pushed:

| Commit / PR title starts with | Bump | Example |
|---|---|---|
| `fix:` | PATCH | v0.2.0 -> v0.2.1 |
| `feat:` | MINOR | v0.1.0 -> v0.2.0 |
| `feat!:` or `BREAKING CHANGE` | MAJOR | v0.2.1 -> v1.0.0 |
| `docs:`, `test:`, `ci:`, `chore:` | none | no tag |

`main` is protected: a pull request with green `lint` and `test` checks is required to merge.
PRs are merged with "Squash and merge", so the PR title becomes the commit message on `main`.

Run the checks locally:

```bash
python -m pip install -r requirements.txt
ruff check . && ruff format --check .
pytest -q
```

## Environment constraints

- Bloomberg LIVE is not available outside the authorized classroom environment; the default run uses APPROVED_SAMPLE.
- `DATA_SOURCE = "yahoo"` needs internet access; Yahoo values change with the retrieval date.

## Evidence

- `rendu-TP/TP_Aurelien`, `rendu-TP/TP_Come`, `rendu-TP/TP_Gabin`: TD submissions per student
- `evidence/checkpoint-a/`, `evidence/checkpoint-b/`, `evidence/checkpoint-c/`: checkpoint evidence per GitHub username

## Team

| Name | GitHub |
|---|---|
| Côme Leblois | @sawee4 |
| Aurélien Juvin | @aureljvn |
| Gabin Poyet Poullet | @gabinpp3108 |
