from collections import defaultdict
import csv
from datetime import date
import re

from navigator.retrieval import LANGUAGES, snapshot_hash
from navigator.semantic import MIN_MARGIN, MIN_SIMILARITY, MODEL_ID


REVIEW_FIELDS = ('wording_review_status', 'translation_review_status', 'expected_source_review_status')
QUESTION_FIELDS = (
    'query_id', 'language', 'service_area', 'query_text', 'expected_agency', 'acceptable_source_ids',
    'intent', 'review_notes', *REVIEW_FIELDS,
)
CRITERIA_FIELDS = (
    'intent_id', 'fact_id', 'required_fact', 'acceptable_source_id', 'expected_passage',
    'evidence_url', 'criterion_review_status', 'reviewer_notes',
)
RESULT_FIELDS = (
    'query_id', 'language', 'service_area', 'method', 'acceptable_source_ids', 'ranked_source_ids',
    'ranked_scores', 'first_relevant_rank', 'accepted_source_ids', 'expected_source_outcome',
    'abstention_reason',
)
ANSWER_FIELDS = (
    'query_id', 'method', 'fact_id', 'answer_outcome', 'fact_present', 'supported_by_cited_passage',
    'cited_url', 'cited_passage', 'reviewer_notes', 'review_status',
)
MANUAL_HEADING = '## Manual answer review\n'


def read_csv(path, required_fields=()):
    with path.open(encoding='utf-8', newline='') as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not set(required_fields) <= set(reader.fieldnames):
            raise ValueError(f'Missing required columns in {path}')
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f'Malformed CSV row in {path}')
        return rows


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def require_reviewed(questions, criteria):
    expected_ids = {f'D{number:02d}-{language}' for number in range(1, 9) for language in LANGUAGES}
    if len(questions) != len(expected_ids) or {row['query_id'] for row in questions} != expected_ids:
        raise ValueError('Expansion requires one row for each of the 24 stable question IDs.')
    labels = {}
    for row in questions:
        intent_id, language = row['query_id'].split('-')
        shared = ('service_area', 'expected_agency', 'acceptable_source_ids', 'intent')
        label = tuple(row[field] for field in shared)
        if (row['language'] != language or row['service_area'] == 'out' or not all(label)
                or not row['query_text'].strip() or labels.setdefault(intent_id, label) != label):
            raise ValueError(f'Invalid or inconsistent expansion question: {row["query_id"]}')

    seen = set()
    for row in criteria:
        intent_id, fact_id = row['intent_id'], row['fact_id']
        if (intent_id not in labels or not re.fullmatch(rf'{intent_id}-F[0-9]{{2}}', fact_id)
                or fact_id in seen or row['acceptable_source_id'] not in labels[intent_id][2].split('|')
                or not all(row[field].strip() for field in ('required_fact', 'expected_passage', 'evidence_url'))):
            raise ValueError(f'Invalid or inconsistent answer criterion: {fact_id}')
        seen.add(fact_id)
    if {row['intent_id'] for row in criteria} != labels.keys():
        raise ValueError('Each expansion intent must have answer criteria.')

    pending_questions = sum(any(row[field] != 'reviewed' for field in REVIEW_FIELDS) for row in questions)
    pending_criteria = sum(row['criterion_review_status'] != 'reviewed' for row in criteria)
    if pending_questions or pending_criteria:
        raise ValueError(f'Expansion pending review: {pending_questions} questions and {pending_criteria} facts.')


def expansion_rows(results):
    outcomes = {'displayed_gold': 'accepted', 'abstained_in_scope': 'withheld',
                'wrong_source': 'wrong_source_accepted'}
    return [
        {**{field: row[field] for field in RESULT_FIELDS[:8]},
         'accepted_source_ids': row['displayed_source_ids'],
         'expected_source_outcome': outcomes[row['outcome']], 'abstention_reason': row['abstention']}
        for row in results
    ]


def manual_report(results, review):
    expected = {(row['query_id'], row['method']) for row in results}
    groups = defaultdict(list)
    keys = set()
    for row in review:
        key = (row['query_id'], row['method'])
        fact = (*key, row['fact_id'])
        if key not in expected or fact in keys or row['review_status'] not in ('pending_review', 'reviewed'):
            raise ValueError(f'Invalid answer review row: {fact}')
        if row['review_status'] == 'reviewed':
            outcome, present, supported = (row[field] for field in ANSWER_FIELDS[3:6])
            if (outcome not in ('answered', 'clarified', 'abstained') or present not in ('yes', 'no')
                    or supported not in ('yes', 'no', 'not_applicable')
                    or (outcome != 'answered' and present != 'no')
                    or (present == 'no' and supported != 'not_applicable')
                    or (present == 'yes' and supported == 'not_applicable')
                    or (supported == 'yes' and not (row['cited_url'].strip() and row['cited_passage'].strip()))):
                raise ValueError(f'Incomplete or inconsistent answer review: {fact}')
        keys.add(fact)
        groups[key].append(row)
    if set(groups) != expected:
        raise ValueError('Missing answer review rows for one or more question and method pairs.')

    fact_sets = {}
    totals = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    for (query_id, method), rows in groups.items():
        intent_id = query_id.split('-')[0]
        facts = {row['fact_id'] for row in rows}
        if fact_sets.setdefault(intent_id, facts) != facts:
            raise ValueError(f'Mismatched fact rows for {query_id} and {method}')
        reviewed = [row for row in rows if row['review_status'] == 'reviewed']
        done = len(reviewed) == len(rows)
        if len({row['answer_outcome'] for row in reviewed}) > 1:
            raise ValueError(f'Conflicting answer outcomes for {query_id} and {method}')
        counts = totals[method]
        counts[0] += 1
        counts[1] += done
        counts[2] += not done
        counts[3] += done and all(row['supported_by_cited_passage'] == 'yes' for row in rows)
        counts[4] += sum(row['fact_present'] == 'yes' for row in reviewed)
        counts[5] += sum(row['supported_by_cited_passage'] == 'yes' for row in reviewed)
    lines = [
        MANUAL_HEADING.rstrip(), '',
        'Manual review covers rendered comparison cards. Retrieval metrics above do not score their text.',
        'A turn is fully supported only when all required facts are present and supported by the cited passages.', '',
        '| Method | Turns | Reviewed turns | Pending turns | Fully supported turns | Reviewed facts present | Reviewed facts supported |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ]
    lines.extend(f'| {method} | ' + ' | '.join(map(str, counts)) + ' |' for method, counts in totals.items())
    return '\n'.join(lines) + '\n'


def expansion_summary(rows, sources, as_of):
    lines = [
        '# Expansion set evaluation', '',
        f'Run date: {date.today().isoformat()}. Source freshness evaluated as of {as_of.isoformat()}.',
        f'Questions: {len({row["query_id"] for row in rows})}. Indexed sources: {len(sources)}.',
        'Question wording, translation equivalence, expected sources, and answer criteria marked reviewed before the run.',
        'Expansion set only. No combined figures or claim of an independent held-out test.', '',
        f'Fixed settings: curated keyword baseline and `{MODEL_ID}` (ONNX revision `ffdcc22`).',
        f'E5 minimum similarity: {MIN_SIMILARITY}. Minimum first–second margin: {MIN_MARGIN}.',
        'Source-level recall is counted before acceptance. All expansion questions are in scope.', '',
        '| Method | Group | Questions | Recall@1 | Recall@3 | Expected accepted | In-scope abstentions | Wrong source accepted |',
        '|---|---|---:|---:|---:|---:|---:|---:|',
    ]
    for method in dict.fromkeys(row['method'] for row in rows):
        method_rows = [row for row in rows if row['method'] == method]
        groups = [('Overall', method_rows)]
        for key in ('language', 'service_area'):
            for value in sorted({row[key] for row in method_rows}):
                groups.append((f'{key.replace("_", " ")}: {value}', [row for row in method_rows if row[key] == value]))
        for label, group in groups:
            count = len(group)
            ranks = [row['first_relevant_rank'] for row in group]
            metrics = (ranks.count(1), sum(rank is not None and rank <= 3 for rank in ranks),
                       sum(row['expected_source_outcome'] == 'accepted' for row in group),
                       sum(bool(row['abstention_reason']) for row in group),
                       sum(row['expected_source_outcome'] == 'wrong_source_accepted' for row in group))
            lines.append(f'| {method} | {label} | {count} | ' +
                         ' | '.join(f'{metric}/{count} ({metric / count:.0%})' for metric in metrics) + ' |')
    lines.extend(['', '## Corpus snapshot hashes (SHA-256)', '',
                  *(f"- `{source['id']}`: `{snapshot_hash(source)}`" for source in sources), '', ''])
    return '\n'.join(lines)


def write_expansion(output, results, criteria, sources, as_of):
    rows = expansion_rows(results)
    facts = defaultdict(list)
    for criterion in criteria:
        facts[criterion['intent_id']].append(criterion['fact_id'])
    review = [
        dict.fromkeys(ANSWER_FIELDS, '') | {
            'query_id': row['query_id'], 'method': row['method'], 'fact_id': fact,
            'review_status': 'pending_review',
        }
        for row in rows for fact in facts[row['query_id'].split('-')[0]]
    ]
    summary = expansion_summary(rows, sources, as_of) + manual_report(rows, review)
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output / 'per_query.csv', RESULT_FIELDS, rows)
    write_csv(output / 'answer_review.csv', ANSWER_FIELDS, review)
    (output / 'SUMMARY.md').write_text(summary, encoding='utf-8')
    return summary


def refresh_answer_review_summary(output):
    results = read_csv(output / 'per_query.csv', RESULT_FIELDS)
    review = read_csv(output / 'answer_review.csv', ANSWER_FIELDS)
    summary_path = output / 'SUMMARY.md'
    prefix, marker, _ = summary_path.read_text(encoding='utf-8').partition(MANUAL_HEADING)
    if not marker or not prefix.startswith('# Expansion set evaluation\n'):
        raise ValueError('Not an expansion-set summary.')
    summary_path.write_text(prefix + manual_report(results, review), encoding='utf-8')
