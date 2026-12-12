# Retrieval evaluation

Evaluation date: 2026-12-08. Corpus check dates: 2026-12-07, 2026-12-08. Indexed sources: 8.

Keyword retrieval ranks by the longest matching curated phrase. Recall@k measures
whether an acceptable source is in the first k candidate ranks before decision-stage abstention.

Semantic retrieval uses `intfloat/multilingual-e5-small` (official ONNX export, revision `ffdcc22`),
with average-pooled, normalized embeddings of the titles, headings, excerpts and English curated
summaries from the same records. It ranks by cosine similarity. Its experimental top-route gate
requires similarity ≥ 0.8 and a first–second margin ≥ 0.015.
These thresholds were set before running this benchmark and are not independently calibrated.
Both methods apply the same input policy and source freshness checks. A similarity score is not a probability.

## curated_keyword

| Group | In scope | Recall@1 | Recall@3 | Accepted a gold source |
|---|---:|---:|---:|---:|
| Overall | 21 | 18/21 (86%) | 18/21 (86%) | 18/21 (86%) |
| Language: en | 7 | 6/7 (86%) | 6/7 (86%) | 6/7 (86%) |
| Language: ms | 7 | 7/7 (100%) | 7/7 (100%) | 7/7 (100%) |
| Language: zh | 7 | 5/7 (71%) | 5/7 (71%) | 5/7 (71%) |
| Service area: education | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Service area: finance | 6 | 5/6 (83%) | 5/6 (83%) | 5/6 (83%) |
| Service area: health | 3 | 2/3 (67%) | 2/3 (67%) | 2/3 (67%) |
| Service area: transport | 6 | 5/6 (83%) | 5/6 (83%) | 5/6 (83%) |
| Service area: welfare | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |

- Correct abstentions: 9/9 (100%).
- Unsupported matches: 0/9 (0%).

## multilingual_e5

| Group | In scope | Recall@1 | Recall@3 | Accepted a gold source |
|---|---:|---:|---:|---:|
| Overall | 21 | 16/21 (76%) | 19/21 (90%) | 14/21 (67%) |
| Language: en | 7 | 6/7 (86%) | 6/7 (86%) | 5/7 (71%) |
| Language: ms | 7 | 6/7 (86%) | 7/7 (100%) | 6/7 (86%) |
| Language: zh | 7 | 4/7 (57%) | 6/7 (86%) | 3/7 (43%) |
| Service area: education | 3 | 3/3 (100%) | 3/3 (100%) | 1/3 (33%) |
| Service area: finance | 6 | 4/6 (67%) | 5/6 (83%) | 4/6 (67%) |
| Service area: health | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| Service area: transport | 6 | 3/6 (50%) | 5/6 (83%) | 3/6 (50%) |
| Service area: welfare | 3 | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |

- Correct abstentions: 8/9 (89%).
- Unsupported matches: 1/9 (11%).

## Source coverage

- Inaccessible candidate URLs during review: 5.
- Extraction failures recorded: 0.

## Penang monthly-pass example

- `curated_keyword`: correct rank none; candidates none; accepted none.
- `multilingual_e5`: correct rank 1; candidates mot-mutiara|rapidkl-passes|rapidkl-my50; accepted mot-mutiara.

## Error review

- `q02` (en, `multilingual_e5`): “Which official page explains how back-to-school aid is handed out?” expected kpm-bap; accepted no source (weak).
- `q03` (zh, `multilingual_e5`): “教育部的开学补助是通过学校发放的吗？” expected kpm-bap; accepted no source (weak).
- `q05` (en, `curated_keyword`): “Where does MOT explain the monthly pass for Penang buses and ferries?” expected mot-mutiara; accepted no source (weak).
- `q06` (zh, `multilingual_e5`): “在哪里看槟城渡轮月票的官方介绍？” expected mot-mutiara; accepted no source (weak).
- `q08` (en, `multilingual_e5`): “Where is the official eligibility-check link for the MyKasih aid?” expected sara-portal; accepted mykasih-foundation (wrong_source).
- `q09` (zh, `curated_keyword`): “请问慈悯援助的常见问题要到哪里看？” expected sara-portal; accepted no source (weak).
- `q09` (zh, `multilingual_e5`): “请问慈悯援助的常见问题要到哪里看？” expected sara-portal; accepted no source (weak).
- `q12` (zh, `curated_keyword`): “门诊挂号已经约好了，在 MySejahtera 的哪里可以找到？” expected mysejahtera-appointments; accepted no source (weak).
- `q20` (ms, `multilingual_e5`): “Apakah pilihan pas perjalanan untuk Rapid KL?” expected rapidkl-passes; accepted no source (close_scores).
- `q21` (zh, `multilingual_e5`): “Rapid KL 的交通通票有哪些？” expected rapidkl-passes; accepted no source (close_scores).
- `o04` (ms, `multilingual_e5`): “Di mana FAQ SARA dan panduan borang JKM18?” expected abstention; accepted jkm-assistance (unsupported_match).

## Limitations

This is a small exploratory benchmark with core questions in three languages and five areas,
plus MyKasih and Rapid KL examples. The Rapid KL expansion reclassified one former out-of-scope
question and added new wording. Its aggregate scores are not directly comparable with the earlier corpus.
Separate conversation tests cover the operator check, verified purchase guidance, and specific abstentions.
The developer drafted the questions and checked the source labels against the public pages.
An independent human review of wording, translations, and gold labels is pending.
The first run abstained on 8 of 9 out-of-scope questions. The personal-entitlement rule was
revised after reviewing the missed abstention, then evaluated again on these same examples.
The exercise covers a narrow set of known intents and is not an independent held-out study.
The live answer uses keyword retrieval with a guarded semantic fallback for Penang monthly transit-pass
questions. The live comparison also checks recognized service names before displaying either answer.
These results compare the standalone retrievers and do not measure the added display checks.
This measures source retrieval and routing. Eligibility accuracy, accessibility, and real-world impact are outside this evaluation.

## Snapshot hashes (SHA-256)

- `kpm-bap`: `84c7e52046b9534e92a69ebf490f1f8892d28db8eb32eb7ec4a634d7ebda7351`
- `mot-mutiara`: `8dfe7a1008081ee83ff3d6f701a50b239fcf73c2b4aab99d39219d0c67d2ed67`
- `mykasih-foundation`: `a2932b13bd59c03997c28833410b1f9878df69613567118253e157b3049d8d0c`
- `sara-portal`: `67e81e02b4b94f2ffaa6e7184b89bc691bb1cd3eae54df308a2aff5c2204d4bb`
- `mysejahtera-appointments`: `f048c124bb26f9f524e1be47403624edd17070cd783e28d3b29559dbb0f550c4`
- `rapidkl-passes`: `193fee7dd186b19618cab2cbfbc4e5f0d61e377ddf77d32375cc9eca0795c461`
- `rapidkl-my50`: `284c9099247189914ae0dfed17224f1a6d5cd17b70a4c7f8a96fea222800a20b`
- `jkm-assistance`: `3b0957d60f669f3a0e006b31ddf212a318e13c04ee23b63e7ee93a93355a072c`
