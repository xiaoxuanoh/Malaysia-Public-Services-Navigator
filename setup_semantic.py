from hashlib import sha256
from pathlib import Path
import shutil
from urllib.request import urlopen


MODEL_DIR = Path(__file__).resolve().parent / '.models' / 'multilingual-e5-small'
REPOSITORY = 'https://huggingface.co/intfloat/multilingual-e5-small/resolve/ffdcc22/onnx/'
FILES = {
    'tokenizer.json': '0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
    'model.onnx': 'ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665',
}


def digest(path):
    hasher = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def download():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        target = MODEL_DIR / name
        if target.exists() and digest(target) == expected:
            continue
        partial = target.with_suffix('.part')
        print(f'Downloading {name}…', flush=True)
        with urlopen(f'{REPOSITORY}{name}?download=true', timeout=60) as response, partial.open('wb') as output:
            shutil.copyfileobj(response, output)
        if digest(partial) != expected:
            partial.unlink()
            raise ValueError(f'Checksum mismatch for {name}')
        partial.replace(target)
    print(f'Verified model files in {MODEL_DIR}')


if __name__ == '__main__':
    download()
