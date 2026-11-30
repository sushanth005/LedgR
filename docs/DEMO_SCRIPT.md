# Three-minute demo script

Use **Try Demo** to start with an empty financial ledger. Confirm text only after checking the preview and the selected customer.

| Time | Action | Expected result |
| --- | --- | --- |
| 0:00–0:20 | Open LedgR and the floating Voice Copilot. Select **Focus & Dictate** and activate the installed Wispr client with its configured shortcut. | Dictation inserts text in the focused field. The same field accepts typed or pasted text. |
| 0:20–0:50 | Send “రమేష్ అన్న, bill five hundred, two hundred cash, two hundred UPI, మిగతాది ఉధార్.” | Ramesh, ₹500 total, ₹200 cash, ₹200 UPI and ₹100 credit. No financial record before approval. |
| 0:50–1:15 | Send “Cash two hundred fifty చెయ్యి.” | Revised draft shows ₹250 cash, ₹200 UPI and ₹50 credit. |
| 1:15–1:35 | Send “సరే, save చెయ్యి.” after reviewing the revised draft. | One sale receipt is saved. UPI remains pending independent verification. |
| 1:35–2:05 | Send “రమేష్ old balance లో twenty rupees cash ఇచ్చాడు.” Review and choose **Confirm & Save**. | A ₹20 cash repayment. Revenue is ₹500, collected cash ₹270, recorded UPI ₹200 and remaining credit ₹30. |
| 2:05–2:35 | Send “Today sales ఎంత?” and show the response and dashboard. | The answer is ₹500. Asking this question creates no transaction. |
| 2:35–2:55 | Show the visible Telugu response and, on a device with the appropriate voice, play it back. | Regional speech availability depends on installed voices. Simulated payment evidence and real bank verification are separate. |

## Manual device gate

Before recording, verify live microphone capture with signed-in Wispr Flow. Use the exact sequence in a fresh synthetic demo and compare every preview and final total. Also ask a Hindi question such as “आज की बिक्री कितनी है?” and replay both regional responses. Record OS, browser, exact received transcript, and whether Telugu and Hindi playback was audible in TEST_REPORT.md. If you use typed transcripts, label that recording accordingly. Use synthetic data, then check that the published video's runtime is at most three minutes.
