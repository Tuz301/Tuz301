# Threat model

This repository is public. The scripts run on the computer of the user, inside Power BI.

## Protect

| Item | Rule |
|---|---|
| Personal and health data | Do not commit it. Use synthetic data in tests, examples and screen captures. |
| Project cost and schedule data | Do not commit it. |
| API keys | Read them from environment variables. Do not write them in code or in output. |

## Threats

| Threat | Control |
|---|---|
| Document text goes to OpenAI when `OPENAI_API_KEY` is set | Do not set the key for documents that contain personal or health data. |
| A document contains instructions for the LLM | Use the answer as text only. Do not execute it. |
| A `.pkl` file runs code when it opens | Open only the files that your own run made. Do not commit `.pkl` files. |
| A plugin or package changes without notice | Pin each version. Read the changes before you change a pin. |

## Not a concern

- The scripts have no server, no sign-in and no shared state. Do not add controls for these.
- The user of the visual already has access to all the data in the report.
