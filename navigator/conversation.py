from datetime import date

from navigator.presentation import render_answer, render_comparison
from navigator.retrieval import (
    ELIGIBILITY_TERMS, HAN, LANGUAGES, MY50_TERMS, RAPID_KL_TERMS, SARA_GUIDANCE_TERMS,
    SearchResult, contains, names_any, normalize, search, source_status,
)


MALAY_CUES = {
    'apa', 'apakah', 'bagaimana', 'macam', 'mana', 'dimana', 'boleh', 'nak', 'cara',
    'semak', 'bantuan', 'borang', 'sekolah', 'kelayakan', 'temujanji', 'tengok',
    'permohonan', 'untuk', 'saya', 'itu', 'pas', 'pejabat',
}
ENGLISH_CUES = {'what', 'where', 'how', 'when', 'which', 'does', 'is', 'can'}
HOW_CUES = ('work', 'works', 'cashless', 'berfungsi', 'tanpa tunai', '运作', '无现金')
FOLLOW_UPS = {
    'how does it work', 'how does that work', 'how does the programme work',
    'bagaimana ia berfungsi', 'macam mana ia berfungsi', 'bagaimana caranya',
    '它是怎么运作的', '它怎么运作', '它是如何运作的', '怎么运作', '如何运作',
}
ELIGIBILITY_FOLLOW_UPS = {
    'how can i check if i qualify', 'how do i check if i qualify', 'how can i check my eligibility',
    'how do i check my eligibility', 'macam mana nak semak kelayakan', 'bagaimana saya semak kelayakan',
    '怎么查询资格', '如何查询资格',
}
PENANG_PASS_CUES = (
    ('penang', 'pulau pinang', '槟城'),
    ('monthly pass', 'monthly travel pass', 'pas bulanan', 'pas perjalanan bulanan', '月票'),
    ('bus', 'buses', 'ferry', 'ferries', 'bas', 'feri', '巴士', '公交', '渡轮'),
)
RAPID_KL_PASS_CUES = ('pass', 'passes', 'pas', '通票', '月票', '乘车票')
OTHER_RAPID_KL_PASSES = ('rapid bulanan', 'rapid kembara', 'rapid keluarga')
NAMED_SERVICES = {
    'kpm-bap': ('bap', 'bantuan awal persekolahan'),
    'mot-mutiara': ('mutiara pass', 'pas mutiara', '珍珠月票'),
    'rapidkl-passes': ('rapid kota', *OTHER_RAPID_KL_PASSES),
    'sara-portal': ('sara', 'sumbangan asas rahmah'),
    'mysejahtera-appointments': ('mysejahtera', 'my sejahtera'),
    'jkm-assistance': ('jkm', 'jkm18', 'jabatan kebajikan masyarakat'),
}
DEFINITION_CUES = ('what is', 'what does sara mean', 'apa itu', 'apakah', '什么是', '是什么')
ACQUISITION_CUES = (
    'buy', 'purchase', 'get the pass', 'get the mutiara pass', 'get a mutiara pass',
    'get mutiara pass', 'get it', 'pick up', 'beli', 'dapatkan',
    '哪里买', '购买', '怎么买', '在哪里买', '哪里办', '怎么领',
)
SPECIFIC_DETAIL_CUES = (
    'online', 'website to buy', 'price', 'cost', 'fee', 'fees', 'how much', 'renew',
    'opening hours', 'what time', 'documents', 'cash', 'discount', 'refund', 'harga', 'berapa', 'waktu operasi',
    'dalam talian', 'perbaharui', '续期', '续费', '网上', '线上', '多少钱', '价格', '营业时间',
)
PASS_FOLLOW_UPS = {
    'where can i get it', 'where do i get it', 'where can i buy it', 'where do i buy it',
    'where can i purchase it', 'how do i get it', 'how much is it', 'can i buy it online',
    'di mana boleh beli', 'di mana saya boleh beli', 'macam mana nak beli',
    '在哪里买', '哪里买', '怎么买', '哪里办理', '可以网上买吗', '多少钱',
}


def detect_language(query):
    if HAN.search(query):
        return 'zh'
    words = set(normalize(query).split())
    return 'ms' if MALAY_CUES & words and not ENGLISH_CUES & words else 'en'


def with_pass_context(query, normalized, previous_topic):
    service = {'mot-mutiara': 'Mutiara Pass', 'rapidkl-my50': 'Rapid KL My50'}.get(previous_topic)
    if service and normalized in PASS_FOLLOW_UPS:
        return f'{query} {service}'
    return query


def is_penang_pass_query(normalized):
    return (all(any(contains(normalized, cue) for cue in group) for group in PENANG_PASS_CUES)
            and not names_any(normalized, RAPID_KL_TERMS))


def check_named_service(result, normalized):
    if result.reason == 'empty':
        return result
    expected = {source_id for source_id, cues in NAMED_SERVICES.items()
                if any(contains(normalized, cue) for cue in cues)}
    rapid_kl = names_any(normalized, RAPID_KL_TERMS)
    my50 = names_any(normalized, MY50_TERMS)
    if rapid_kl:
        if my50:
            expected.add('rapidkl-my50')
        else:
            if not expected and not names_any(normalized, RAPID_KL_PASS_CUES):
                return SearchResult(result.ranked, [], 'rapid_kl_uncovered')
            expected.add('rapidkl-passes')
    elif my50:
        if 'mot-mutiara' not in expected and not names_any(normalized, PENANG_PASS_CUES[0]):
            return SearchResult(result.ranked, [], 'clarify_my50')
        expected.add('mot-mutiara')
    if any(contains(normalized, cue) for cue in ('mykasih', 'my kasih')):
        sara_guidance = ('sara-portal' in expected or
                         any(contains(normalized, cue) for cue in SARA_GUIDANCE_TERMS))
        expected.add('sara-portal' if sara_guidance else 'mykasih-foundation')
    if len(expected) > 1:
        return SearchResult(result.ranked, [], 'ambiguous')
    if expected and result.matches and result.matches[0].source['id'] not in expected:
        return SearchResult(result.ranked, [], 'service_mismatch')
    return result


def answer_details(result, normalized, today, how_follow_up=False):
    topic = result.matches[0].source['id'] if result.matches else ''
    if not topic:
        return result, '', ''
    source = result.matches[0].source
    acquisition = names_any(normalized, ACQUISITION_CUES)
    if topic == 'mot-mutiara':
        acquisition = acquisition or names_any(normalized, ('apply for', 'mohon', 'daftar', '办理'))
    if topic in ('rapidkl-my50', 'rapidkl-passes'):
        acquisition = acquisition or names_any(normalized, ('get', 'apply for', 'mohon', '办理'))
    detail_cues = SPECIFIC_DETAIL_CUES
    if topic == 'rapidkl-my50':
        detail_cues = tuple(cue for cue in detail_cues if cue not in ('online', 'website to buy', 'dalam talian', '网上', '线上'))
    specific_detail = names_any(normalized, detail_cues)
    if topic == 'rapidkl-passes' and names_any(normalized, OTHER_RAPID_KL_PASSES):
        specific_detail = specific_detail or acquisition
    if acquisition or (topic in ('mot-mutiara', 'rapidkl-my50', 'rapidkl-passes') and specific_detail):
        guidance = source.get('acquisition')
        if (acquisition and not specific_detail and guidance
                and not source_status({**source, **guidance}, today or date.today())):
            return SearchResult(result.ranked, [result.matches[0]]), topic, 'acquisition'
        return SearchResult(result.ranked, [], 'unsupported_intent', source), topic, ''
    if topic == 'mykasih-foundation' and (
            how_follow_up or any(contains(normalized, cue) for cue in HOW_CUES)):
        return result, topic, 'how'
    if topic == 'sara-portal' and any(contains(normalized, cue) for cue in ELIGIBILITY_TERMS):
        return result, topic, 'eligibility'
    if topic == 'sara-portal' and any(contains(normalized, cue) for cue in DEFINITION_CUES):
        return result, topic, 'definition'
    return result, topic, ''


def compare_answers(sources, query, language, today, semantic_search, *, previous_topic=''):
    language = language if language in LANGUAGES else detect_language(query)
    normalized = normalize(query)
    lookup = with_pass_context(query, normalized, previous_topic)
    named_query = normalize(lookup)
    keyword, topic, keyword_passage = answer_details(
        check_named_service(search(sources, lookup, language, today), named_query), normalized, today)
    semantic, semantic_topic, semantic_passage = answer_details(
        check_named_service(semantic_search(lookup, language, today), named_query), normalized, today)
    if not topic and semantic_topic == 'mot-mutiara' and is_penang_pass_query(normalized):
        topic = semantic_topic
    return render_comparison(language, keyword, semantic, keyword_passage, semantic_passage), topic


def answer(sources, query, language, previous_topic='', today=None, *, semantic_search=None):
    language = language if language in LANGUAGES else detect_language(query)
    normalized = normalize(query)
    follow_up = previous_topic == 'mykasih-foundation' and normalized in FOLLOW_UPS
    lookup = 'how does mykasih work' if follow_up else with_pass_context(query, normalized, previous_topic)
    if previous_topic in ('mykasih-foundation', 'sara-portal') and normalized in ELIGIBILITY_FOLLOW_UPS:
        lookup = f'{query} SARA'
    result = search(sources, lookup, language, today)
    used_semantic = False
    if (semantic_search is not None and result.reason == 'weak' and not result.ranked
            and is_penang_pass_query(normalized)):
        candidate = semantic_search(query, language, today)
        if candidate.matches and candidate.matches[0].source['id'] == 'mot-mutiara':
            result = candidate
            used_semantic = True
    result, topic, passage = answer_details(check_named_service(result, normalize(lookup)),
                                            normalized, today, follow_up)
    return render_answer(language, result, passage, used_semantic=used_semantic), topic
