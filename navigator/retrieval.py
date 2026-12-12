from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit


SOURCE_PATH = Path(__file__).resolve().parents[1] / 'data' / 'sources.json'
HOSTS = {
    'www.moe.gov.my', 'www.mot.gov.my', 'www.sara.gov.my',
    'helpdesk.mysejahtera.malaysia.gov.my', 'www.jkm.gov.my', 'mykasih.com.my',
    'www.prasarana.com.my', 'myrapid.com.my',
}
LANGUAGES = ('ms', 'en', 'zh')
MAX_SOURCE_AGE_DAYS = 90
MAX_QUERY_LENGTH = 300
LIMITED_INTENTS = (
    'cancel', 'reschedule', 'book a new', 'make an appointment', 'book an appointment',
    'book appointment', 'change my appointment', 'ubat', 'medication', 'diagnose',
    'batalkan', 'batal', 'tukar tarikh', 'tempah janji temu baru',
    '取消', '改期', '改约', '新预约', '怎么预约', '预约挂号', '诊断',
    'pay me', 'my personal entitlement', 'how much will i get', 'how much can i get',
    'berapa saya dapat', 'berapa saya akan dapat', 'jumlah bantuan saya',
    '我能领多少', '我可以领多少', '我能拿多少', '我会拿到多少',
)
PERSONAL_ELIGIBILITY = (
    'am i eligible', 'do i qualify', 'am i qualified', 'adakah saya layak',
    'saya layak tak', '我符合资格', '我能领取', '我够资格',
)
CHECK_CUES = ('check', 'how can i know', 'how do i know', 'semak', '查询', '怎么知道', '如何知道')
ELIGIBILITY_TERMS = (
    'eligible', 'eligibility', 'qualify', 'qualified', 'kelayakan', 'layak', '资格',
)
SARA_GUIDANCE_TERMS = (*ELIGIBILITY_TERMS, 'faq', 'soalan lazim', '常见问题')
RAPID_KL_TERMS = ('rapid kl', 'rapidkl', 'klang valley', 'kuala lumpur', '巴生谷', '吉隆坡')
MY50_TERMS = ('my50', 'my 50')
HAN = re.compile(r'[\u3400-\u9fff]')


@dataclass(frozen=True)
class Match:
    source: dict
    score: float


@dataclass(frozen=True)
class SearchResult:
    ranked: list
    matches: list
    reason: str = ''
    referral: dict | None = None


def snapshot_hash(source):
    return sha256(json.dumps(source, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_sources(path=SOURCE_PATH):
    sources = json.loads(Path(path).read_text(encoding='utf-8'))
    seen = set()
    for source in sources:
        url = urlsplit(source['url'])
        passages = [source, *(source[key] for key in ('how', 'eligibility', 'acquisition', 'definition')
                              if key in source)]
        if (url.scheme != 'https' or url.netloc not in HOSTS or source['id'] in seen
                or source['language'] not in LANGUAGES
                or not all(source[field].strip() for field in ('title', 'agency'))
                or any(set(passage['summary']) != set(LANGUAGES)
                       or set(passage['translations']) != set(LANGUAGES) - {passage.get('language', source['language'])}
                       or not all(passage[field].strip() for field in ('heading', 'excerpt'))
                       for passage in passages)
                or not source['terms']):
            raise ValueError(f"Invalid or duplicate source: {source['id']}")
        for passage in passages:
            if 'url' in passage:
                link = urlsplit(passage['url'])
                if link.scheme != 'https' or link.netloc not in HOSTS or passage.get('language') not in LANGUAGES:
                    raise ValueError(f"Invalid passage source: {source['id']}")
                date.fromisoformat(passage['checked'])
        seen.add(source['id'])
    return sources


def normalize(value):
    value = unicodedata.normalize('NFKC', value).casefold()
    return ' '.join(re.findall(r'[^\W_]+', value))


def contains(query, term):
    term = normalize(term)
    if HAN.search(term):
        return term in query
    return bool(re.search(r'(?<![a-z0-9])' + re.escape(term) + r'(?![a-z0-9])', query))


def names_any(query, terms):
    return any(contains(query, term) for term in terms)


def query_rejection(query, language):
    if language not in LANGUAGES or not query.strip() or len(query) > MAX_QUERY_LENGTH:
        return 'empty'

    normalized = normalize(query)
    checking = any(contains(normalized, cue) for cue in CHECK_CUES)
    if (any(contains(normalized, term) for term in LIMITED_INTENTS)
            or (not checking and any(contains(normalized, term) for term in PERSONAL_ELIGIBILITY))):
        return 'weak'
    return ''


def source_status(source, today):
    if source.get('status', 'reviewed') != 'reviewed':
        return 'unavailable'
    if not 0 <= (today - date.fromisoformat(source['checked'])).days <= MAX_SOURCE_AGE_DAYS:
        return 'stale'
    return ''


def search(sources, query, language, today=None):
    today = today or date.today()
    rejection = query_rejection(query, language)
    if rejection:
        return SearchResult([], [], rejection)

    normalized = normalize(query)
    sara_guidance = any(contains(normalized, term) for term in SARA_GUIDANCE_TERMS)
    rapid_kl = names_any(normalized, RAPID_KL_TERMS)
    candidates = []
    for source in sources:
        if rapid_kl and (source['id'] == 'mot-mutiara' or
                         (source['id'] == 'rapidkl-passes' and names_any(normalized, MY50_TERMS))):
            continue
        if source['id'] == 'mykasih-foundation' and sara_guidance:
            continue
        vocabulary = source['terms']
        if source['id'] == 'sara-portal' and sara_guidance:
            vocabulary = vocabulary + source.get('alias_terms', [])
        terms = [term for term in vocabulary if contains(normalized, term)]
        if not terms:
            continue
        if 'intent_terms' in source and not any(
                contains(normalized, term) for term in source['intent_terms']):
            continue
        score = max(len(normalize(term).replace(' ', '')) for term in terms)
        candidates.append(Match(source, score))

    ranked = sorted(candidates, key=lambda match: (-match.score, match.source['id']))[:3]
    if not ranked:
        return SearchResult(ranked, [], 'weak')
    if len({match.source['area'] for match in candidates}) > 1:
        return SearchResult(ranked, [], 'ambiguous')
    top = ranked[0].source
    status = source_status(top, today)
    if status:
        return SearchResult(ranked, [], status, top)
    current = [match for match in ranked if not source_status(match.source, today)]
    return SearchResult(ranked, current)
