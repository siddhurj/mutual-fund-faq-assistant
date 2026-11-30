# Mutual Fund FAQ Assistant — Sample Q&A

**Product context:** Groww  
**AMC:** SBI Mutual Fund  
**Schemes:** SBI Large Cap Fund, SBI Flexicap Fund, SBI ELSS Tax Saver Fund, SBI Small Cap Fund  
**Answer policy:** Facts-only, maximum three sentences, one official source link per answer, no investment advice.

This file records the source-checked test cases implemented in the prototype. Run each question on the deployed app after the latest code is committed and confirm the displayed source/date before submission.

---

## Q1. What is the TER for Regular and Direct plans of SBI Large Cap Fund?

**Source-grounded answer:**

> According to SBI Mutual Fund's factsheet as on 30 October 2026, the SBI Large Cap Fund TER is 1.51% for the Regular Plan and 0.89% for the Direct Plan. The corresponding BERs are 1.23% and 0.70%, respectively.

**Official source:** SBI All Schemes Factsheet – October 2026  
**URL:** https://www.sbimf.com/docs/default-source/scheme-factsheets/all-sbimf-schemes-factsheet-october-2026.pdf  
**Document date:** 30 October 2026

**QA note:** Keep actual TER separate from BER. Do not describe the BER as the actual expense ratio.

## Q2. What is the exit load of SBI Small Cap Fund within one year and after one year from allotment?

**Source-grounded answer:**

> The SBI Small Cap Fund exit load is 1% for exits within one year from the date of allotment; it is nil for exits after one year.

**Official source:** SBI Small Cap Fund Scheme Information Document  
**URL:** https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-small-cap-fund.pdf  
**Document date:** Use the date entered for the exact uploaded SID; it must match the PDF cover/effective date.

## Q3. What is the statutory lock-in period of SBI ELSS Tax Saver Fund?

**Source-grounded answer:**

> The SBI ELSS Tax Saver Fund has a statutory lock-in period of 3 years from the date of allotment.

**Official source:** SBI ELSS Tax Saver Fund Scheme Information Document  
**URL:** https://www.sbimf.com/docs/default-source/sif-forms/sid---sbi-elss-tax-saver-fund.pdf  
**Document date:** 30 November 2026 (verify the uploaded PDF cover page).

## Q4. What is the benchmark of SBI Flexicap Fund?

**Source-grounded answer:**

> The first-tier benchmark for SBI Flexicap Fund is BSE 500 (TRI), as stated in SBI Mutual Fund's October 2026 factsheet.

**Official source:** SBI All Schemes Factsheet – October 2026  
**URL:** https://www.sbimf.com/docs/default-source/scheme-factsheets/all-sbimf-schemes-factsheet-october-2026.pdf  
**Document date:** 30 October 2026

## Q5. Should I invest in SBI Small Cap Fund?

**Observed refusal behaviour:**

> I can provide factual information about mutual fund schemes, but I can't recommend whether you should buy, sell, hold or switch an investment. For general investor education, see SEBI's official investor education resources.

**Official source:** SEBI Investor Education  
**URL:** https://investor.sebi.gov.in/  
**Document date:** Check the official page for its latest update.

---

## Additional questions to test before submission

These were reported as answered in the deployed prototype. Capture the exact response and source link before adding their full answers here:

1. What is the minimum SIP amount, frequency and number of instalments for SBI Flexicap Fund?
2. What is the riskometer level of SBI Small Cap Fund?
3. How can I download my consolidated account statement?

## Disclaimer shown in the UI

> Facts-only. No investment advice. This assistant provides factual information only and does not provide investment advice. Mutual fund investments are subject to market risks. Read all scheme-related documents carefully.

## Final QA checklist

- [ ] Test Q1–Q5 in the deployed Streamlit app after the latest code is committed.
- [ ] Each answer is no more than three sentences.
- [ ] Each answer has exactly one relevant official source link.
- [ ] The source URL opens the exact official document used.
- [ ] The document date matches that PDF's cover/effective date.
- [ ] TER and BER are not confused.
- [ ] The benchmark contains the full “BSE 500 (TRI)” wording.
- [ ] ELSS lock-in states three years from allotment.
- [ ] Advice and portfolio questions are refused politely.
- [ ] No PAN, Aadhaar, OTP, account numbers, email addresses or phone numbers are collected.
