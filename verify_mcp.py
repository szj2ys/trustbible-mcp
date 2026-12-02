"""Exercise every TrustBible MCP tool against the live server and print what came back."""
import json
import urllib.request

ENDPOINT = 'https://trustbible.org/mcp'
HEADERS = {
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/event-stream',
    'Mcp-Protocol-Version': '2025-06-18',
}
_session = None


def rpc(payload):
    global _session
    headers = dict(HEADERS)
    if _session:
        headers['Mcp-Session-Id'] = _session
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=45) as resp:
        sid = resp.headers.get('Mcp-Session-Id')
        if sid:
            _session = sid
        body = resp.read().decode('utf-8', 'ignore')
    if body.lstrip().startswith('{'):
        return json.loads(body)
    out = None
    for line in body.splitlines():
        if line.startswith('data:'):
            try:
                out = json.loads(line[5:].strip())
            except json.JSONDecodeError:
                pass
    return out


def main():
    init = rpc({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {
        'protocolVersion': '2025-06-18', 'capabilities': {},
        'clientInfo': {'name': 'trustbible-mcp-check', 'version': '1'}}})
    info = init['result']['serverInfo']
    print('server:', info['name'], info['version'], '| session:', bool(_session))
    rpc({'jsonrpc': '2.0', 'method': 'notifications/initialized', 'params': {}})

    tools = rpc({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}})['result']['tools']
    print('tools:', ', '.join(t['name'] for t in tools))

    calls = [
        ('get_passage', {'book': 'Philippians', 'chapter': 4, 'verse_start': 6, 'verse_end': 7}),
        ('search_verses', {'query': 'fear not', 'limit': 3}),
        ('list_books', {}),
    ]
    for i, (name, args) in enumerate(calls, start=3):
        res = rpc({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call',
                   'params': {'name': name, 'arguments': args}})
        if 'error' in res:
            print(f'{name}: ERROR {res["error"]}')
            continue
        text = ''.join(c.get('text', '') for c in res['result'].get('content', []))
        print(f'\n== {name} {json.dumps(args)}\n{text[:420]}')


if __name__ == '__main__':
    main()
