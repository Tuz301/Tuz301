---
name: verify
description: Use when a Python script in this repository was added or changed, before you say that the work is complete, or when a Power BI Python visual fails with an error.
---

# Verify the Power BI scripts

The scripts run inside a Power BI Python visual. Power BI supplies a global
DataFrame named `dataset`. `verify.py` supplies the same input with synthetic
data and runs each script from start to end. It uses a local server in place of
the OpenAI API. It sends no data out and it needs no API key.

## Procedure

Run these commands from the root of the repository:

```sh
python3 -m venv /tmp/verify-venv
/tmp/verify-venv/bin/pip install -q -r .claude/skills/verify/requirements.txt
/tmp/verify-venv/bin/python .claude/skills/verify/verify.py
```

1. Read the result of each check. The exit code is 0 only if all checks pass.
2. If a check fails, find the cause in the script. Do not change a check to get a pass.
3. If you changed a behavior that no check covers, add a check to `verify.py`.
   Make sure that the check fails without your change.
4. If a check also fails without your change, do not fix it in the same change. Report it as an existing failure.
5. Tell the user which commands you ran and the result of each check. Include failures.

## Limits

- The data is synthetic. A pass shows that the script runs. It does not show that a prediction is accurate.
- The checks use current package versions. The Power BI service has older versions. See `docs/DESIGN.md`.
- The checks read text output. They do not show that the Power BI canvas shows a result.
