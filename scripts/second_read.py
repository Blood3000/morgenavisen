"""Non-publishing NLI experiment. Each inference sees only one source and one draft."""
import json
import random
from urllib.parse import urlsplit
from pathlib import Path

MODEL = 'MoritzLaurer/mDeBERTa-v3-base-mnli-xnli'
ROOT = Path(__file__).resolve().parents[1]
# Synthetic challenge pairs. Expected answers never go into the model prompt.
EXTRA = [
    ('Prisen kan stige i maj.', 'Prisen kan blive højere i maj.', 'Prisen stiger med sikkerhed i maj.'),
    ('Ingen passagerer kom til skade.', 'Ingen passagerer blev skadet.', 'Flere passagerer blev skadet.'),
    ('Aarhus får 12 tog og Odense får 4 tog.', 'Der kommer 4 tog til Odense.', 'Der kommer 12 tog til Odense.'),
    ('The council rejected the proposal.', 'Rådet afviste forslaget.', 'Rådet vedtog forslaget.'),
    ('The opening was postponed from May to June.', 'Åbningen er udskudt til juni.', 'Åbningen er fremrykket til maj.'),
    ('Salget faldt med 8 procent.', 'Salget gik 8 procent tilbage.', 'Salget faldt 8 procent på grund af renten.'),
]


def pairs():
    cases, _ = json.loads((ROOT/'tests/fresh_review.json').read_text())
    publishers = {'www.bbc.co.uk': 'BBC', 'www.theguardian.com': 'The Guardian',
                  'www.dr.dk': 'DR', 'ing.dk': 'Ingeniøren', 'www.version2.dk': 'Version2',
                  'www.nasa.gov': 'NASA'}
    for url, item in cases.items():
        if item.get('change'):
            a, b = item['change']
            if item['summary'].count(a) != 1 or not item['quote']:
                raise ValueError('bad input')
            publisher = publishers[urlsplit(url).hostname]
            yield publisher + ': ' + item['quote'], item['summary'], item['summary'].replace(a, b)
    yield from EXTRA


def evaluate(classify):
    tasks = [(i, s, text, expected) for i, (s, good, bad) in enumerate(pairs())
             for text, expected in [(good, True), (bad, False)]]
    random.Random(42).shuffle(tasks)
    out = []
    for i, s, text, expected in tasks:
        label = classify(s, text)
        if label not in ('entailment', 'neutral', 'contradiction'):
            raise ValueError('unexpected model output')
        out.append((i, expected, label))
    return sorted(out)


def main():
    import torch
    import requests
    import tempfile
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    torch.set_num_threads(2)
    info = requests.get('https://huggingface.co/api/models/'+MODEL+'/revision/8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c', timeout=30)
    info.raise_for_status()
    rev = info.json()['sha']
    print('Revision', rev, flush=True)
    names = {r['rfilename'] for r in info.json()['siblings']}
    files = {'config.json','spm.model','tokenizer_config.json','tokenizer.json',
             'special_tokens_map.json'} & names
    files.add('model.safetensors' if 'model.safetensors' in names else 'pytorch_model.bin')
    with tempfile.TemporaryDirectory() as tmp:
        for name in sorted(files):
            with requests.get(f'https://huggingface.co/{MODEL}/resolve/{rev}/{name}',
                              stream=True, timeout=120) as r:
                if r.status_code != 200:
                    raise RuntimeError(f'{name} HTTP {r.status_code}')
                with (Path(tmp)/name).open('wb') as f:
                    for part in r.iter_content(1048576):
                        f.write(part)
        tokenizer = AutoTokenizer.from_pretrained(tmp, use_fast=False, local_files_only=True)
        model = AutoModelForSequenceClassification.from_pretrained(
            tmp, local_files_only=True, weights_only=True).eval()
        labels = {int(i): v.lower() for i, v in model.config.id2label.items()}
        print('Labels', labels)
        @torch.inference_mode()
        def classify(source, draft):
            encoded = tokenizer(source, draft, return_tensors='pt')
            return labels[model(**encoded).logits.argmax().item()]
        for i, expected, label in evaluate(classify):
            print('CHECK04', i, int(expected), label)


if __name__ == '__main__':
    main()
