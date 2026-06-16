Trello Selenium tests
=====================

End-to-end UI tests for Trello (trello.com), written with Selenium WebDriver
driven by pytest, structured as a Page Object Model (POM).

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"        # runtime + dev deps (pinned in pyproject.toml)
# or: pip install -r requirements.txt
```

Selenium 4's built-in Selenium Manager downloads the matching browser driver
automatically, so no `geckodriver`/`chromedriver` needs to be on `PATH`.

Credentials are resolved by the root `conftest.py`, in order:
1. Environment variables `TRELLO_EXISTING_LOGIN`, `TRELLO_EXISTING_PASSWORD`,
   `TRELLO_NOT_EXISTING_LOGIN`, `TRELLO_NOT_EXISTING_PASSWORD` (used in CI).
2. `data/config.json` (local; **gitignored** — copy `data/config.example.json`).

## Commands

```bash
pytest                                  # full suite
pytest -m login_failed                  # negative login path (unattended, reliable)
TRELLO_RUN_AUTH=1 pytest -m e2e         # happy path (handle the emailed OTP by hand)
BROWSER=firefox pytest                  # run on Firefox (default: chrome)
HEADLESS=1 pytest                       # headless
ruff check . && ruff format --check . && mypy pages tests conftest.py   # lint + types
```

## Important: Atlassian MFA gates the happy path

Logging in triggers an Atlassian email one-time code (MFA) that cannot be
completed unattended, so `test_login_success`/`test_logout` are **skipped
unless `TRELLO_RUN_AUTH=1`**. `test_login_fail` (negative path) runs fully
unattended and is the suite's reliable green test.

## Architecture

- `pages/base_page.py` — `BasePage(driver)`: thin Selenium wrappers
  (`element`, `elements`, `type`, `click`, `get_input_value`, ...).
- `pages/{welcome,login,boards,after_logout}_page.py` — one class per screen,
  each exposing `is_opened()` plus actions; pages return values, never assert.
- `pages/locators.py` — `(By, value)` selectors; prefers stable
  `name`/`id`/`data-testid`/role over hashed classes.
- `pages/objects/user.py` — `User` is a pure `@dataclass`; credentials come
  from fixtures, not from disk.

pytest config (markers, `pythonpath`, report) lives in `pyproject.toml`.
