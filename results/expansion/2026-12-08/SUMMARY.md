# Expansion set evaluation

Run date: 2026-12-08. Source freshness evaluated as of 2026-12-08.
Questions: 24. Indexed sources: 8.
Question wording, translation equivalence, expected sources, and answer criteria marked reviewed before the run.
Expansion set only. No combined figures or claim of an independent held-out test.

Fixed settings: curated keyword baseline and `intfloat/multilingual-e5-small` (ONNX revision `ffdcc22`).
E5 minimum similarity: 0.8. Minimum first–second margin: 0.015.
Source-level recall is counted before acceptance. All expansion questions are in scope.

| Method | Group | Questions | Recall@1 | Recall@3 | Expected accepted | In-scope abstentions | Wrong source accepted |
|---|---|---:|---:|---:|---:|---:|---:|
| curated_keyword | Overall | 24 | 24/24 (100%) | 24/24 (100%) | 24/24 (100%) | 0/24 (0%) | 0/24 (0%) |
| curated_keyword | language: en | 8 | 8/8 (100%) | 8/8 (100%) | 8/8 (100%) | 0/8 (0%) | 0/8 (0%) |
| curated_keyword | language: ms | 8 | 8/8 (100%) | 8/8 (100%) | 8/8 (100%) | 0/8 (0%) | 0/8 (0%) |
| curated_keyword | language: zh | 8 | 8/8 (100%) | 8/8 (100%) | 8/8 (100%) | 0/8 (0%) | 0/8 (0%) |
| curated_keyword | service area: finance | 9 | 9/9 (100%) | 9/9 (100%) | 9/9 (100%) | 0/9 (0%) | 0/9 (0%) |
| curated_keyword | service area: transport | 12 | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 0/12 (0%) | 0/12 (0%) |
| curated_keyword | service area: welfare | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) | 0/3 (0%) |
| multilingual_e5 | Overall | 24 | 21/24 (88%) | 24/24 (100%) | 18/24 (75%) | 5/24 (21%) | 1/24 (4%) |
| multilingual_e5 | language: en | 8 | 8/8 (100%) | 8/8 (100%) | 7/8 (88%) | 1/8 (12%) | 0/8 (0%) |
| multilingual_e5 | language: ms | 8 | 7/8 (88%) | 8/8 (100%) | 6/8 (75%) | 1/8 (12%) | 1/8 (12%) |
| multilingual_e5 | language: zh | 8 | 6/8 (75%) | 8/8 (100%) | 5/8 (62%) | 3/8 (38%) | 0/8 (0%) |
| multilingual_e5 | service area: finance | 9 | 9/9 (100%) | 9/9 (100%) | 8/9 (89%) | 1/9 (11%) | 0/9 (0%) |
| multilingual_e5 | service area: transport | 12 | 9/12 (75%) | 12/12 (100%) | 7/12 (58%) | 4/12 (33%) | 1/12 (8%) |
| multilingual_e5 | service area: welfare | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) | 0/3 (0%) |

## Corpus snapshot hashes (SHA-256)

- `kpm-bap`: `84c7e52046b9534e92a69ebf490f1f8892d28db8eb32eb7ec4a634d7ebda7351`
- `mot-mutiara`: `8dfe7a1008081ee83ff3d6f701a50b239fcf73c2b4aab99d39219d0c67d2ed67`
- `mykasih-foundation`: `a2932b13bd59c03997c28833410b1f9878df69613567118253e157b3049d8d0c`
- `sara-portal`: `67e81e02b4b94f2ffaa6e7184b89bc691bb1cd3eae54df308a2aff5c2204d4bb`
- `mysejahtera-appointments`: `f048c124bb26f9f524e1be47403624edd17070cd783e28d3b29559dbb0f550c4`
- `rapidkl-passes`: `193fee7dd186b19618cab2cbfbc4e5f0d61e377ddf77d32375cc9eca0795c461`
- `rapidkl-my50`: `284c9099247189914ae0dfed17224f1a6d5cd17b70a4c7f8a96fea222800a20b`
- `jkm-assistance`: `3b0957d60f669f3a0e006b31ddf212a318e13c04ee23b63e7ee93a93355a072c`

## Review scope and evidence limitations

The user approved the 24 question wordings and their translations. Expected source labels and the 13 fact criteria were inspected before the run. A reviewed label means it was checked for this evaluation. It does not establish that its linked passage supports every fact. This was an AI-assisted review for the coursework, without an independent second reviewer. The eight scenario groups are repeated across three languages and cover transport, finance, and welfare. Education and health are absent from this expansion. The results are descriptive for this set.

The retrieval CSV records standalone acceptance before the app's display checks. Manual review considered each method's rendered comparison card with no preceding topic. A fact was present only if the main answer stated it. Support was checked against the displayed original excerpt and its citation metadata. A fact found only in the linked document or only in an excerpt did not earn full answer credit. The 13 intent-level criteria create 39 fact checks per method.

- **D01, historical Penang kiosks:** The full 2022 MOT report names KOMTAR and Penang Sentral. The displayed excerpt does not name them. The dated citation supports the historical framing, but cannot verify current availability. In Malay and English the keyword card gives the overview rather than purchase locations.
- **D02, Rapid Kota purchase:** In Malay the standalone E5 retriever accepted the My50 notice, which the live service-name check rejected. The English and Chinese keyword cards cited the Rapid Kota FAQ and addressed the purchase question.
- **D03, My50 geographic scope:** Both cards state Klang Valley in all three languages. The displayed excerpt and full cited Prasarana digital-purchase release do not explicitly establish that geographic scope. The candidate label was kept for the planned ranking metrics and this fact received no citation-support credit.
- **D04, My50 activation:** Both methods accepted the expected source for all three queries. The excerpt names the eWallet, but the main answer omits it, so the required fact is absent from all six answers.
- **D05, D06, and D08, excerpt omissions:** The official SARA page supports the cashless programme and approved purchases, the full MyKasih sentence names MyKad, and the full JKM guidance says to include supporting documents. Those details are missing from the corresponding displayed excerpts. SARA's displayed excerpt does support the fact that credit goes to eligible recipients' MyKad. The English and Chinese D05 cards abstain after the live intent check despite standalone source acceptance.

## Manual answer review

Manual review covers rendered comparison cards. Retrieval metrics above do not score their text.
A turn is fully supported only when all required facts are present and supported by the cited passages.

| Method | Turns | Reviewed turns | Pending turns | Fully supported turns | Reviewed facts present | Reviewed facts supported |
|---|---:|---:|---:|---:|---:|---:|
| curated_keyword | 24 | 24 | 0 | 5 | 22 | 9 |
| multilingual_e5 | 24 | 24 | 0 | 3 | 14 | 4 |
