import argparse
from collections import Counter
import csv
from datetime import date
from pathlib import Path

from benchmark_expansion import (
    CRITERIA_FIELDS, QUESTION_FIELDS, read_csv, refresh_answer_review_summary, require_reviewed,
    write_expansion,
)
from navigator.retrieval import LANGUAGES, load_sources, search, snapshot_hash
from navigator.semantic import METHOD as SEMANTIC_METHOD, MIN_MARGIN, MIN_SIMILARITY, MODEL_ID, load_semantic


ROOT = Path(__file__).resolve().parent
METHOD = 'curated_keyword'
FIELDS = ('query_id', 'language', 'service_area', 'query_text', 'expected_agency',
          'acceptable_source_ids', 'method', 'ranked_source_ids', 'ranked_scores', 'first_relevant_rank',
          'displayed_source_ids', 'abstention', 'outcome')


def evaluate_rows(benchmark, sources, as_of, semantic=None):
    known_ids = {source['id'] for source in sources}
    seen = set()
    results = []
    for row in benchmark:
        query_id = row['query_id']
        expected = set(filter(None, row['acceptable_source_ids'].split('|')))
        if (query_id in seen or not query_id or row['language'] not in LANGUAGES
                or not expected <= known_ids or bool(expected) == (row['service_area'] == 'out')):
            raise ValueError(f'Invalid benchmark row: {query_id}')
        seen.add(query_id)
        query, language = row['query_text'], row['language']
        methods = [(METHOD, search(sources, query, language, as_of))]
        if semantic:
            methods.append((SEMANTIC_METHOD, semantic.search(query, language, as_of)))
        for method, result in methods:
            ranked = [match.source['id'] for match in result.ranked]
            displayed = [match.source['id'] for match in result.matches]
            rank = next((pos for pos, value in enumerate(ranked, 1) if value in expected), None)
            if expected:
                outcome = ('displayed_gold' if expected.intersection(displayed)
                           else 'abstained_in_scope' if result.reason else 'wrong_source')
            else:
                outcome = 'correct_abstention' if result.reason else 'unsupported_match'
            results.append({
                **{field: row.get(field, '') for field in FIELDS},
                'method': method, 'ranked_source_ids': '|'.join(ranked),
                'ranked_scores': '|'.join(f'{match.score:.6f}' for match in result.ranked),
                'first_relevant_rank': rank, 'displayed_source_ids': '|'.join(displayed),
                'abstention': result.reason, 'outcome': outcome,
            })
    return results


def tally(rows):
    ranked_rows = [row for row in rows if row['acceptable_source_ids']]
    ranks = [row['first_relevant_rank'] for row in ranked_rows]
    return (len(ranked_rows), ranks.count(1),
            sum(rank is not None and rank <= 3 for rank in ranks),
            sum(row['outcome'] == 'displayed_gold' for row in ranked_rows))


def ratio(numerator, count):
    return f'{numerator}/{count} ({numerator / count:.0%})' if count else '—'


def report(results, sources, source_checks, as_of):
    methods = list(dict.fromkeys(row['method'] for row in results))
    failures = Counter(row['status'] for row in source_checks)
    dates = ', '.join(sorted({source['checked'] for source in sources}))
    lines = [
        '# Retrieval evaluation', '',
        f'Evaluation date: {as_of}. Corpus check dates: {dates}. Indexed sources: {len(sources)}.', '',
        'Keyword retrieval ranks by the longest matching curated phrase. Recall@k measures',
        'whether an acceptable source is in the first k candidate ranks before decision-stage abstention.', '',
    ]
    if SEMANTIC_METHOD in methods:
        lines.extend([
            f'Semantic retrieval uses `{MODEL_ID}` (official ONNX export, revision `ffdcc22`),',
            'with average-pooled, normalized embeddings of the titles, headings, excerpts and English curated',
            'summaries from the same records. It ranks by cosine similarity. Its experimental top-route gate',
            f'requires similarity ≥ {MIN_SIMILARITY} and a first–second margin ≥ {MIN_MARGIN}.',
            'These thresholds were set before running this benchmark and are not independently calibrated.',
            'Both methods apply the same input policy and source freshness checks. A similarity score is not a probability.', '',
        ])
    for method in methods:
        method_rows = [row for row in results if row['method'] == method]
        counts = Counter(row['outcome'] for row in method_rows)
        out_count = counts['correct_abstention'] + counts['unsupported_match']
        lines.extend([
            f'## {method}', '',
            '| Group | In scope | Recall@1 | Recall@3 | Accepted a gold source |',
            '|---|---:|---:|---:|---:|',
        ])
        groups = [('Overall', method_rows)]
        for key in ('language', 'service_area'):
            values = sorted({row[key] for row in method_rows if row['acceptable_source_ids']})
            groups.extend((f'{key.replace("_", " ").capitalize()}: {value}',
                           [row for row in method_rows if row[key] == value]) for value in values)
        for label, rows in groups:
            count, recall1, recall3, displayed = tally(rows)
            lines.append(f'| {label} | {count} | {ratio(recall1, count)} | {ratio(recall3, count)} | {ratio(displayed, count)} |')
        lines.extend([
            '', f"- Correct abstentions: {ratio(counts['correct_abstention'], out_count)}.",
            f"- Unsupported matches: {ratio(counts['unsupported_match'], out_count)}.", '',
        ])
    lines.extend([
        '## Source coverage', '',
        f"- Inaccessible candidate URLs during review: {failures['inaccessible']}.",
        f"- Extraction failures recorded: {failures['extraction_failed']}.",
        '', '## Penang monthly-pass example', '',
    ])
    for row in results:
        if row['query_id'] == 'q05':
            lines.append(f"- `{row['method']}`: correct rank {row['first_relevant_rank'] or 'none'}; "
                         f"candidates {row['ranked_source_ids'] or 'none'}; accepted {row['displayed_source_ids'] or 'none'}.")
    lines.extend(['', '## Error review', ''])
    errors = [row for row in results if row['outcome'] not in ('displayed_gold', 'correct_abstention')]
    for row in errors:
        selected = row['displayed_source_ids'] or 'no source'
        expected = row['acceptable_source_ids'] or 'abstention'
        lines.append(f"- `{row['query_id']}` ({row['language']}, `{row['method']}`): “{row['query_text']}” "
                     f"expected {expected}; accepted {selected} ({row['abstention'] or row['outcome']}).")
    if not errors:
        lines.append('- No errors in these examples. Broader coverage remains untested.')
    lines.extend([
        '', '## Limitations', '',
        'This is a small exploratory benchmark with core questions in three languages and five areas,',
        'plus MyKasih and Rapid KL examples. The Rapid KL expansion reclassified one former out-of-scope',
        'question and added new wording. Its aggregate scores are not directly comparable with the earlier corpus.',
        'Separate conversation tests cover the operator check, verified purchase guidance, and specific abstentions.',
        'The developer drafted the questions and checked the source labels against the public pages.',
        'An independent human review of wording, translations, and gold labels is pending.',
        'The first run abstained on 8 of 9 out-of-scope questions. The personal-entitlement rule was',
        'revised after reviewing the missed abstention, then evaluated again on these same examples.',
        'The exercise covers a narrow set of known intents and is not an independent held-out study.',
        'The live answer uses keyword retrieval with a guarded semantic fallback for Penang monthly transit-pass',
        'questions. The live comparison also checks recognized service names before displaying either answer.',
        'These results compare the standalone retrievers and do not measure the added display checks.',
        'This measures source retrieval and routing. Eligibility accuracy, accessibility, and real-world impact are outside this evaluation.',
        '', '## Snapshot hashes (SHA-256)', '',
        *(f"- `{source['id']}`: `{snapshot_hash(source)}`" for source in sources),
    ])
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description='Run the offline exploratory retrieval evaluation.')
    parser.add_argument('--as-of', type=date.fromisoformat, default=date.today())
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--semantic', action='store_true', help='Evaluate both keyword and local ONNX retrieval.')
    parser.add_argument('--benchmark', type=Path, help='Explicit reviewed expansion question file.')
    parser.add_argument('--answer-criteria', type=Path, help='Reviewed fact criteria for the expansion.')
    parser.add_argument('--summarize-expansion', type=date.fromisoformat, metavar='YYYY-MM-DD',
                        help='Refresh only the manual-review section from saved expansion results.')
    args = parser.parse_args()
    expansion_root = ROOT / 'results' / 'expansion'
    if args.summarize_expansion:
        if args.benchmark or args.answer_criteria or args.output_dir or args.semantic:
            parser.error('--summarize-expansion is a standalone reporting option.')
        try:
            refresh_answer_review_summary(expansion_root / args.summarize_expansion.isoformat())
        except (OSError, ValueError) as error:
            parser.exit(1, f'{error}\n')
        return

    expansion = bool(args.benchmark or args.answer_criteria)
    output = args.output_dir or (ROOT / 'results')
    if expansion:
        if not (args.benchmark and args.answer_criteria and args.semantic):
            parser.error('Expansion requires --benchmark, --answer-criteria, and --semantic.')
        expected_output = expansion_root / args.as_of.isoformat()
        if args.output_dir and args.output_dir.resolve() != expected_output.resolve():
            parser.error(f'Expansion output must be {expected_output}.')
        output = expected_output
        if output.exists():
            parser.error(f'Expansion output already exists: {output}.')
        try:
            questions = read_csv(args.benchmark, QUESTION_FIELDS)
            criteria = read_csv(args.answer_criteria, CRITERIA_FIELDS)
            require_reviewed(questions, criteria)
        except (OSError, ValueError) as error:
            parser.error(str(error))

    sources = load_sources()
    try:
        semantic = load_semantic(sources) if args.semantic else None
    except RuntimeError as error:
        parser.exit(1, f'{error}\n')
    if expansion:
        results = evaluate_rows(questions, sources, args.as_of, semantic)
        summary = write_expansion(output, results, criteria, sources, args.as_of)
        print(summary, end='')
        return

    with (ROOT / 'data' / 'benchmark.csv').open(encoding='utf-8', newline='') as benchmark:
        results = evaluate_rows(csv.DictReader(benchmark), sources, args.as_of, semantic)
    with (ROOT / 'data' / 'source_checks.csv').open(encoding='utf-8', newline='') as checks:
        summary = report(results, sources, csv.DictReader(checks), args.as_of)
    output.mkdir(parents=True, exist_ok=True)
    with (output / 'per_query.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(results)
    (output / 'SUMMARY.md').write_text(summary, encoding='utf-8')
    print(summary, end='')


if __name__ == '__main__':
    main()
