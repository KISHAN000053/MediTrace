# Fictional demo browser regression

Run the tests locally with Python 3.12 and Chromium (Playwright driver):

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
python demo/tests/test_demo.py -v
```

Or set `CHROMIUM_BIN` to an installed Chromium-compatible browser. The tests
open the local HTML file, use only fictional labels and quantities, and check
that two consecutive dispensing records remain linked to the selected item,
an empty field does not become zero, explicit zero and reset still work,
untrusted text is rendered as text, and no ingestion claim or HTTP network
request is introduced. They do not test a medical or clinical product, any
authentication system, real patient data, or real pharmacy workflow.
