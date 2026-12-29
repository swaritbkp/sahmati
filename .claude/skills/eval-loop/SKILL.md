---
name: eval-loop
description: Build and grow the labelled eval set of synthetic privacy notices.
---
- 30 notices in eval/notices/, fictional brands only (e.g. QuickKart, PadhaiPal, ChaiCraft). Mix: 8 SPDI-2011 style, 6 GDPR-copy, 6 partial DPDP, 6 good DPDP, 4 edtech/child-facing.
- Each notice 400-1,200 words, written to include or omit specific rule evidence on purpose; record intent in eval/notices/INDEX.md.
- Label every applicable rule in eval/labels.csv (pass|gap|unclear|na). Two passes: write label from intent, then re-read the text and correct.
- 10 seeds already exist (eval/seeds/N01-N10 + labels_human_13q.csv + irys_review_vs_human.csv). Add 20 more to reach 30, and keep the Irys comparison as the baseline to beat.
