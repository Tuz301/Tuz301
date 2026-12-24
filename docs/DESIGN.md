# Design principles

## Platform retirement

Microsoft retires Python visuals in May 2027. After that date, published reports do
not show them, and new versions of Power BI Desktop do not include them. Before you
add a new script or a new type of output, ask the user where it will run after that
date. A correction to an existing script does not need this question.

## Power BI limits

| Limit | Desktop | Service |
|---|---|---|
| Run time | 5 minutes | 1 minute |
| Input data | 150,000 rows, 250 MB | 30 MB, compressed, with the script |
| Network access | Yes | No. An LLM call cannot operate. |
| Packages | All installed packages | A fixed list, for example pandas 2.2.2 and scikit-learn 1.5.0. `openai` is not in the list. |

1. Power BI supplies the input as a global DataFrame named `dataset`. Do not rename it.
2. Power BI removes duplicate rows. Add an index field to keep them.
3. A user pastes one script into one visual. Keep each script in one file, with no imports from this repository.
4. The canvas shows only a plot. It does not show text from `print`.

Sources, read on 2026-12-24:
[Python visuals](https://learn.microsoft.com/en-us/power-bi/connect-data/desktop-python-visuals),
[Python packages](https://learn.microsoft.com/en-us/power-bi/connect-data/service-python-packages-support).

## Code

1. Clean the column names before you use them. Power BI names contain spaces, units and symbols.
2. Set `random_state` in each model and each data split, so that a result is repeatable.
3. Put the values that a user can change at the top of the script.
4. For an input problem that a user can correct, give an instruction and not a stack trace.
