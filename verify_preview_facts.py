import json
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

class ExactRoute(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def json_record(body):
    return json.loads(body)

def sutta(body):
    result = []
    for item in ElementTree.fromstring(body).findall('./channel/item')[:4]:
        link = item.findtext('link', '')
        match = re.search(r'\b(?:DN|MN|SN|AN|KN|UD|ITI|SNP|DHP)\s*\d+(?:[.:]\d+)*\b', item.findtext('title', ''), re.I)
        if match and link.startswith('https://daily.readingfaithfully.org/'):
            result.append([match.group(0), item.findtext('pubDate'), link])
    return result

def verse(body):
    verse = json_record(body)['data']['verse']
    return {'reference': verse['verse_key']}

def bible(body):
    reference = re.compile(r'^(?:[1-3] )?[A-Za-z][A-Za-z ]{1,30} \d{1,3}:\d{1,3}(?:[-–]\d{1,3})?$')
    fields = {}
    def visit(obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if isinstance(value, dict):
                    visit(value)
                if isinstance(value, str) and ((key in ('reference','verse_reference','verseRef','osis') and reference.fullmatch(value)) or (key in ('version','translation') and value.lower() == 'web') or (key == 'date' and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value))):
                    fields[key] = value
    visit(json_record(body))
    return fields

def allowed(records, fields):
    return [{key: row.get(key) for key in fields} for row in records]

def cleveland(body):
    rows = [row for row in json_record(body)['data'] if row.get('share_license_status') == 'CC0']
    result = allowed(rows, ['accession_number','title','creation_date','technique','url'])
    for record, row in zip(result, rows):
        record['creators'] = [item['description'] for item in row.get('creators', [])][:3]
    return result

def register(body):
    return allowed(json_record(body)['results'][:3], ['document_number','publication_date','type','html_url'])

def nsf(body):
    return allowed(json_record(body)['response']['award'][:3], ['id','date'])

def fetch(route):
    label, url, parser = route
    try:
        with build_opener(ExactRoute()).open(Request(url, headers={'User-Agent':'Briefsona endpoint review/1.0'}), timeout=15) as response:
            body = response.read(2_000_001)
        if len(body) > 2_000_000:
            raise ValueError('oversized response')
        record = parser(body)
        print('::notice::' + label + ' ' + json.dumps(record, separators=(',', ':')), flush=True)
    except Exception as error:
        status = getattr(error, 'code', '')
        print(f'::warning::{label} {type(error).__name__} {status}', flush=True)

routes = [
    ('Daily Sutta Reading', 'https://daily.readingfaithfully.org/feed/', sutta),
    ('islamic.app', 'https://api.islamic.app/v1/verses/today', verse),
    ('Midvash', 'https://api.midvash.com/v1/votd?language=en&version=web', bible),
    ('Cleveland', 'https://openaccess-api.clevelandart.org/api/artworks/?cc0&limit=2', cleveland),
    ('Federal Register', 'https://www.federalregister.gov/api/v1/documents.json?per_page=5', register),
    ('NSF', 'https://api.nsf.gov/services/v1/awards.json?keyword=manufacturing&printFields=id,title,date&offset=1', nsf),
]
with ThreadPoolExecutor() as pool:
    list(pool.map(fetch, routes))
