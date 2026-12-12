from html import escape


LABELS = {
    'en': {
        'title': 'Malaysia Public Services Navigator',
        'notice': 'Local coursework prototype. Use general questions and leave out personal details. Confirm requirements with the responsible agency.',
        'language': 'Language', 'question': 'Public-service question', 'submit': 'Search',
        'auto': 'Detect from question', 'answer': 'Answer', 'translation': 'Translated excerpt',
        'pending': 'Searching…', 'check_sara': 'Open the official SARA portal',
        'compare': 'Compare retrieval methods', 'comparison': 'Answer comparison',
        'keyword': 'Keyword answer', 'semantic': 'Semantic answer (local E5)', 'rankings': 'Show rankings',
        'semantic_method': 'Local semantic retrieval · Penang pass fallback',
        'open_source': 'Read the official MOT guidance',
        'rank_note': 'Experimental comparison for this question. Name the service explicitly. Ranking scores use different scales.',
        'no_candidates': 'No candidates',
        'clear': 'Clear conversation', 'failed': 'Search failed. Check that the local app is running and try again.',
        'example': 'For example: Where can I see my booked MySejahtera appointment?',
        'coverage': 'Source coverage', 'results': 'Matched official sources',
        'checked': 'Last checked', 'original': 'Source excerpt', 'source': 'Open official source',
        'method': 'Retrieval method: curated keyword matching',
        'weak': 'I could not verify an answer from the available sources. Check Source coverage or contact the responsible agency.',
        'unsupported_intent': 'I could not verify that specific detail. Check the official source or confirm with the provider.',
        'ambiguous': 'The question matched multiple service areas. Ask about one service at a time.',
        'close_scores': 'The leading sources scored too close together to verify an answer.',
        'clarify_my50': 'Do you mean Rapid KL My50 or Penang’s Mutiara Pass?',
        'rapid_kl_uncovered': 'I could not verify that Rapid KL detail. I can help with its pass list and My50 purchase guidance.',
        'service_mismatch': 'The top-ranked source did not match the service you named, so I could not verify an answer.',
        'stale': 'The matching source needs a fresh review. Check the official page directly.',
        'unavailable': 'The matching source is pending review. Check the official page directly.',
        'empty': 'Enter a question of up to 300 characters.',
    },
    'ms': {
        'title': 'Panduan Perkhidmatan Awam Malaysia',
        'notice': 'Prototaip kerja kursus setempat. Tanya soalan umum tanpa butiran peribadi. Sahkan syarat dengan agensi yang bertanggungjawab.',
        'language': 'Bahasa', 'question': 'Soalan perkhidmatan awam', 'submit': 'Cari',
        'auto': 'Kesan daripada soalan', 'answer': 'Jawapan', 'translation': 'Terjemahan petikan',
        'pending': 'Sedang mencari…', 'check_sara': 'Buka portal rasmi SARA',
        'compare': 'Bandingkan kaedah carian', 'comparison': 'Perbandingan jawapan',
        'keyword': 'Jawapan kata kunci', 'semantic': 'Jawapan semantik (E5 setempat)', 'rankings': 'Lihat kedudukan sumber',
        'semantic_method': 'Carian semantik setempat · Pas Pulau Pinang',
        'open_source': 'Baca panduan rasmi MOT',
        'rank_note': 'Perbandingan percubaan untuk soalan ini. Nyatakan nama perkhidmatan. Skala skor berbeza.',
        'no_candidates': 'Tiada calon',
        'clear': 'Kosongkan perbualan', 'failed': 'Carian gagal. Pastikan aplikasi setempat sedang berjalan dan cuba lagi.',
        'example': 'Contoh: Di mana saya boleh semak janji temu yang telah ditempah dalam MySejahtera?',
        'coverage': 'Liputan sumber', 'results': 'Sumber rasmi yang sepadan',
        'checked': 'Semakan terakhir', 'original': 'Petikan sumber', 'source': 'Buka sumber rasmi',
        'method': 'Kaedah carian: padanan kata kunci terpilih',
        'weak': 'Jawapan tidak dapat disahkan daripada sumber yang tersedia. Lihat Liputan sumber atau hubungi agensi berkenaan.',
        'unsupported_intent': 'Saya tidak dapat mengesahkan butiran itu. Rujuk sumber rasmi atau semak dengan penyedia perkhidmatan.',
        'ambiguous': 'Soalan sepadan dengan beberapa bidang. Tanya tentang satu perkhidmatan pada satu masa.',
        'close_scores': 'Skor sumber teratas terlalu hampir untuk mengesahkan jawapan.',
        'clarify_my50': 'Adakah anda maksudkan My50 Rapid KL atau Pas Mutiara Pulau Pinang?',
        'rapid_kl_uncovered': 'Saya tidak dapat mengesahkan butiran Rapid KL itu. Saya boleh membantu dengan senarai pas dan panduan pembelian My50.',
        'service_mismatch': 'Sumber di kedudukan teratas tidak sepadan dengan perkhidmatan yang anda nyatakan.',
        'stale': 'Sumber yang sepadan perlu disemak semula. Sila rujuk terus laman rasmi.',
        'unavailable': 'Sumber yang sepadan sedang menunggu semakan. Sila rujuk terus laman rasmi.',
        'empty': 'Masukkan soalan sehingga 300 aksara.',
    },
    'zh': {
        'title': '马来西亚公共服务导航',
        'notice': '仅在本机运行的课程原型。请提出一般问题，避免输入个人资料。具体要求请向主管机构确认。',
        'language': '语言', 'question': '公共服务问题', 'submit': '搜索',
        'auto': '从问题自动识别', 'answer': '回答', 'translation': '原文译文',
        'pending': '正在搜索…', 'check_sara': '打开 SARA 官方网站',
        'compare': '比较检索方式', 'comparison': '回答对比',
        'keyword': '关键词检索回答', 'semantic': '语义检索回答（本地 E5）', 'rankings': '查看排名',
        'semantic_method': '本地语义检索 · 槟城月票补充匹配',
        'open_source': '查阅交通部官方指南',
        'rank_note': '此问题的实验对比。请明确写出服务名称。两种方法的分数采用不同量表。',
        'no_candidates': '没有候选来源',
        'clear': '清空对话', 'failed': '搜索失败。请确认本地应用正在运行，然后重试。',
        'example': '例如：怎么查看 MySejahtera 中已预约的门诊？',
        'coverage': '来源覆盖范围', 'results': '匹配的官方来源',
        'checked': '最近核查日期', 'original': '原文摘录', 'source': '打开官方来源',
        'method': '检索方式：人工整理的关键词匹配',
        'weak': '现有来源无法核实答案。请查看来源覆盖范围或联系主管机构。',
        'unsupported_intent': '我无法核实这个具体问题。请查阅官方来源，或向服务机构确认。',
        'ambiguous': '问题匹配到多个服务领域，请一次只询问一项服务。',
        'close_scores': '排名靠前的来源分数过于接近，无法核实答案。',
        'clarify_my50': '您指的是 Rapid KL 的 My50，还是槟城的 Mutiara Pass？',
        'rapid_kl_uncovered': '我无法核实这项 Rapid KL 信息。我可以提供通票列表和 My50 购买指南。',
        'service_mismatch': '排名第一的来源与您提到的服务不符，因此无法核实答案。',
        'stale': '匹配来源需要重新核查，请直接查阅官方页面。',
        'unavailable': '匹配来源正在等待核查，请直接查阅官方页面。',
        'empty': '请输入不超过 300 个字符的问题。',
    },
}
LANGUAGE_NAMES = {'ms': 'Bahasa Melayu', 'en': 'English', 'zh': '简体中文'}
STYLES = """
body{font:1rem/1.55 system-ui,sans-serif;margin:0;color:#172727;background:#f4f8f6}
main{max-width:46rem;padding:2rem 1rem 0;margin:auto}
h1,h2,h3{line-height:1.2}h1{font-size:clamp(1.65rem,4vw,2.4rem);margin:0}
header{border-bottom:1px solid #ccd9d3;padding-bottom:1rem;margin-bottom:1rem}
header p{color:#425750;margin:.65rem 0;max-width:60ch}
.tools,.composer-controls{display:flex;align-items:center;flex-wrap:wrap;gap:.65rem 1rem}
.composer-controls{justify-content:space-between}
form,article{background:white;border:1px solid #c4d4ce;border-radius:.75rem;padding:1rem}
form{position:sticky;bottom:0;margin-top:1rem;box-shadow:0 -.3rem 1rem #173e3212}
label{font-weight:650}
label[for=query]{display:block;margin-bottom:.3rem}
textarea,select,button{font:inherit;padding:.45rem}
textarea{width:100%;box-sizing:border-box;resize:vertical;display:block;margin-bottom:.55rem}
button{background:#174e42;color:white;border:0;border-radius:.3rem;padding:.55rem 1.1rem}
button:disabled{opacity:.65;cursor:wait}
a{color:#145c4c}blockquote{border-left:3px solid #65887b;margin-left:0;padding-left:1rem}
.turn{display:flow-root;margin:1rem 0 1.5rem;scroll-margin-top:1rem}
.question{width:fit-content;max-width:min(85%,55ch);margin:0 0 .65rem auto;
background:#deeee7;border-radius:.8rem .8rem .2rem .8rem;padding:.55rem .85rem;
overflow-wrap:anywhere;white-space:pre-wrap}
.answer-heading{font-size:.95rem;color:#425750;margin:.5rem 0}
.answer-copy{margin:0 0 .65rem;max-width:65ch}
details summary{cursor:pointer}article details{border-top:1px solid #e0e9e5;padding-top:.55rem}
article small{display:block;color:#425750}
#clear{background:#e6f0eb;color:#172727}
#search-error{margin:.5rem 0 0;color:#852a2a}
.rank-columns{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.65rem}
.ranks{margin-top:.65rem}.comparison-card{background:white;border:1px solid #c4d4ce;
border-radius:.75rem;padding:1rem;min-width:0;overflow-wrap:anywhere}
.comparison-card h3{margin:0 0 .65rem}.comparison-card article{padding:0;border:0}
.ranking{margin-top:.75rem;border-top:1px solid #e0e9e5;padding-top:.55rem}
.ranking ol{padding-left:1.3rem}
"""


def source_link(source, label):
    return f'<a target="_blank" rel="noreferrer" href="{escape(source["url"])}">{escape(label)}</a>'


def answer_body(language, result, passage_key='', *, method_key='method', action_key=''):
    labels = LABELS[language]
    if result.reason:
        referral = source_link(result.referral, result.referral['title']) if result.referral else ''
        return f'<article><p class="answer-copy">{labels[result.reason]}</p>{referral}</article>'

    cards = []
    for match in result.matches:
        passage = match.source.get(passage_key, match.source)
        source = {**match.source, **passage}
        link_label = ('check_sara' if passage_key == 'eligibility' else
                      'source' if passage_key == 'acquisition' else action_key)
        action = f'<p>{source_link(source, labels[link_label])}</p>' if link_label else ''
        source_language = source['language']
        original_label = f'{labels["original"]} ({LANGUAGE_NAMES[source_language]})'
        original = (f'<p lang="{source_language}"><strong>{escape(passage["heading"])}</strong></p>'
                    f'<blockquote lang="{source_language}">{escape(passage["excerpt"])}</blockquote>')
        if language != source_language:
            evidence = (f'<p>{labels["translation"]}</p>'
                        f'<blockquote>{escape(passage["translations"][language])}</blockquote>'
                        f'<details><summary>{original_label}</summary>{original}</details>')
        else:
            evidence = f'<p>{original_label}</p>{original}'
        cards.append(f"""
            <article><p class="answer-copy">{escape(passage['summary'][language])}</p>{action}
            <details><summary>{labels['results']}</summary>
            <p>{source_link(source, source['title'])}<br>
            {escape(source['agency'])} · {labels['checked']} <time>{escape(source['checked'])}</time></p>
            {evidence}<small>{labels[method_key]}</small></details></article>""")
    return ''.join(cards)


def render_answer(language, result, passage_key='', *, used_semantic=False):
    page_language = 'zh-Hans' if language == 'zh' else language
    body = answer_body(language, result, passage_key,
                       method_key='semantic_method' if used_semantic else 'method',
                       action_key='open_source' if used_semantic else '')
    return (f'<section lang="{page_language}"><h2 class="answer-heading" tabindex="-1">'
            f'{LABELS[language]["answer"]}</h2>{body}</section>')


def render_comparison(language, keyword, semantic, keyword_passage='', semantic_passage=''):
    labels = LABELS[language]
    cards = []
    for key, result, passage in (('keyword', keyword, keyword_passage),
                                 ('semantic', semantic, semantic_passage)):
        candidates = ''.join(
            f'<li>{source_link(match.source, match.source["title"])} '
            f'<small>({match.score:.3f})</small></li>'
            for match in result.ranked
        )
        ranking = f'<ol>{candidates}</ol>' if candidates else f'<p>{labels["no_candidates"]}</p>'
        body = answer_body(language, result, passage, method_key='method' if key == 'keyword' else 'semantic',
                           action_key='source')
        cards.append(f'<section class="comparison-card"><h3>{labels[key]}</h3>{body}'
                     f'<details class="ranking"><summary>{labels["rankings"]}</summary>{ranking}</details></section>')
    page_language = 'zh-Hans' if language == 'zh' else language
    return (f'<section class="ranks" lang="{page_language}"><h2 class="answer-heading" tabindex="-1">{labels["comparison"]}</h2>'
            f'<p>{labels["rank_note"]}</p><div class="rank-columns">{"".join(cards)}</div></section>')


def render(language, sources, outcome='', selected='auto', compare_available=False, compare_checked=False):
    labels = LABELS[language]
    names = {'auto': labels['auto'], **LANGUAGE_NAMES}
    options = ''.join(
        f'<option value="{code}"{" selected" if code == selected else ""}>{name}</option>'
        for code, name in names.items()
    )
    coverage = ''.join(
        f'<li>{source_link(source, source["title"])} ({LANGUAGE_NAMES[source["language"]]})</li>'
        for source in sources
    )
    page_language = 'zh-Hans' if language == 'zh' else language
    compare = (f'<label><input type="checkbox" name="compare" value="1"'
               f'{" checked" if compare_checked else ""}> {labels["compare"]}</label>'
               if compare_available else '')
    return f"""<!doctype html>
<html lang="{page_language}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{labels['title']}</title><style>{STYLES}</style><script defer src="/conversation.js"></script></head>
<body><main><header><h1>{labels['title']}</h1><p>{labels['notice']}</p>
<div class="tools"><details><summary>{labels['coverage']}</summary><ul>{coverage}</ul></details>
<button type="button" id="clear" hidden>{labels['clear']}</button>
</div></header>
<div id="conversation" aria-live="polite">{outcome}</div>
<form method="post" action="/" autocomplete="off" data-error="{escape(labels['failed'])}"
data-pending="{labels['pending']}">
<label for="query">{labels['question']}</label>
<textarea name="query" id="query" rows="2" maxlength="300" required placeholder="{escape(labels['example'])}"></textarea>
<div class="composer-controls"><div><label for="language">{labels['language']}</label>
<select name="language" id="language">{options}</select></div>{compare}
<button type="submit">{labels['submit']}</button></div>
<p id="search-error" role="alert" hidden></p></form></main></body></html>"""
