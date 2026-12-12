# Malaysia Public Services Navigator

Local coursework prototype for finding official public-service guidance. It uses curated keyword matching, brief official excerpts, and fixed answers in Malay, English, and Simplified Chinese. Results default to the detected question language, with a manual override. Translated excerpts are labeled and the source wording is available alongside them. Language detection uses simple cues and can miss short or mixed-language requests.

The conversation stays in the current page’s memory and is removed when you clear it, reload, or leave the page. Questions are excluded from server logs, URLs, and server responses. Ask general questions and leave out personal details.

## Run the local interface

Requires Python 3.10 or newer. Verified with Python 3.14.6 and the standard library.

```sh
python3 -B app.py
```

Open [127.0.0.1:8765](http://127.0.0.1:8765). Try “How do I find my booked MySejahtera appointment?” or “槟城渡轮月票在哪里看？”. Stop with Ctrl+C. Use `--port 8766` if the default port is occupied.

Try “What is MyKasih?” followed by “How does it work?”. The second question uses the previous topic for this supported MyKasih follow-up. Other follow-ups should name the service.

“How can I know if I’m eligible for MyKasih?” explains how to use the official SARA checker. After each reply, the page moves to the latest turn. Expand the sources under a reply for excerpts and checked dates, or open Source coverage to browse the corpus.

## Verified coverage

The [source registry](data/sources.json) is also the corpus. Each entry is a manually captured short excerpt with a heading, URL, agency, language, checked date, and translated display summaries.

| Area | Official source | Scope |
|---|---|---|
| Education | [KPM Bantuan Awal Persekolahan](https://www.moe.gov.my/index.php/bantuan-awal-persekolahan) | School distribution guidance |
| Transport | [MOT land programmes](https://www.mot.gov.my/en/land/programmes), [MOT Annual Report 2022](https://www.mot.gov.my/my/Laporan%20Tahunan/Laporan%20Tahunan%202022.pdf#page=15) | Mutiara Pass overview and historical purchase locations |
| Transport | [Prasarana pass list](https://www.prasarana.com.my/corporate-sales/), [Rapid Kota purchase FAQ](https://myrapid.com.my/wp-content/uploads/2025/10/ENG-RAPID-KOTA-FAQ-30102025-V1.pdf#page=2), [Prasarana My50 release](https://www.mot.gov.my/my/Kenyataan%20Media/Tahun%202025/%5BPRASARANA%5D%20SIARAN%20MEDIA%20-%20MY50%20KINI%20LEBIH%20MUDAH%20MELALUI%20APLIKASI%20TNG%20eWALLET%5B1%5D.pdf#page=1) | Examples of Rapid KL passes and verified My50 and Rapid Kota purchase routes |
| Finance and assistance | [SARA portal](https://www.sara.gov.my/) | Official FAQ and eligibility-check links |
| Finance and assistance | [MyKasih Foundation About Us](https://mykasih.com.my/en/about-us/) | Definition, cashless food aid, and role in SARA |
| Health access | [MySejahtera Helpdesk](https://helpdesk.mysejahtera.malaysia.gov.my/en/support/solutions/articles/51000318780-how-do-i-review-the-appointment-information-that-i-have-booked-) | Viewing an existing booking |
| Social welfare | [JKM18 guidance, page 16](https://www.jkm.gov.my/jkm/uploads/files/LAMPIRAN%20TOR-terkini%20kemaskini.pdf#page=16) | Where to submit a completed form |

## Manual refresh

1. Open each exact official URL and inspect the cited heading and excerpt. Record inaccessible pages or extraction failures in `data/source_checks.csv`. To suspend an existing entry, set its `status` to `unavailable` or `pending_review`; the app will withhold its excerpt and offer the official link.
2. Prepare a separate candidate copy of `data/sources.json`. Update excerpts, associated summaries, and checked dates only after inspecting the source. If sources conflict, withhold the entry while resolving the conflict and record the details in the source check log.
3. Run `python3 -B review_sources.py path/to/candidate.json`. The command reports additions, removals, and changes with SHA-256 hashes. It leaves the trusted corpus untouched and exits with status 1 when changes need review.
4. After reviewing the changes, manually replace the trusted file, restart the app, and rerun evaluation. Sources older than 90 days require a fresh review before the app displays their evidence. Links are provided for direct verification.

## Reproduce evaluation

```sh
.venv/bin/python -B evaluate.py --semantic --as-of 2026-12-08
python3 -B -m unittest discover -s tests -v
```

The evaluation writes [per-query data](results/per_query.csv) and a [results summary](results/SUMMARY.md). The test suite uses a temporary loopback port for the browser form integration test.

The benchmark is exploratory: 21 in-scope questions across all five areas and three languages, plus nine abstention cases. The Rapid KL expansion added three in-scope questions, including one formerly classified as outside coverage. KTM Komuter replaced it as an out-of-scope question. The source labels were checked against the cited pages during development. The 45-question benchmark and independent human language review remain unfinished. The CSV includes the method, ordered source IDs, raw scores, the first relevant rank, and the acceptance or abstention outcome.

### Separate expansion set

The [24 draft questions](data/benchmark_expansion.csv) and [draft answer criteria](data/benchmark_expansion_answer_criteria.csv) are separate from the original benchmark. Review each three-language group for equivalent wording and source labels, then confirm each required fact and passage. Change a status from `pending_review` to `reviewed` only after completing that check. Review the overlapping D04 and D07 tasks and the limited passage support noted for D08 before approval. A larger set is not automatically held out.

After all reviews are complete, the following command writes only to `results/expansion/YYYY-MM-DD/`. Replace the date with the intended source freshness date. It refuses pending reviews and existing result directories.

```sh
.venv/bin/python -B evaluate.py --semantic --as-of YYYY-MM-DD \
  --benchmark data/benchmark_expansion.csv \
  --answer-criteria data/benchmark_expansion_answer_criteria.csv
```

`per_query.csv` records retriever ranks, accepted sources, and abstentions. Use `answer_review.csv` separately to assess each method's rendered comparison card with no prior topic. Set `answer_outcome` to `answered`, `clarified`, or `abstained`. Use `yes` or `no` for fact presence and for support of a present fact. Use `not_applicable` for citation support when the fact is absent. Record the cited URL and passage for supported facts. Keep every fact row and set `review_status` to `reviewed` when scored. Refresh the dated summary's manual-review section from the saved files, without rerunning retrieval:

```sh
python3 -B evaluate.py --summarize-expansion YYYY-MM-DD
```

## Compare retrieval methods locally

For a fresh checkout, prepare the virtual environment and download the checksum-verified [multilingual E5 model](https://huggingface.co/intfloat/multilingual-e5-small) files once (about 487 MB). Tested with Python 3.14 on Apple Silicon.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-semantic.txt
python3 -B setup_semantic.py
.venv/bin/python -B app.py --semantic --port 8766
```

Open [127.0.0.1:8766](http://127.0.0.1:8766) and ask “Where does MOT explain the monthly pass for Penang buses and ferries?” The chat can use a semantic result after a keyword miss for this verified Penang pass route. Select **Compare retrieval methods** to see each method's independent answer or abstention for the same question. Follow with “Where can I get it?” to see the separate historical purchase guidance. Specific details such as current online availability require separate evidence. Expand **Show rankings** in either card to see up to three candidates and their scores. Scores use different scales. The semantic card is experimental because the trial gate accepted some unsupported routes. Normal chat still uses the keyword path for other topics. After setup, the app and benchmark run locally without an API key.

The live answer checks recognized service and operator names before displaying a passage. Bare My50 asks which pass you mean. An explicitly named Rapid KL query cannot use a Penang answer. Try “What passes does Rapid KL offer?”, “Where can I buy Rapid KL My50?”, and “Can I pay cash for Rapid KL My50 at every station?” The last question should produce a specific abstention. Experimental ranks remain inspectable even when the answer is withheld. The offline comparison does not measure this display check or the purchase-detail abstention.

### Rapid KL regression example

The original query “what passes fo rapidkl offer?” produced no keyword candidate and a misleading Penang answer in the semantic card. After the corpus expansion and operator check, the live keyword card lists the Rapid KL passes documented by Prasarana, and the semantic card abstains on that wording. The live keyword card also answered fresh Malay and Simplified Chinese pass-list phrasings. The My50 purchase question cites official eWallet guidance, while the question about paying cash at every station abstains on that specific detail.
