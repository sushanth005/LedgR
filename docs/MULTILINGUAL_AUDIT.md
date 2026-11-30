# Multilingual audit

Interface locale is stored on the business profile and read from the authenticated session. It updates document language, shell navigation, core page headings, principal dashboard amounts, selected review labels and primary copilot actions. English remains the full baseline and the default for newly created demo workspaces. The speech-language selector is separate from the interface. Auto mode interprets the transcript and can return Telugu or Hindi while the interface stays English. Existing workspaces keep their saved language.

| Area | EN | TE | HI | Evidence or gap |
| --- | --- | --- | --- | --- |
| Navigation, primary authenticated headings and dashboard metrics | Full scoped set | Translated | Translated | Edge desktop/mobile, document language and reload checks |
| Primary copilot actions and selected review statuses | Available | Available | Available | Edge language captures and translated controls |
| Authentication, secondary help, dynamic validation and many ancillary fields | Baseline | Partial | Partial | No full localization claim |
| Currency composition and Indian scales | Tested | Script and Romanised samples | Script and Romanised samples | test_spoken_amounts.py and test_submission_audit.py |
| Informal bills and contextual corrections | Tested | Code-switched sales, correction, approval and repayment | Goods-purchased wording and Romanised amount phrases | Exact brief test plus browser regression |
| Quantity words | Common numeric/fractional units | Added three-quarters | Existing fractions and dozen units | Three-quarter kilo and two dozen verified |
| TTS | Mocked client API | Mocked locale, physical voice pending | Mocked locale, physical voice pending | tts.ts rejects a mismatched language voice and keeps visible text |
| Reminder messages | Backend template | Backend template | Backend template | Editable preview and approval link; real external sending untested |

Names and product aliases retain their stored script. The deterministic parser supports reviewed vocabulary and composes monetary words. Unknown accents, background noise and open-ended regional language still need real device evaluation. No microphone capture or audible regional playback was observed in this audit.

The newly added customer name form, inventory search, low-stock and recent transaction panels, cash flow, payment chart labels and main dashboard actions use the central English/Telugu/Hindi dictionary. API validation, secondary forms and long-tail copy still need translation.

Final financial regression exercised the exact code-switched sale, spoken-word cash correction, explicit approval, partial repayment and read-only query. It also checked all seven specified regional quantity conversions and Telugu/Hindi reminder templates. See REGRESSION_REPORT.md for the tested transcript and device distinction.
