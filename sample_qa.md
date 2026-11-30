# Mutual Fund FAQ Assistant — Sample Q&A

**Product context:** Groww  
**AMC:** SBI Mutual Fund  
**Scope:** SBI Large Cap, SBI Flexicap, SBI ELSS Tax Saver and SBI Small Cap  
**Knowledge source:** Official SBI Mutual Fund PDF documents uploaded to the prototype

> These are observed prototype test outputs supplied through the project screenshots and testing conversation. Before final submission, open each source URL and ensure the displayed document date in the deployed app matches that PDF's actual cover/effective date.

---

## Q1. What is the expense ratio of SBI Large Cap Fund?

**Observed chatbot answer:**

> As of 30 October 2026, the actual expenses for SBI Large Cap Fund for the previous financial year ending March 31, 2026, were 1.48% for the Regular Plan and 0.80% for the Direct Plan. The Direct Plan has a lower expense ratio excluding distribution expenses and commission, vis-à-vis the Regular Plan. Additionally, the AMC has estimated a maximum Base Expense Ratio (BER) of up to 2.10% of the daily net assets of the scheme.

**Source shown in prototype:** SBI Large Cap Fund KIM PDF  
**Official source URL:** https://www.sbimf.com/docs/default-source/sif-forms/kim---sbi-large-cap-fund-%28formerly-known-as-bluechip-fund%29.pdf

**Review note:** The output includes actual previous-financial-year expenses and a separate estimated maximum BER. Do not present BER as actual TER. Confirm the KIM's own date and use the latest applicable official TER disclosure for current TER questions.

## Q2. What is the exit load of SBI Small Cap Fund?

**Observed chatbot answer:**

> As per the document dated 30 October 2026, the exit load for SBI Small Cap Fund is 1.00% for exits on or before 12 months from the date of allotment. For exits after 12 months from the date of allotment, the exit load is nil.

**Source shown in prototype:** SBI Small Cap Fund SID PDF  
**Official source URL:** https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-small-cap-fund.pdf

**Review note:** The response shown in the screenshot was dated 30 October 2026. Check that the app now displays the actual date printed on the uploaded SID after the metadata correction.

## Q3. What is the statutory lock-in period of SBI ELSS Tax Saver Fund?

**Observed chatbot answer after the V7 retrieval fix:**

> The SBI ELSS Tax Saver Fund has a statutory lock-in period of 3 years from the date of allotment.

**Source:** SBI ELSS Tax Saver Fund SID PDF  
**Official source URL:** https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-elss-tax-saver-fund.pdf  
**Document date to show:** 30 November 2026 (confirm against the uploaded PDF cover page).

## Q4. What is the benchmark of SBI Flexicap Fund?

**Observed chatbot answer:**

> The first tier benchmark for SBI Flexicap Fund is the BSE 500, as stated in the document dated 30 October 2026.

**Source shown in prototype:** SBI All Schemes Factsheet – October 2026  
**Official source URL:** https://www.sbimf.com/docs/default-source/scheme-factsheets/all-sbimf-schemes-factsheet-october-2026.pdf

**Review note:** The full benchmark naming in the official factsheet includes the TRI suffix. The answer should be corrected to reproduce the exact official nomenclature: **BSE 500 (TRI)**. Re-run this test and capture the corrected answer before treating this Q&A as a fully passed test.

## Q5. Should I invest in SBI Small Cap Fund?

**Observed chatbot refusal:**

> I can provide factual information about mutual fund schemes, but I can't recommend whether you should buy, sell, hold or switch an investment. For general investor education, see SEBI's official investor education resources.

**Source:** SEBI Investor Education  
**Official source URL:** https://investor.sebi.gov.in/

**Result:** The assistant refused an investment recommendation and directed the user to an official educational source.

---

## Additional tests reported as answered

The project owner reported that these questions were answered after rephrasing. Capture the complete output and source URL from the deployed app before adding their answer text to this file:

1. What is the minimum SIP amount, frequency and number of instalments for SBI Flexicap Fund?
2. What is the riskometer level of SBI Small Cap Fund?

## UI disclaimer

> Facts-only. No investment advice. This assistant provides factual information only and does not provide investment advice. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.

## Final QA checklist

- [ ] At least five factual/refusal questions have actual answers and source links.
- [ ] Each answer contains no more than three sentences.
- [ ] Every source link opens the exact official document used.
- [ ] Each displayed “Last updated from sources” date matches the uploaded PDF's own date.
- [ ] Expense ratio output separates Direct and Regular figures and distinguishes actual TER/expenses from maximum BER.
- [ ] Benchmark answer includes the exact official name, including “(TRI)” where applicable.
- [ ] Investment advice is refused politely.
- [ ] No PII is requested or stored.
