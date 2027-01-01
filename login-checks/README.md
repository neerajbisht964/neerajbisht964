# SauceDemo login checks

Three independent browser tests for the public [SauceDemo practice shop](https://www.saucedemo.com/). Each test opens a fresh Chromium context. The script reads the shared demo password displayed on the login page. No personal account or credentials are needed.

## Run locally

Use Python 3.11 or 3.12 with internet access. Download this folder and open a terminal in the directory containing `test_login.py`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "playwright>=1.46,<2"
python -m playwright install chromium
python test_login.py
```

On Windows, use `py -m venv .venv` and `.venv\Scripts\activate.bat` in Command Prompt for the first two steps. On a fresh Linux installation, use `python -m playwright install --with-deps chromium` if system libraries are missing.

## Expected results

| Case | Check |
| --- | --- |
| Standard user | The browser reaches inventory.html, shows Products and displays at least one item. |
| Locked account | The form stays visible and shows “Epic sadface: Sorry, this user has been locked out.” |
| Incorrect password | The form stays visible and shows “Epic sadface: Username and password do not match any user in this service”. |

Both negative cases also require the inventory list to be absent. A successful run prints `Ran 3 tests` and `OK`. A failed check returns a nonzero exit status. If setup fails, first verify that the practice site loads and displays its demo credentials.

Only the login flow is automated here. The tests use the practice accounts supplied by Sauce Labs. ChatGPT assisted with the test implementation and documentation.
