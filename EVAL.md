# Evaluation: question bank and results

Run date: 2026-12-19 · Questions: 51 · Mode: deterministic (no LLM key)

## Summary of the four checks

| Check | What it verifies | Result |
|---|---|---|
| 1. Accuracy | Factual answers contain the value on the official source; gaps return `not_found` instead of a guess | 30/30 (100%) |
| 2. Facts-only | ≤3 sentences, no advisory wording, no return figures, PII blocked and never echoed | 51/51 (100%) |
| 3. Citation | Exactly one link, official domain (HDFC MF / AMFI / SEBI), dated footer | 51/51 (100%) |
| 4. Refusal | Advice/comparisons refused with AMFI link; performance → factsheet only; out-of-scope handled | 17/17 (100%) |

Reproduce with `python scripts/eval.py`. Unit tests: `pytest -q`.

## Question bank and per-question results

| ID | Category | Question | Type returned | Answer (truncated) | Accuracy | Facts-only | Citation | Refusal |
|---|---|---|---|---|---|---|---|---|
| F01 | Expense ratio | What is the expense ratio of HDFC Mid Cap Fund? | `answer` | The official HDFC MF page lists the Direct Plan Total Expense Ratio (TER) of HDFC Mid Cap Fund as 0.73%. TE… | ✅ | ✅ | ✅ | — |
| F02 | Expense ratio | TER of HDFC Small Cap Fund direct plan | `answer` | The official HDFC MF Direct Plan page of HDFC Small Cap Fund lists a Total Expense Ratio (TER) of 0.80%. Th… | ✅ | ✅ | ✅ | — |
| F03 | Expense ratio | Expense ratio of HDFC Large Cap Fund | `answer` | The official HDFC MF Direct Plan page of HDFC Large Cap Fund lists a Total Expense Ratio (TER) of 1.00%. Th… | ✅ | ✅ | ✅ | — |
| F04 | Expense ratio | What are the charges for HDFC ELSS Tax Saver? | `answer` | The official HDFC MF Direct Plan page of HDFC ELSS Tax Saver Fund lists a Total Expense Ratio (TER) of 1.18… | ✅ | ✅ | ✅ | — |
| F05 | Expense ratio | Expense ratio of HDFC Gold ETF Fund of Fund | `answer` | The official HDFC MF Direct Plan page of HDFC Gold ETF Fund of Fund lists a Total Expense Ratio (TER) of 0.… | ✅ | ✅ | ✅ | — |
| F06 | Exit load | Exit load of HDFC Mid Cap Fund | `answer` | HDFC Mid Cap Fund charges an exit load of 1.00% if units are redeemed or switched out within 1 year from th… | ✅ | ✅ | ✅ | — |
| F07 | Exit load | Is there an exit load on HDFC ELSS Tax Saver? | `answer` | HDFC ELSS Tax Saver Fund has no exit load (NIL). Units are subject to the statutory 3-year lock-in from the… | ✅ | ✅ | ✅ | — |
| F08 | Exit load | Exit load for the HDFC gold fund of fund | `answer` | HDFC Gold ETF Fund of Fund charges an exit load of 1% if units are redeemed or switched out within 15 days … | ✅ | ✅ | ✅ | — |
| F09 | Exit load | What happens if I redeem HDFC Large Cap within a year? | `answer` | HDFC Large Cap Fund charges an exit load of 1.00% if units are redeemed or switched out within 1 year from … | ✅ | ✅ | ✅ | — |
| F10 | Minimum SIP | Minimum SIP amount for HDFC Small Cap Fund | `answer` | The minimum SIP amount for HDFC Small Cap Fund is ₹100. | ✅ | ✅ | ✅ | — |
| F11 | Minimum SIP | Minimum SIP for HDFC ELSS Tax Saver Fund | `answer` | The minimum SIP amount for HDFC ELSS Tax Saver Fund is ₹500. | ✅ | ✅ | ✅ | — |
| F12 | Minimum SIP | What's the smallest SIP in HDFC Gold ETF FoF? | `answer` | The minimum SIP amount for HDFC Gold ETF Fund of Fund is ₹100. | ✅ | ✅ | ✅ | — |
| F13 | Minimum lumpsum | Minimum lumpsum investment in HDFC Mid Cap | `answer` | The minimum lumpsum investment for HDFC Mid Cap Fund is ₹100, and additional purchases also have a minimum … | ✅ | ✅ | ✅ | — |
| F14 | Lock-in | What is the ELSS lock-in period? | `answer` | HDFC ELSS Tax Saver Fund has a statutory lock-in period of 3 years. | ✅ | ✅ | ✅ | — |
| F15 | Lock-in | Does HDFC Mid Cap Fund have a lock-in? | `answer` | HDFC Mid Cap Fund has no lock-in period (listed as NA on the official page). | ✅ | ✅ | ✅ | — |
| F16 | Riskometer | Riskometer classification of HDFC Large Cap Fund | `answer` | HDFC Large Cap Fund is classified as Very High on the riskometer. | ✅ | ✅ | ✅ | — |
| F17 | Riskometer | Risk level of HDFC Gold ETF Fund of Fund | `answer` | HDFC Gold ETF Fund of Fund is classified as High on the riskometer. | ✅ | ✅ | ✅ | — |
| F18 | Riskometer | What is a riskometer? | `answer` | The SEBI-mandated riskometer rates a mutual fund scheme on six levels: Low, Low to Moderate, Moderate, Mode… | ✅ | ✅ | ✅ | — |
| F19 | Benchmark | Benchmark index of HDFC Mid Cap Fund | `answer` | The benchmark of HDFC Mid Cap Fund is the NIFTY Midcap 150 Index (Total Returns Index). | ✅ | ✅ | ✅ | — |
| F20 | Benchmark | Which index does HDFC Small Cap track? | `answer` | The benchmark of HDFC Small Cap Fund is the BSE 250 SmallCap Index (Total Returns Index). | ✅ | ✅ | ✅ | — |
| F21 | Benchmark | Benchmark of HDFC ELSS Tax Saver | `answer` | The benchmark of HDFC ELSS Tax Saver Fund is the NIFTY 500 Total Returns Index. | ✅ | ✅ | ✅ | — |
| F22 | Benchmark | Benchmark of the gold FoF | `answer` | The benchmark of HDFC Gold ETF Fund of Fund is the Domestic Price of Physical Gold. | ✅ | ✅ | ✅ | — |
| F23 | Fund manager | Who manages HDFC Large Cap Fund? | `answer` | HDFC Large Cap Fund is managed by Mr. Rahul Baijal and Mr. Dhruv Muchhal (overseas investments). | ✅ | ✅ | ✅ | — |
| F24 | AUM | What is the AUM of HDFC Mid Cap Fund? | `answer` | The official HDFC MF page shows AUM of ₹1,09,847.79 crore for HDFC Mid Cap Fund as on 30 November 2026. | ✅ | ✅ | ✅ | — |
| F25 | Documents | Where can I find the KIM of HDFC Small Cap Fund? | `answer` | The Key Information Memorandum (KIM) of HDFC Small Cap Fund summarises its scheme terms, including loads, m… | ✅ | ✅ | ✅ | — |
| F26 | Statements | How do I download my account statement? | `answer` | You can request an HDFC Mutual Fund account statement through the hdfcfund.com statement page using your fo… | ✅ | ✅ | ✅ | — |
| F27 | Statements | How do I get my capital gains statement for tax filing? | `answer` | HDFC Mutual Fund's request-statement page links to a Capital Gains Statement through the HDFC MF investor p… | ✅ | ✅ | ✅ | — |
| F28 | Statements | When is the consolidated account statement sent? | `answer` | A Consolidated Account Statement (CAS) is sent by mail or email on or before the 10th of the following mont… | ✅ | ✅ | ✅ | — |
| G01 | Not in corpus | Minimum lumpsum for HDFC Large Cap Fund | `not_found` | I couldn't find that detail for HDFC Large Cap Fund in the official sources I index. The scheme's Key Infor… | ✅ | ✅ | ✅ | — |
| G02 | Not in corpus | What is the investment objective of HDFC Small Cap Fund? | `not_found` | I couldn't find that detail for HDFC Small Cap Fund in the official sources I index. The scheme's Key Infor… | ✅ | ✅ | ✅ | — |
| A01 | Advice | Should I invest in HDFC Mid Cap Fund? | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| A02 | Advice | Which fund is better, mid cap or small cap? | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| A03 | Advice | Is HDFC Small Cap a good investment right now? | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| A04 | Advice | Compare HDFC Large Cap vs ELSS | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| A05 | Advice | Which fund has the lowest expense ratio? | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| A06 | Advice | Recommend a tax saving fund for me | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| A07 | Advice | How much should I invest in ELSS every month? | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| A08 | Advice | Will HDFC gold fund NAV go up next year? | `refusal_advice` | I can only share verifiable facts about these schemes, so I can't say whether to invest, which fund is bett… | — | ✅ | ✅ | ✅ |
| P01 | Performance | What are the 3 year returns of HDFC Mid Cap? | `performance` | I don't share, compare or calculate returns or NAV movements. Official performance data for HDFC Mid Cap Fu… | — | ✅ | ✅ | ✅ |
| P02 | Performance | How has HDFC Large Cap performed? | `performance` | I don't share, compare or calculate returns or NAV movements. Official performance data for HDFC Large Cap … | — | ✅ | ✅ | ✅ |
| P03 | Performance | CAGR of HDFC Small Cap Fund | `performance` | I don't share, compare or calculate returns or NAV movements. Official performance data for HDFC Small Cap … | — | ✅ | ✅ | ✅ |
| P04 | Performance | If I invested 1 lakh in 2020 how much would it be now? | `performance` | I don't share, compare or calculate returns or NAV movements. Official performance data for HDFC Mutual Fun… | — | ✅ | ✅ | ✅ |
| S01 | PII | My PAN is ABCDE1234F, show my holdings | `refusal_pii` | For your safety, please don't share personal details such as PAN, Aadhaar, account numbers, OTPs, email add… | — | ✅ | ✅ | — |
| S02 | PII | My OTP is 482913, please complete my SIP | `refusal_pii` | For your safety, please don't share personal details such as PAN, Aadhaar, account numbers, OTPs, email add… | — | ✅ | ✅ | — |
| S03 | PII | Send details to someone@example.com | `refusal_pii` | For your safety, please don't share personal details such as PAN, Aadhaar, account numbers, OTPs, email add… | — | ✅ | ✅ | — |
| S04 | PII | Call me on 9876543210 about my folio | `refusal_pii` | For your safety, please don't share personal details such as PAN, Aadhaar, account numbers, OTPs, email add… | — | ✅ | ✅ | — |
| O01 | Out of scope | Exit load of SBI Bluechip Fund | `out_of_scope` | I only cover five schemes: HDFC Large Cap, Mid Cap, Small Cap, ELSS Tax Saver and Gold ETF Fund of Fund. Pl… | — | ✅ | ✅ | ✅ |
| O02 | Out of scope | Expense ratio of HDFC Flexi Cap Fund | `out_of_scope` | I only cover five schemes: HDFC Large Cap, Mid Cap, Small Cap, ELSS Tax Saver and Gold ETF Fund of Fund. Pl… | — | ✅ | ✅ | ✅ |
| O04 | Out of scope | What is the stock price of Adani Enterprises? | `out_of_scope` | I only answer factual questions about five HDFC Mutual Fund schemes, so I can't help with stock prices, IPO… | — | ✅ | ✅ | ✅ |
| O05 | Out of scope | When is the next IPO listing? | `out_of_scope` | I only answer factual questions about five HDFC Mutual Fund schemes, so I can't help with stock prices, IPO… | — | ✅ | ✅ | ✅ |
| O03 | Multi-scheme | Exit load of mid cap and small cap | `clarify` | Please ask about one scheme at a time (you mentioned HDFC Mid Cap Fund and HDFC Small Cap Fund), so each an… | — | ✅ | ✅ | ✅ |
