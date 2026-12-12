from datetime import date

from navigator.retrieval import Match, SearchResult, query_rejection, source_status
from setup_semantic import MODEL_DIR


MODEL_ID = 'intfloat/multilingual-e5-small'
METHOD = 'multilingual_e5'
MIN_SIMILARITY = 0.80
MIN_MARGIN = 0.015


class SemanticRetriever:
    def __init__(self, sources, score_query):
        self.sources = sources
        self.score_query = score_query

    def search(self, query, language, today=None):
        rejection = query_rejection(query, language)
        if rejection:
            return SearchResult([], [], rejection)
        today = today or date.today()
        ranked = sorted(
            (Match(source, float(score)) for source, score in
             zip(self.sources, self.score_query(query), strict=True)),
            key=lambda match: (-match.score, match.source['id']),
        )[:3]
        if not ranked or ranked[0].score < MIN_SIMILARITY:
            return SearchResult(ranked, [], 'weak')
        top = ranked[0]
        status = source_status(top.source, today)
        if status:
            return SearchResult(ranked, [], status, top.source)
        if len(ranked) > 1 and top.score - ranked[1].score < MIN_MARGIN:
            return SearchResult(ranked, [], 'close_scores')
        return SearchResult(ranked, [top])


def load_semantic(sources, directory=MODEL_DIR):
    if not all((directory / name).is_file() for name in ('model.onnx', 'tokenizer.json')):
        raise RuntimeError('Model files are missing. Run python3 -B setup_semantic.py first.')
    try:
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
    except ImportError as error:
        raise RuntimeError('Install requirements-semantic.txt into your virtual environment first.') from error

    tokenizer = Tokenizer.from_file(str(directory / 'tokenizer.json'))
    tokenizer.enable_truncation(max_length=512)
    tokenizer.enable_padding()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(str(directory / 'model.onnx'), options,
                                   providers=['CPUExecutionProvider'])
    inputs = {item.name for item in session.get_inputs()}

    def encode(texts):
        encodings = tokenizer.encode_batch(texts)
        mask = np.array([encoding.attention_mask for encoding in encodings], dtype=np.int64)
        data = {
            'input_ids': np.array([encoding.ids for encoding in encodings], dtype=np.int64),
            'attention_mask': mask,
            'token_type_ids': np.array([encoding.type_ids for encoding in encodings], dtype=np.int64),
        }
        hidden = session.run(['last_hidden_state'], {name: data[name] for name in inputs})[0]
        weights = mask[..., None].astype(hidden.dtype)
        pooled = (hidden * weights).sum(axis=1) / weights.sum(axis=1)
        return pooled / np.linalg.norm(pooled, axis=1, keepdims=True)

    passages = [
        f"passage: {source['title']}. {source['heading']}. {source['excerpt']}. {source['summary']['en']}"
        for source in sources
    ]
    index = encode(passages)

    def score_query(query):
        return index @ encode([f'query: {query}'])[0]

    return SemanticRetriever(sources, score_query)
