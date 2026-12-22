#!/usr/bin/env python3
"""Build the A/B hand-off files from the page.json the run wrote. No network calls, no Noibu writes.

Usage:
  python3 build_page.py page.json    validates, then writes next to page.json:
                                       candidates.json   the hand-off (schema noibu.ab-candidates/3)
                                       report.json       the board's identity, for build_presentation.py
                                       drafts-table.md   only when page.json lists drafts
                                       no-tests.md       only when page.json has no tests: the whole reply
  python3 build_page.py --example    prints a small valid page.json to start from

Nothing is written when page.json is invalid. The files are derived: never edit them, change
page.json and build again. The same page.json always gives the same files, so a rebuild after a
draft id is recorded keeps the report identity and the hashes the board's buttons carry.

walkthrough.json, beside page.json, is the unedited record of a scripted site read: one key per
script stage plus `meta`. It exists only when run.siteRead.level is "scripted"; selectors and
site facts are copied from it so nothing from the read is retyped.

The fields of page.json are documented in references/output-format.md.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # nothing is written into the skill folders
HERE = Path(__file__).resolve().parent
SHARED = HERE.parent.parent / 'querying-noibu-data' / 'scripts'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _shared_layer_problem():
    """Why the shared querying-noibu-data skill beside this one can't build this skill's board, or None."""
    renderer = SHARED / 'build_presentation.py'
    if not renderer.is_file() or not (SHARED / 'console_links.py').is_file():
        return ('The shared querying-noibu-data skill is not installed beside this skill (looked in ' + str(SHARED) + '). '
                'This skill is one part of the Noibu plugin and needs the whole plugin installed.')
    if "'ab-testing'" not in renderer.read_text(encoding='utf-8'):
        return ('The querying-noibu-data skill beside this one is from an older Noibu plugin and cannot build this board. '
                'The Noibu plugin needs updating so all of its skills are the same version.')
    return None


INSTALL_HELP = ('Do not copy, edit or patch any script to get past this, and do not draw the board by hand. '
                'Give the tests in chat as plain text and tell the person the Noibu plugin install is incomplete or out of date.')
problem = _shared_layer_problem()
if problem and '--example' not in sys.argv:
    sys.exit(problem + ' ' + INSTALL_HELP)
validator = _load('noibu_ab_candidates', HERE / 'validate_candidates.py')
links = None if problem else _load('noibu_console_links', SHARED / 'console_links.py')
require, text = validator.require, validator.text

PICK_LINE = "Pick a test on the board above when you're ready."
REQUESTED_LINE = "Create the test in Noibu from the board above when you're ready."
SURFACE_SCRIPT = {'home': 'read_home', 'collection': 'read_collection', 'product': 'read_pdp',
                  'cart': 'read_cart', 'checkout': 'read_checkout_entry'}
SITE_FACTS = ['url', 'title', 'price', 'inStock', 'cta', 'shippingReturnsCopy', 'expressPayOnPdp', 'widgets',
              'productCountText', 'sort', 'filters', 'cards', 'quickAdd', 'merchandising',
              'announcementBar', 'hero', 'testingTools', 'storefront', 'sectionsBelowFold',
              'surface', 'itemCount', 'shippingMessages', 'freeShippingProgress', 'promoField',
              'shippingEstimator', 'checkoutCta', 'expressPay', 'upsells', 'notes']

EXAMPLE = {
    'reportId': 'ab-www-example-com-20261209',
    'generatedAt': '2026-12-09T15:00:00Z',
    'domain': 'www.example.com',
    'domainId': '00000000-0000-4000-8000-000000000000',
    'route': 'find',
    'goal': 'Increase add to cart rate',
    'successMetricLabel': 'Add to cart rate',
    'dataLine': 'Noibu, Nov 9 to Dec 8, 2026 (30 days, about 480,000 sessions, 71% mobile)',
    'captureLine': 'Live-site check Dec 9, 2026, viewed in a browser at desktop size, United States storefront (USD)',
    'caveats': ['The live site was viewed, not read by script, so the tests carry no selectors.'],
    'createAvailable': True,
    'catalogue': {'source': 'schema', 'success': ['ADD_TO_CART_RATE', 'CHECKOUT_CONVERSION_RATE', 'PAGE_VIEW_TO_URL_RATE'],
                  'secondary': ['ADD_TO_CART_RATE', 'CHECKOUT_CONVERSION_RATE', 'PAGE_VIEW_TO_URL_RATE', 'AVERAGE_ORDER_VALUE'],
                  'maxSecondary': 3, 'pageScoped': ['PAGE_VIEW_TO_URL_RATE']},
    'tests': [{
        'surface': '/collections/plush and every other collection page',
        'variationName': 'Add to cart button on cards',
        'what': 'Add an Add to cart button to each product card on collection pages.',
        'why': 'Collection pages reach 29% of sessions, but only 3.1% of those shoppers add to cart, against 5.8% on product pages. Cards have no way to add without opening the product.',
        'origin': 'finder',
        'setup': {'title': 'Quick add on collection cards',
                  'hypothesis': 'Adding an Add to cart button to collection cards will increase add to cart rate.',
                  'successMetric': 'Add to cart rate (about 5.8%)', 'secondaryMetrics': 'Average order value',
                  'targeting': 'Everyone (skip this section)',
                  'variations': 'A: Original (control) · B: Add to cart button on cards, split equally'},
        'metricVolume': 'About 6,500 add-to-cart shoppers a week in this targeting. Noibu shows the days to a verdict at setup.',
        'overlap': None,
        'devNotes': 'B: collection grid: add an Add to cart control to each product card, under the price.',
        'fixFirst': None,
        'createInput': {'title': 'Quick add on collection cards',
                        'hypothesis': 'Adding an Add to cart button to collection cards will increase add to cart rate.',
                        'successMetric': {'metric': 'ADD_TO_CART_RATE'},
                        'secondaryMetrics': [{'metric': 'AVERAGE_ORDER_VALUE'}],
                        'variations': [{'name': 'Original', 'isControl': True, 'trafficSplit': 50},
                                       {'name': 'Add to cart button on cards', 'isControl': False, 'trafficSplit': 50}]},
        'draftId': None, 'flagKey': None,
        'prototypeComponent': 'custom', 'prototypeViewport': 'desktop', 'design': None,
        'handoff': {'surfaceTemplate': 'collection',
                    'evidence': [{'claim': 'Collection pages reach 29% of sessions',
                                  'numbers': {'collectionGroupSessions': 141000, 'allSessions': 482560},
                                  'source': 'batch 1 #8', 'correlational': False}],
                    'siteFacts': [{'quickAdd': {'present': False}, 'source': 'browser snapshot of /collections/plush'}],
                    'consoleFollowUps': []},
    }],
    'drafts': [],
    'outsideGoal': [],
    'run': {'window': {'start': '2026-11-09T00:00:00Z', 'end': '2026-12-09T00:00:00Z', 'label': 'Nov 9 to Dec 8, 2026',
                       'days': 30, 'sessions': 482560, 'mobileShare': 0.71},
            'readiness': {'receivingData': True, 'funnelInstrumented': True, 'paymentStepTracked': True,
                          'businessContext': False, 'thinTraffic': False},
            'market': {'multiMarket': False, 'writtenFor': 'US'},
            'siteRead': {'level': 'snapshot', 'viewport': 'desktop', 'readAt': '2026-12-09T14:40:00Z',
                         'storefront': {'country': 'US', 'currency': 'USD'},
                         'surfaces': {'home': '/', 'collection': '/collections/plush', 'product': '/products/bear'},
                         'cartState': 'never added', 'couldNotComplete': [], 'previewBar': False},
            'platform': 'shopify', 'testingTools': [], 'existingTests': [],
            'killed': [{'idea': 'Shipping reassurance beside the buy box',
                        'reason': 'already present: the product page shows a free shipping block above the buy box'}]},
}


def _surface_template(test):
    handoff = test.get('handoff') or {}
    if handoff.get('surfaceTemplate'):
        return handoff['surfaceTemplate']
    surface = (test.get('surface') or '').lower().strip()
    if '/collections' in surface:
        return 'collection'
    if '/products' in surface:
        return 'product'
    if surface.startswith('/cart'):
        return 'cart'
    if 'checkout' in surface:
        return 'checkout'
    if surface in ('/', '') or surface.startswith('/ '):
        return 'home'
    return None


def _site_facts(record):
    return [{key: record[key]} for key in SITE_FACTS if record.get(key) not in (None, [], {}, '')]


def _md(value):
    """Plain text for a markdown table cell: nothing in it reads as markdown, HTML or a column break."""
    value = ' '.join(('' if value is None else str(value)).split()).replace('&', '&amp;')
    return re.sub(r'([\\`*_\[\]<>|~#])', r'\\\1', value)


def _closing_lines(page):
    lines = []
    if page.get('outsideGoal'):
        lines.append('Also seen, outside this goal: ' + '; '.join(page['outsideGoal']))
    if page.get('caveats'):
        lines.append('Notes: ' + ' '.join(page['caveats']))
    return lines


def build_candidates(page, walkthrough):
    """page.json (+ the scripted read's record) -> the candidates.json object, validated."""
    require(isinstance(page, dict), 'page.json must be an object')
    run = page.get('run') or {}
    site_read = dict(run.get('siteRead') or {})
    level = site_read.get('level')
    require(level in validator.LEVELS, 'run.siteRead.level must be scripted, snapshot or none')
    require(level == 'scripted' or not walkthrough,
            'walkthrough.json is the record of a scripted read: set run.siteRead.level to "scripted", or remove a walkthrough.json left from another run')
    require(level != 'scripted' or walkthrough, 'A scripted read needs its record in walkthrough.json beside page.json')
    meta = walkthrough.get('meta') or {}
    home = walkthrough.get('read_home') or {}
    theme = walkthrough.get('probe_theme') or None
    for key in ['surfaces', 'cartState', 'couldNotComplete']:
        if key not in site_read and key in meta:
            site_read[key] = meta[key]
    if 'storefront' not in site_read and home.get('storefront'):
        site_read['storefront'] = home['storefront']
    if 'previewBar' not in site_read and theme and 'previewBar' in theme:
        site_read['previewBar'] = theme['previewBar']
    window = run.get('window') or {}
    out = {
        'schema': 'noibu.ab-candidates/3',
        'reportId': page.get('reportId'),
        'generatedAt': page.get('generatedAt'),
        'domain': page.get('domain'),
        'domainId': page.get('domainId'),
        'route': page.get('route', 'find'),
        'goal': page.get('goal'),
        'successMetricLabel': page.get('successMetricLabel'),
        'dataLine': page.get('dataLine'),
        'captureLine': page.get('captureLine'),
        'window': window,
        'catalogue': page.get('catalogue'),
        'platform': run.get('platform') or home.get('platform'),
        # null means "not checked"; an empty list means "checked, none found"
        'testingTools': run['testingTools'] if 'testingTools' in run else home.get('testingTools'),
        'siteRead': site_read,
        'theme': theme,
        'caveats': page.get('caveats', []),
        'tests': [],
        'drafts': page.get('drafts', []),
        'outsideGoal': page.get('outsideGoal', []),
        'killed': run.get('killed', []),
    }
    for key in ['companyId', 'siblings', 'market', 'readiness', 'existingTests']:
        if key in run:
            out[key] = run[key]
    tests = page.get('tests') or []
    require(isinstance(tests, list) and all(isinstance(t, dict) for t in tests), 'tests must be a list of objects')
    for rank, test in enumerate(tests, 1):
        handoff = test.get('handoff') or {}
        create = test.get('createInput')
        require(isinstance(create, dict) and isinstance(create.get('variations'), list), f'Test {rank}: missing createInput')
        setup = test.get('setup')
        require('title' not in test or test['title'] == create.get('title'), f'Test {rank}: title differs from createInput.title')
        if isinstance(setup, dict):
            for key in ['title', 'hypothesis']:
                require(setup.get(key) is None or setup[key] == create.get(key), f'Test {rank}: setup.{key} differs from createInput.{key}')
        test_level = handoff.get('validation', level)
        template = _surface_template(test)
        record = walkthrough.get(SURFACE_SCRIPT.get(template or '', ''), {}) or {}
        selectors = dict(record.get('selectors') or {}) if test_level == 'scripted' else {}
        selectors.update(handoff.get('selectors') or {})
        facts = handoff.get('siteFacts')
        if facts is None:
            facts = _site_facts(record) if test_level == 'scripted' else []
        require(isinstance(facts, list) and all(isinstance(f, dict) for f in facts), f'Test {rank}: siteFacts must be a list of objects')
        if test_level == 'snapshot':
            require(all(text(f.get('source')) for f in facts), f'Test {rank}: a fact from a snapshot read needs its source')
        variations = []
        for variation in create['variations']:
            item = dict(variation)
            if not variation.get('isControl'):
                item['devNotes'] = test.get('devNotes')
                item['selectors'] = selectors
                if test.get('design') is not None:
                    item['design'] = test['design']
            variations.append(item)
        out['tests'].append({
            'rank': rank,
            'title': create.get('title'),
            'origin': test.get('origin', 'finder'),
            'draftId': test.get('draftId'),
            'flagKey': test.get('flagKey'),
            'surface': test.get('surface'),
            'surfaceTemplate': template,
            'variationName': test.get('variationName'),
            'what': test.get('what'),
            'why': test.get('why'),
            'hypothesis': create.get('hypothesis'),
            'successMetric': create.get('successMetric'),
            'metricVolume': test.get('metricVolume'),
            'validation': {'level': test_level},
            'evidence': handoff.get('evidence', []),
            'siteFacts': facts,
            'dormantNative': handoff.get('dormantNative'),
            'variations': variations,
            'setup': setup,
            'createInput': create,
            'consoleFollowUps': handoff.get('consoleFollowUps', []),
            'overlap': test.get('overlap'),
            'fixFirst': test.get('fixFirst'),
            'prototypeComponent': test.get('prototypeComponent'),
            # Where the prototype is framed: a mobile-only test in a phone frame, anything else at desktop size.
            'prototypeViewport': test.get('prototypeViewport') or ('mobile' if create.get('deviceTypes') == ['mobile'] else 'desktop'),
            'design': test.get('design'),
        })
    warnings = []
    validator.validate_candidates(out, warnings)
    for test in out['tests']:
        if text(test['why']) and len(test['why'].split()) > 60:
            warnings.append(f'Test {test["rank"]}: "why" runs past about 45 words; the board shows it in full')
    return out, warnings


def build_report(page, candidates):
    """The board's identity for build_presentation.py. The renderer reads the tests from candidates.json."""
    window = candidates['window']
    summary = ' '.join(x.strip().rstrip('.') + '.' for x in [page.get('dataLine'), page.get('captureLine')] if text(x))
    require(text(summary), 'page.json needs a dataLine')
    report = {
        'schema': 'noibu.presentation/1',
        'reportId': candidates['reportId'],
        'workflow': 'ab-testing',
        'domain': {'name': candidates['domain'], 'id': candidates['domainId']},
        'window': {'start': window['start'], 'end': window['end'],
                   'label': window['label'] if text(window.get('label')) else window['start'][:10] + ' to ' + window['end'][:10]},
        'generatedAt': candidates['generatedAt'],
        'summary': summary,
        'capabilities': {'createDraft': page.get('createAvailable', True) is True, 'previewTest': page.get('previewAvailable', True) is True,
                         'automateImplementation': page.get('buildAvailable', True) is True},
    }
    if text(page.get('timezone')):
        report['timezone'] = page['timezone']
    return report


def build_drafts_table(page):
    """drafts-table.md, or '' when the page lists no drafts. Chat text: nothing in it is clickable but the links."""
    drafts = page.get('drafts') or []
    if not drafts:
        return ''
    with_why = any(text(draft.get('why')) for draft in drafts)  # no empty column when no draft matched a finding
    rows = []
    for draft in drafts:
        title = _md(draft['title'])
        change = f'**{title}**'
        if draft.get('what'):
            change = f"**{title}{'' if title[-1:] in '.!?' else '.'}** {_md(draft['what'])}"
        link = f"[Draft {_md(draft['draftId'])}]({links.console_link(page['domainId'], 'ab-test', draft['draftId'])})"
        why = _md(draft.get('why')) if text(draft.get('why')) else 'No matching finding in this run'
        rows.append(f"| {link} | {change} | {why} |" if with_why else f"| {link} | {change} |")
    head = ['| Draft | What to change | Why this test |', '|---|---|---|'] if with_why else ['| Draft | What to change |', '|---|---|']
    hint = f'To see a draft working on a copy of your page, say "preview draft {_md(drafts[0]["draftId"])}". To have it built, say "implement draft {_md(drafts[0]["draftId"])}".'
    return '\n'.join(['**Already drafted in Noibu**', '', *head, *rows, '', hint]) + '\n'


def no_tests_text(page):
    """no-tests.md: the whole reply of a run that ends with no test to show. It says so, and why."""
    goal = page.get('goal')
    scope = 'across all goals' if not text(goal) or goal == 'All goals' else f'for "{_md(goal)}"'
    drafts = page.get('drafts') or []
    killed = (page.get('run') or {}).get('killed') or []
    if page.get('route') == 'requested':
        out = ['This change was not written up as a test.']
    else:
        out = [f'I found no new test to recommend {scope} this time'
               + (', beyond what is already drafted.' if drafts else '.')]
    if killed:
        out += ['', 'What I checked and dropped:', '']
        out += [f"- **{_md(item['idea'])}:** {_md(item['reason'])}" for item in killed]
    table = build_drafts_table(page)
    if table:
        out += ['', table.rstrip('\n')]
    out += ['', 'To look somewhere else, name another goal, or describe a change you want to test.']
    out += [x for line in _closing_lines(page) for x in ('', _md(line))]
    return '\n'.join(out) + '\n'


def closing_text(page):
    """What the turn ends on after the board, or '' when there is no board (no-tests.md is the reply then)."""
    count = len(page.get('drafts') or [])
    if not page.get('tests'):
        return ''
    line = REQUESTED_LINE if page.get('route') == 'requested' else PICK_LINE
    if not count:
        return line
    noun = '1 test is' if count == 1 else f'{count} tests are'
    return f'{line}\n\n{noun} already drafted in Noibu. Say "show the drafts" to see {"it" if count == 1 else "them"}.'


def main(argv):
    if len(argv) != 2 or argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    if argv[1] == '--example':
        print(json.dumps(EXAMPLE, indent=2, ensure_ascii=False))
        return
    source = Path(argv[1])
    folder = source.parent
    try:
        page = json.loads(source.read_text(encoding='utf-8'))
        record = folder / 'walkthrough.json'
        walkthrough = json.loads(record.read_text(encoding='utf-8')) if record.exists() else {}
        require(isinstance(walkthrough, dict), 'walkthrough.json must be an object')
        candidates, warnings = build_candidates(page, walkthrough)
        has_tests = bool(candidates['tests'])
        require(has_tests or page.get('route') == 'requested' or (page.get('run') or {}).get('killed'),
                'A run with no tests must list in run.killed what it checked and why each idea was dropped, in plain '
                'sentences: the person is shown them. If no candidate was ever found, give one entry naming the '
                'results that were read and why none showed a measured gap')
        report = build_report(page, candidates) if has_tests else None
        table = build_drafts_table(page)
        no_tests = '' if has_tests else no_tests_text(page)
    except (ValueError, TypeError, KeyError) as error:
        sys.exit(f'Invalid page.json: {error}\nNothing was written.')
    # The same report built before: this run records a draft, a confirmed design or an edit, and the board is not shown twice.
    try:
        earlier = json.loads((folder / 'candidates.json').read_text(encoding='utf-8'))
        rebuilt = isinstance(earlier, dict) and earlier.get('reportId') == candidates['reportId'] and bool(earlier.get('tests'))
    except (OSError, ValueError):
        rebuilt = False
    wrote = []
    # A file from an earlier build that this page no longer has must not be left to be sent.
    for name, content in [('candidates.json', json.dumps(candidates, indent=2, ensure_ascii=False) + '\n'),
                          ('report.json', json.dumps(report, indent=2, ensure_ascii=False) + '\n' if report else ''),
                          ('drafts-table.md', table), ('no-tests.md', no_tests)]:
        path = folder / name
        if content:
            path.write_text(content, encoding='utf-8')
            wrote.append(str(path))
        else:
            path.unlink(missing_ok=True)
    for note in warnings:
        print('Note: ' + note)
    print('wrote ' + ', '.join(wrote) + '; no Noibu objects were created')
    if has_tests and page.get('route') == 'requested':
        print('a requested test gets no board: its prototype comes next, and a confirmed design or a created draft ends on the '
              'test\'s summary table and the question of what to automate. Only if a prototype cannot be built here:')
    elif has_tests and rebuilt:
        print('this replaces an earlier build of the same report. The board is shown once, when the tests are first found. '
              'If it is already in this conversation, do not build or show it again: carry on with the step that changed '
              'page.json. A created draft or a confirmed design ends on that test\'s summary table and the question of what to automate.')
        print('only if the board was never shown in this conversation:')
    if has_tests:
        print('next, build the board, writing it where this session shows inline visualizations from (often not this folder):')
        print('python3 ' + str(SHARED / 'build_presentation.py') + ' ' + str(folder / 'report.json')
              + ' --candidates ' + str(folder / 'candidates.json') + ' --output <visualization location>/noibu-ab-board.html')
        print('then show that board inline in the reply, as the presentation reference says under "Build and render". '
              'A board file that is not shown in the reply has not been delivered.')
        print('the reply is the board shown inline, followed by exactly this text and no other prose:\n' + closing_text(page))
        print('if the board cannot be shown inline, do not send that text: give the tests as plain text and say the board could not be shown.')
    else:
        print('no tests, so no board. A find run that ends with nothing to show is rare, so check it before replying:')
        print('- read run.killed against the synthesis rules. An idea dropped because its page could not be read, or because '
              'that page has a defect, was dropped wrongly: it is a test, with handoff.validation or fixFirst set.')
        print('- an idea dropped because it matched a draft does not end the search: the next-ranked candidate takes its place.')
        print('if either applies, fix page.json and run this again. Otherwise send the contents of '
              + str(folder / 'no-tests.md') + ' as the whole reply, as written.')


if __name__ == '__main__':
    main(sys.argv)
