import gzip
import json
import os
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

PATH = Path('data/weather.json')
URL = 'https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=56.0361&lon=12.6136'

def collect():
    if os.getenv('MET_TERMS_ACCEPTED') != 'true':
        print('Weather disabled until project owner accepts MET terms')
        return
    now = datetime.now(timezone.utc)
    old = json.loads(PATH.read_text()) if PATH.exists() else {}
    if old.get('next_request') and now < datetime.fromisoformat(old['next_request']):
        return
    headers = {'User-Agent': 'Morgenavisen/0.2 https://github.com/Blood3000/morgenavisen', 'Accept-Encoding': 'gzip'}
    if old.get('last_modified'):
        headers['If-Modified-Since'] = old['last_modified']
    try:
        response = urlopen(Request(URL, headers=headers), timeout=20)
    except HTTPError as exc:
        if exc.code != 304:
            raise
        response = exc
    with response:
        expires = response.headers.get('Expires')
        next_request = max(now + timedelta(minutes=60), parsedate_to_datetime(expires)) if expires else now + timedelta(minutes=60)
        if response.code == 304:
            data = old
        else:
            raw = response.read()
            if response.headers.get('Content-Encoding') == 'gzip':
                raw = gzip.decompress(raw)
            forecast = json.loads(raw)['properties']
            data = {'location': 'Helsingør', 'source': 'MET Norway', 'source_url': 'https://www.yr.no/', 'license': 'https://creativecommons.org/licenses/by/4.0/', 'changes': 'Selected location and forecast fields for display', 'updated': forecast['meta']['updated_at'], 'timeseries': forecast['timeseries'], 'last_modified': response.headers.get('Last-Modified')}
        data['next_request'] = next_request.isoformat()
        PATH.parent.mkdir(exist_ok=True)
        PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

if __name__ == '__main__':
    collect()
