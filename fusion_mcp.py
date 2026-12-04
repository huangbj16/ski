"""Small client for Fusion's built-in MCP server.

Turn the server on in Fusion first: Preferences > General > API >
"Fusion MCP Server (runs locally on this device)". Fusion must stay open.

  python fusion_mcp.py tools                        list the server's tools
  python fusion_mcp.py script FILE [--read-only]    run a Python script inside Fusion
  python fusion_mcp.py export [--roll]              run ExportTimeline on the active design

"export" without --roll runs read-only: Fusion itself refuses any change to the
design. With --roll the timeline marker is stepped back through every feature to
read feature inputs, then put back.
"""

import json
import os
import sys
import urllib.error
import urllib.request

URL = os.environ.get('FUSION_MCP_URL', 'http://127.0.0.1:27182/mcp')
HERE = os.path.dirname(os.path.abspath(__file__))

EXPORT_WRAPPER = '''
import importlib.util, json, os
import adsk.core, adsk.fusion

SCRIPT = %(script)r
ROLL = %(roll)r


def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    if not design:
        print('No active design: open one in the Design workspace.')
        return
    spec = importlib.util.spec_from_file_location('ExportTimelineModule', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    data = module.collect(app, design, ROLL)
    folder, name = module.default_path(app)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    with open(path, 'w', encoding='utf-8') as handle:
        handle.write(module.to_json(data))
        handle.write('\\n')
    steps = data['timeline']['steps']
    print(json.dumps({
        'path': path,
        'document': data.get('document'),
        'steps': len(steps),
        'parameters': len(data['parameters']),
        'components': len(data['components']),
        'stepsWithUnreadable': sum(1 for s in steps if s.get('unreadable')),
        'scriptWarnings': data.get('scriptWarnings', [])[:20],
    }, indent=1))
'''


class Client:
    """MCP over Streamable HTTP, just enough for request/response tool calls."""

    def __init__(self, url=URL):
        self.url = url
        self.session = None
        self.next_id = 0
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _post(self, payload, timeout=900):
        headers = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
        if self.session:
            headers['Mcp-Session-Id'] = self.session
        request = urllib.request.Request(self.url, data=json.dumps(payload).encode('utf-8'),
                                         headers=headers, method='POST')
        with self.opener.open(request, timeout=timeout) as response:
            self.session = response.headers.get('Mcp-Session-Id') or self.session
            content_type = response.headers.get('Content-Type', '')
            body = response.read().decode('utf-8', 'replace')
        if not body.strip():
            return None
        if 'text/event-stream' in content_type:
            messages = []
            for line in body.splitlines():
                if line.startswith('data:') and line[5:].strip():
                    messages.append(json.loads(line[5:].strip()))
            for message in messages:
                if message.get('id') == payload.get('id'):
                    return message
            return messages[-1] if messages else None
        return json.loads(body)

    def request(self, method, params=None):
        self.next_id += 1
        message = {'jsonrpc': '2.0', 'id': self.next_id, 'method': method}
        if params is not None:
            message['params'] = params
        reply = self._post(message)
        if reply is None:
            raise RuntimeError('No reply to %s' % method)
        if 'error' in reply:
            raise RuntimeError('%s failed: %s' % (method, json.dumps(reply['error'])))
        return reply.get('result')

    def connect(self):
        self.request('initialize', {
            'protocolVersion': '2025-03-26',
            'capabilities': {},
            'clientInfo': {'name': 'fusion_mcp.py', 'version': '1'},
        })
        self._post({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
        return self

    def tools(self):
        return (self.request('tools/list') or {}).get('tools', [])

    def call(self, name, arguments):
        return self.request('tools/call', {'name': name, 'arguments': arguments})

    def script_tool(self):
        """The tool whose featureType accepts 'script' (named Execute in Fusion's resources)."""
        for tool in self.tools():
            properties = (tool.get('inputSchema') or {}).get('properties') or {}
            if 'script' in ((properties.get('featureType') or {}).get('enum') or []):
                return tool['name']
        raise RuntimeError('This Fusion MCP server offers no script-execution tool.')

    def run_script(self, source, read_only):
        arguments = {'featureType': 'script', 'object': {'script': source, 'readOnly': bool(read_only)}}
        return self.call(self.script_tool(), arguments)


def show(result):
    if not isinstance(result, dict):
        print(json.dumps(result, indent=1))
        return 0
    for part in result.get('content') or []:
        if part.get('type') == 'text':
            print(part.get('text', ''))
        else:
            print('[%s content]' % part.get('type'))
    if result.get('structuredContent') is not None and not result.get('content'):
        print(json.dumps(result['structuredContent'], indent=1))
    if result.get('isError'):
        print('(Fusion reported an error)', file=sys.stderr)
        return 1
    return 0


def main(argv):
    if not argv or argv[0] not in ('tools', 'script', 'export'):
        print(__doc__)
        return 2
    try:
        client = Client().connect()
        if argv[0] == 'tools':
            for tool in client.tools():
                print('%s: %s' % (tool['name'], (tool.get('description') or '').strip().splitlines()[0][:110]))
            return 0
        if argv[0] == 'script':
            with open(argv[1], encoding='utf-8') as handle:
                return show(client.run_script(handle.read(), '--read-only' in argv))
        roll = '--roll' in argv
        source = EXPORT_WRAPPER % {
            'script': os.path.join(HERE, 'ExportTimeline', 'ExportTimeline.py'),
            'roll': roll,
        }
        return show(client.run_script(source, read_only=not roll))
    except urllib.error.URLError as exc:
        print('Cannot reach Fusion\'s MCP server at %s (%s).\nIs Fusion open, and is "Fusion MCP Server '
              '(runs locally on this device)" ticked under Preferences > General > API?' % (URL, exc.reason),
              file=sys.stderr)
        return 3
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
