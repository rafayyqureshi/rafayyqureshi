"""Generate an offline, self-contained review dashboard from triage JSONL."""
import argparse
import html
import json
from pathlib import Path

QUEUES = ('account', 'delivery', 'payment', 'refund')
VERSION = '0.1.0'


def read_rows(path):
    rows = {}
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        try:
            row = json.loads(line)
            key = row.get('id') if isinstance(row, dict) else None
            if not isinstance(key, str) or not key.strip() or key in rows:
                raise ValueError('missing or duplicate string id')
            rows[key] = row
        except ValueError as exc:
            raise ValueError(f'{path.name}:{number}: {exc}') from exc
    return rows


def render(inbox, decisions):
    if inbox.keys() != decisions.keys():
        raise ValueError('inbox and decisions must contain identical IDs')
    e = lambda x: html.escape(x, quote=True)
    cards = []
    reviewed = 0
    for key, ticket in inbox.items():
        text = ticket.get('text')
        decision = decisions[key]
        action, queue = decision.get('action'), decision.get('queue')
        reasons = decision.get('reasons', [])
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f'{key}: invalid ticket text')
        if action not in ('route', 'review') or (action == 'route' and queue not in QUEUES) or (action == 'review' and queue is not None):
            raise ValueError(f'{key}: invalid action or queue')
        if not isinstance(reasons, list) or any(not isinstance(r, str) for r in reasons):
            raise ValueError(f'{key}: invalid reasons')
        if action == 'review':
            reviewed += 1
        options = '<option value="">Unresolved</option>' + ''.join(
            f'<option value="{q}"{" selected" if q == queue else ""}>{q.title()}</option>' for q in QUEUES)
        cards.append(f'<article data-id="{e(key)}" data-action="{action}"><h2>{e(key)}</h2>'
                     f'<p class="message">{e(text)}</p><p>Model: {action} / {e(queue or "none")}</p>'
                     f'<p class="reason">{e(", ".join(reasons) or "No review reason")}</p>'
                     f'<label>Final queue <select>{options}</select></label></article>')
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Inbox Review</title><style>body{font:16px system-ui;max-width:900px;margin:32px auto;padding:0 18px;color:#182233;background:#f2f5f8}article{background:white;border:1px solid #ced6e0;border-radius:10px;padding:18px;margin:12px 0}h2{font-size:16px}.message{white-space:pre-wrap;overflow-wrap:anywhere}.reason{color:#475569}select,button{font:inherit;padding:8px}button{background:#183a65;color:white;border:0;border-radius:6px;cursor:pointer}header{margin-bottom:20px}</style></head><body>
<header><h1>Inbox Review</h1><p>Offline support-ticket worklist · v0.1.0</p><p>Review model suggestions, select final queues, then export the decisions. Changes are not saved until export. This HTML contains ticket text: treat it as sensitive.</p>''' + f'<p>{len(cards)} tickets · {reviewed} flagged for review</p>' + '''<label><input type="checkbox" id="only"> Show only model-flagged tickets</label> <button id="export">Export resolved JSONL</button><p id="status" role="status"></p></header><main>''' + ''.join(cards) + '''</main><script>
const cards = Array.from(document.querySelectorAll('article'));
document.getElementById('only').addEventListener('change', event => {
  cards.forEach(card => { card.hidden = event.target.checked && card.dataset.action !== 'review'; });
});
document.getElementById('export').addEventListener('click', () => {
  const rows = cards.map(card => ({id: card.dataset.id, queue: card.querySelector('select').value})).filter(row => row.queue);
  const blob = new Blob([rows.map(row => JSON.stringify(row)).join('\\n') + (rows.length ? '\\n' : '')], {type:'application/x-ndjson'});
  const url = URL.createObjectURL(blob); const link = document.createElement('a');
  link.href = url; link.download = 'resolved.jsonl'; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  document.getElementById('status').textContent = 'Exported ' + rows.length + ' resolved tickets; ' + (cards.length - rows.length) + ' unresolved.';
});
</script></body></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inbox', type=Path)
    parser.add_argument('decisions', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--version', action='version', version=VERSION)
    args = parser.parse_args()
    try:
        if args.output.resolve() in (args.inbox.resolve(), args.decisions.resolve()):
            raise ValueError('output must be separate from the inputs')
        report = render(read_rows(args.inbox), read_rows(args.decisions))
        args.output.write_text(report, encoding='utf-8')
    except (ValueError, OSError) as exc:
        parser.exit(1, f'review: {exc}\n')


if __name__ == '__main__':
    main()
