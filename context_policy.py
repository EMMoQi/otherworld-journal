"""Deterministic, bounded retrieval for story reviews. No provider or database calls.

The full snapshot stays on the server for version and write validation. The model
gets an inventory and relevant records, with explicit omissions. Excerpts never
authorize replacing a field whose full original text was not supplied.
"""
import copy
import json
import re


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def _terms(value):
    words = set(re.findall(r'[a-z0-9_]{3,}', value.casefold()))
    words -= {'the','and','for','with','this','that','from','into','only','have','has','are','was','were',
              'her','his','their','them','she','him','its','not','but','can','would','should','please',
              'develop','check','related','character','characters','story','sources','scope','review','request'}
    for phrase in re.findall(r'[\u3400-\u9fff]+', value):
        words.update(phrase[i:i+2] for i in range(len(phrase)-1))
    return words


def plan_review(snapshot, request, budget=52000):
    """Select relevant sources and return (read_snapshot, coverage, blocked_paths).

    Small works are supplied whole. Large works prioritize explicit targets and
    follow both incoming and outgoing saved references; lexical matches extend
    that set. Remaining records stay visible in the inventory, not as facts read.
    """
    original = copy.deepcopy(snapshot)
    rows = [(kind, row) for kind in ('characters', 'worlds', 'nodes', 'assets')
            for row in original.get(kind, [])]
    message = request.get('root_message', request.get('message', ''))
    message += ' ' + compact(request.get('author_decisions', []))
    terms = _terms(message)
    seeds = {request.get('target_character_id'), request.get('node_id')} - {None, ''}
    scores = {}
    for kind, row in rows:
        title = row.get('name', row.get('title', row.get('filename', '')))
        content = compact(row)
        score = len(terms & _terms(content))
        if title and title.casefold() in message.casefold():
            seeds.add(row['id']); score += 100
        if row['id'] in seeds:
            score += 1000
        scores[row['id']] = score
    # A shared event or image is relevant in either direction. Reach a fixed
    # point so a downstream scene is not lost merely because it was saved first.
    related = set(seeds)
    changed = True
    while changed:
        changed = False
        for _, row in rows:
            refs = set(row.get('refs', []))
            if row.get('character_id'):
                refs.add(row['character_id'])
            if row['id'] in related or refs & related:
                add = ({row['id']} | refs) - related
                if add:
                    related.update(add); changed = True
    for rid in related:
        scores[rid] = scores.get(rid, 0) + 500
    inventory = [{'id': row['id'], 'kind': kind,
                  'title': row.get('name', row.get('title', row.get('filename', '')))[:160]}
                 for kind, row in rows]
    # Inventory itself is bounded; full counts remain visible.
    max_inventory = max(1000, budget // 5)
    while inventory and len(compact(inventory)) > max_inventory:
        inventory.pop()
    read = {k: v for k, v in original.items() if k not in ('characters', 'worlds', 'nodes', 'assets', 'body', 'synopsis')}
    read.update({kind: [] for kind in ('characters', 'worlds', 'nodes', 'assets')})
    read.update(body='', synopsis='')
    blocked, excerpts, selected = set(), [], []
    left = max(0, budget - len(compact(inventory)) - len(compact(read)) - 1000)
    # Reserve space for named characters and directly linked records before the
    # potentially enormous main story. World rules and synopsis remain context.
    candidates = [('synopsis', {'id': 'synopsis', 'text': original.get('synopsis', '')})]
    ordered = sorted(rows, key=lambda entry: (-scores[entry[1]['id']], 0 if entry[0] == 'worlds' else 1))
    # Do not fill the whole budget with unrelated small cards before reaching
    # the actual story. Relevant graph records lead, then story, then inventory
    # records that still fit. A lexical hit is relevant even without explicit refs.
    candidates += [entry for entry in ordered if scores[entry[1]['id']] > 0]
    candidates += [('body', {'id': 'body', 'text': original.get('body', '')})]
    candidates += [entry for entry in ordered if scores[entry[1]['id']] == 0]
    omitted = []
    for kind, row in candidates:
        rid = row['id']
        if kind in ('synopsis', 'body'):
            value = row['text']
            if len(compact(value)) <= left:
                read[kind] = value; left -= len(compact(value)); selected.append(rid)
            else:
                blocked.add(kind)
                room = min(max(0, left-200), 10000)
                if room >= 300:
                    # Start near a hit rather than always taking chapter one.
                    hits = [value.casefold().find(t) for t in terms if value.casefold().find(t) >= 0]
                    start = max(0, min(hits)-300) if hits else 0
                    # JSON escaping can double the size of a newline/backslash
                    # heavy excerpt. Fit serialized characters, not raw length.
                    low,high=0,min(room,len(value)-start)
                    while low<high:
                        mid=(low+high+1)//2
                        if len(compact(value[start:start+mid]))<=room:low=mid
                        else:high=mid-1
                    read[kind] = value[start:start+low]
                    left -= len(compact(read[kind]))
                    selected.append(rid)
                    excerpts.append({'id': rid, 'start': start, 'end': start+len(read[kind]), 'total_chars': len(value)})
                else:
                    omitted.append(rid)
            continue
        clean = {key: value for key, value in row.items() if key not in ('portrait_version', 'portrait_mime', 'sort_order')}
        size = len(compact(clean))
        if size <= left:
            read[kind].append(clean); selected.append(rid); left -= size
            if clean.get('truncated'):
                excerpts.append({'id': rid, 'reason': 'Imported text excerpt; original file is longer'})
        else:
            omitted.append(rid)
    # Both the original snapshot and the visible read subset are immutable to
    # the caller. Never smuggle omitted records into writable_targets.
    coverage = {'selected': selected, 'omitted': omitted,
                'excerpts': excerpts, 'inventory': inventory,
                'inventory_omitted': len(rows)-len(inventory),
                'complete': not omitted and not excerpts,
                'input_chars': len(compact(read)),
                'full_snapshot_chars': len(compact(original)),
                'modules': {kind: {'included': len(read[kind]), 'total': len(original.get(kind, []))}
                            for kind in ('characters', 'worlds', 'nodes', 'assets')}}
    return read, coverage, blocked
