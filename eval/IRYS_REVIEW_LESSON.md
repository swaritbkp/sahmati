# What the Irys Review taught us (23 Dec 2026)
Irys Reviews read the 10 seed notices (eval/seeds/N01-N10) with 13 yes/no questions (saved in Irys as the template "DPDP notice audit (13 checks)").
Agreement with our human labels: 114/130 (synthetic seed set, one-pass review) (eval/seeds/irys_review_vs_human.csv).
- Weakest: "item linked to a purpose" (4/10) - too subjective as yes/no. Fix: rule N02 now needs >=2 quoted item->purpose pairs.
- "Treats using the service as consent" (6/10): the reviewer answered Yes for notices that ask for explicit consent. A negated yes/no question invites the wrong polarity. Fix: readers return quotes; code decides; questions are phrased positively ("quote the sentence that...").
- Missed numbers: "within 15 days" / "within one month" read as No for "90 days or less". Fix: verdict.py parses durations itself.
Target for Sahmati: beat 88% on the same 130 answers, and report per-rule agreement.
