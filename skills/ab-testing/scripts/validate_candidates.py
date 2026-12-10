"""Validate the A/B candidates handoff without network calls or Noibu mutations.

Accepts schema noibu.ab-candidates/3 (written by build_page.py) and the older
noibu.ab-candidates/2 (hand-written by the retired ab-test-opportunity-finder skill),
so a board from an earlier conversation can still be checked and re-rendered.
"""
import argparse
import json
import math
import re
from datetime import datetime
from pathlib import Path
from uuid import UUID

# The last-known metric lists. Schema 3 carries the run's own catalogue, read from the
# noibu_create_ab_test schema; these are used when it is absent and to spot new codes.
PRIMARY = {'ADD_TO_CART_RATE', 'CHECKOUT_CONVERSION_RATE', 'PAGE_VIEW_TO_URL_RATE'}
GUARDRAILS = PRIMARY | {'AVERAGE_ORDER_VALUE'}
PAGE_SCOPED = {'PAGE_VIEW_TO_URL_RATE'}
# Codes the create tool accepts but the console's create screen cannot show or edit.
# Never a success or secondary metric, whatever a catalogue says.
EXCLUDED = {'REVENUE_PER_SESSION'}
CREATE_FIELDS = {'title', 'hypothesis', 'successMetric', 'secondaryMetrics', 'deviceTypes', 'utmConditions', 'variations'}
LEVELS = ['none', 'snapshot', 'scripted']
ROOT_2 = {'schema', 'generatedAt', 'domain', 'domainId', 'goal', 'window', 'tests', 'caveats'}
ROOT_3 = {'schema', 'reportId', 'generatedAt', 'domain', 'domainId', 'route', 'goal', 'successMetricLabel', 'dataLine', 'captureLine',
          'window', 'catalogue', 'platform', 'testingTools', 'siteRead', 'theme', 'caveats', 'tests', 'drafts', 'outsideGoal',
          'killed', 'companyId', 'siblings', 'market', 'readiness', 'existingTests'}
TEST_3 = {'rank', 'title', 'origin', 'draftId', 'flagKey', 'surface', 'surfaceTemplate', 'variationName', 'what', 'why', 'hypothesis',
          'successMetric', 'metricVolume', 'validation', 'evidence', 'siteFacts', 'dormantNative', 'variations', 'setup', 'createInput',
          'consoleFollowUps', 'overlap', 'fixFirst', 'prototypeComponent', 'prototypeViewport', 'prototypeUrl', 'design'}
COMPONENTS = {'sticky-bar', 'move-block', 'insert-block', 'replace-copy', 'custom'}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def text(value):
    return isinstance(value, str) and bool(value.strip())

def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)

def timestamp(value):
    require(text(value), 'Timestamp must be a nonempty string')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    require(result.tzinfo is not None, 'Timestamp must include a timezone')
    return result

def test_id(value):
    """A Noibu A/B test id: a positive whole number, as a number or its digits."""
    return not isinstance(value, bool) and re.fullmatch(r'[1-9][0-9]*', str(value)) is not None

def catalogue(value, warn):
    """(success codes, secondary codes, most secondary metrics, page-scoped codes) for a handoff."""
    if value is None:
        return PRIMARY, GUARDRAILS, 3, PAGE_SCOPED
    require(isinstance(value, dict) and set(value) <= {'source', 'success', 'secondary', 'maxSecondary', 'pageScoped'}, 'Unsupported catalogue fields')
    require(value.get('source') in {'schema', 'fallback'}, 'Catalogue source must be schema or fallback')
    lists = {}
    for key in ['success', 'secondary', 'pageScoped']:
        codes = value.get(key, sorted(PAGE_SCOPED) if key == 'pageScoped' else None)
        require(isinstance(codes, list) and all(isinstance(code, str) and re.fullmatch(r'[A-Z][A-Z0-9_]*', code) for code in codes), f'Catalogue {key} must list metric codes')
        lists[key] = set(codes) - EXCLUDED
    require(lists['success'], 'Catalogue lists no usable success metric')
    require(lists['pageScoped'] <= lists['success'] | lists['secondary'], 'Page-scoped metric is not in the catalogue')
    most = value.get('maxSecondary', 3)
    require(type(most) is int and 0 <= most <= 10, 'Invalid catalogue maxSecondary')
    if value['source'] == 'fallback':
        require(lists['success'] <= PRIMARY and lists['secondary'] <= GUARDRAILS, 'A fallback catalogue can only hold the last-known metrics')
    for code in sorted((lists['success'] | lists['secondary']) - GUARDRAILS):
        warn.append(f'{code} is not in the last-known metric list; accepted because the catalogue was read from the tool schema')
    return lists['success'], lists['secondary'], most, lists['pageScoped']

def metric(value, allowed, page_scoped=PAGE_SCOPED):
    require(isinstance(value, dict), 'Metric must be an object')
    require(set(value) <= {'metric', 'pageUrl', 'pageGroup'}, 'Unsupported metric field')
    require(value.get('metric') not in EXCLUDED, 'Metric cannot be shown in the Noibu console')
    require(value.get('metric') in allowed, 'Unsupported metric')
    url, group = value.get('pageUrl'), value.get('pageGroup')
    if value['metric'] in page_scoped:
        require(('pageUrl' in value) != ('pageGroup' in value), 'Page-scoped metric needs exactly one pageUrl/pageGroup field')
        require(text(url) != text(group), 'Page-scoped metric needs a nonempty pageUrl/pageGroup')
        if url is not None:
            require(text(url) and (url.startswith('/') or url.startswith(('https://', 'http://'))), 'Invalid metric page URL')
    else:
        require(url is None and group is None, 'Only a page-scoped metric accepts page scope')

def validate_create(value, success=PRIMARY, secondary_allowed=GUARDRAILS, most=3, page_scoped=PAGE_SCOPED):
    require(isinstance(value, dict), 'createInput must be an object')
    require(set(value) <= CREATE_FIELDS, 'Unsupported createInput field; lifecycle and opaque targeting are excluded')
    require(text(value.get('title')), 'Missing title')
    if 'hypothesis' in value:
        require(text(value['hypothesis']), 'Hypothesis must be nonempty')
    metric(value.get('successMetric'), success, page_scoped)
    secondary = value.get('secondaryMetrics', [])
    require(isinstance(secondary, list) and len(secondary) <= most, f'At most {most} secondary metrics')
    for item in secondary:
        metric(item, secondary_allowed, page_scoped)
    variations = value.get('variations')
    require(isinstance(variations, list) and len(variations) >= 2, 'At least two variations required')
    names, splits, controls = [], [], 0
    for item in variations:
        require(isinstance(item, dict) and set(item) == {'name', 'isControl', 'trafficSplit'}, 'Invalid variation fields')
        require(text(item['name']), 'Missing variation name')
        require(type(item['isControl']) is bool, 'isControl must be boolean')
        require(finite(item['trafficSplit']) and 0 <= item['trafficSplit'] <= 100, 'Invalid traffic split')
        names.append(item['name'].strip())
        splits.append(item['trafficSplit'])
        controls += int(item['isControl'])
    require(len(set(names)) == len(names), 'Variation names must be unique')
    require(controls == 1, 'Exactly one control required')
    require(math.isclose(sum(splits), 100, abs_tol=1e-9), 'Traffic splits must total 100')
    if 'deviceTypes' in value:
        devices = value['deviceTypes']
        require(isinstance(devices, list) and devices and all(x in {'mobile', 'other'} for x in devices), 'Invalid device targeting')
        require(len(set(devices)) == len(devices), 'Duplicate device targeting')
    if 'utmConditions' in value:
        conditions = value['utmConditions']
        require(isinstance(conditions, list), 'UTM conditions must be a list')
        params = []
        for condition in conditions:
            require(isinstance(condition, dict) and set(condition) == {'parameter', 'values'}, 'Invalid UTM condition')
            require(condition['parameter'] in {'utm_campaign', 'utm_medium', 'utm_source', 'utm_term', 'utm_content'}, 'Invalid UTM parameter')
            require(isinstance(condition['values'], list) and condition['values'] and all(text(x) for x in condition['values']), 'Invalid UTM values')
            params.append(condition['parameter'])
        require(len(set(params)) == len(params), 'Combine duplicate UTM parameters into one condition')
    return value

def no_nonfinite(value):
    if isinstance(value, float):
        require(math.isfinite(value), 'Nonfinite evidence number')
    if isinstance(value, dict):
        for item in value.values():
            no_nonfinite(item)
    if isinstance(value, list):
        for item in value:
            no_nonfinite(item)

def validate_evidence(evidence, needed):
    require(isinstance(evidence, list) and (evidence or not needed), 'Candidate needs evidence')
    for item in evidence:
        require(isinstance(item, dict) and text(item.get('claim')) and text(item.get('source')) and isinstance(item.get('numbers'), dict) and item['numbers'], 'Invalid evidence')

def validate_common(value):
    UUID(value.get('domainId', ''))
    require(text(value.get('domain')) and text(value.get('goal')), 'Missing domain/goal')
    timestamp(value.get('generatedAt'))
    window = value.get('window', {})
    require(isinstance(window, dict) and timestamp(window.get('start')) < timestamp(window.get('end')), 'Invalid analysis window')
    require(isinstance(value.get('tests'), list), 'tests must be a list')
    require(isinstance(value.get('caveats', []), list) and all(text(x) for x in value.get('caveats', [])), 'caveats must be a list of notes')

def validate_2(value):
    require(set(value) <= ROOT_2, 'Unsupported root fields')
    validate_common(value)
    ranks, titles = [], []
    for test in value['tests']:
        require(isinstance(test, dict), 'Invalid candidate')
        require(type(test.get('rank')) is int and test['rank'] > 0, 'Invalid rank')
        require(text(test.get('hypothesis')) and text(test.get('what')), 'Missing hypothesis/change')
        payload = validate_create(test.get('createInput'))
        require(test.get('title') == payload['title'], 'Candidate/create title mismatch')
        require(test['hypothesis'] == payload.get('hypothesis'), 'Candidate/create hypothesis mismatch')
        validation = test.get('validation', {})
        require(isinstance(validation, dict) and validation.get('status') in {'verified', 'partial', 'unvalidated'}, 'Missing validation status')
        if validation['status'] == 'unvalidated':
            require(not test.get('selectors'), 'Unvalidated candidates cannot claim verified selectors')
        validate_evidence(test.get('evidence'), True)
        ranks.append(test['rank'])
        titles.append(test['title'])
    require(len(set(ranks)) == len(ranks) and len(set(titles)) == len(titles), 'Duplicate rank/title')

def validate_3(value, warn):
    require(set(value) <= ROOT_3, 'Unsupported root fields')
    validate_common(value)
    require(text(value.get('reportId')) and len(value['reportId']) <= 100 and re.fullmatch(r'[a-z0-9][a-z0-9-]*', value['reportId']), 'Invalid report identity')
    require(value.get('route') in {'find', 'requested'}, 'route must be find or requested')
    success, secondary, most, page_scoped = catalogue(value.get('catalogue'), warn)
    site_read = value.get('siteRead')
    require(isinstance(site_read, dict) and site_read.get('level') in LEVELS, 'siteRead.level must be scripted, snapshot or none')
    if site_read['level'] != 'none':
        timestamp(site_read.get('readAt'))
    tools = value.get('testingTools')
    require(tools is None or isinstance(tools, list), 'testingTools is a list, or null when not checked')
    require(tools is None or site_read['level'] != 'none', 'testingTools cannot be known without a site read; use null')
    require(isinstance(value.get('outsideGoal', []), list) and len(value.get('outsideGoal', [])) <= 2 and all(text(x) for x in value.get('outsideGoal', [])), 'outsideGoal holds at most two one-line notes')
    require(isinstance(value.get('killed', []), list) and all(isinstance(x, dict) and text(x.get('idea')) and text(x.get('reason')) for x in value.get('killed', [])), 'killed entries need idea and reason')
    require(len(value['tests']) <= 6, 'At most six tests')
    require(value['route'] == 'find' or len(value['tests']) <= 1, 'A requested test is one test')
    ranks, titles = [], []
    for test in value['tests']:
        require(isinstance(test, dict) and set(test) <= TEST_3, 'Unsupported candidate fields')
        require(type(test.get('rank')) is int and test['rank'] > 0, 'Invalid rank')
        require(test.get('origin') in {'finder', 'user'}, 'origin must be finder or user')
        require(text(test.get('what')), 'Missing change')
        payload = validate_create(test.get('createInput'), success, secondary, most, page_scoped)
        require(test.get('title') == payload['title'], 'Candidate/create title mismatch')
        require(text(payload.get('hypothesis')) and test.get('hypothesis') == payload['hypothesis'], 'Candidate/create hypothesis mismatch')
        require(test.get('successMetric') == payload['successMetric'], 'Candidate/create success metric mismatch')
        if test['origin'] == 'finder':
            require(text(test.get('why')), 'A finder test needs its measured reason')
        else:
            require(test.get('why') is None, 'A requested test carries no measured reason')
        validate_evidence(test.get('evidence'), test['origin'] == 'finder')
        validation = test.get('validation')
        require(isinstance(validation, dict) and validation.get('level') in LEVELS, 'Missing validation level')
        require(LEVELS.index(validation['level']) <= LEVELS.index(site_read['level']), 'A test cannot be validated beyond the run\'s site read')
        variations = test.get('variations')
        require(isinstance(variations, list) and [{k: v.get(k) for k in ['name', 'isControl', 'trafficSplit']} for v in variations if isinstance(v, dict)] == payload['variations'], 'Candidate/create variations mismatch')
        for variation in variations:
            require(set(variation) <= {'name', 'isControl', 'trafficSplit', 'devNotes', 'selectors', 'design'}, 'Unsupported variation fields')
            require(variation.get('design') is None or not variation.get('isControl') and variation['design'] == test.get('design'), 'A variation design is the test\'s confirmed design, on the variation only')
            require(not variation.get('selectors') or validation['level'] == 'scripted', 'Selectors need a scripted read of the page')
        require(test.get('dormantNative') is None or validation['level'] == 'scripted', 'A dormant component needs a scripted read of the page')
        require(test.get('draftId') is None or test_id(test['draftId']), 'draftId must be the numeric Noibu test id')
        require(test.get('prototypeComponent') is None or test['prototypeComponent'] in COMPONENTS, 'prototypeComponent is one of ' + ', '.join(sorted(COMPONENTS)))
        require(test.get('prototypeViewport') is None or test['prototypeViewport'] in {'mobile', 'desktop'}, 'prototypeViewport is mobile or desktop')
        require(test.get('prototypeUrl') is None or text(test['prototypeUrl']) and test['prototypeUrl'].startswith('https://') and not any(c.isspace() for c in test['prototypeUrl']), 'prototypeUrl is the https address a publish returned, or null')
        design = test.get('design')
        require(design is None or isinstance(design, dict) and design.get('confirmed') is True and type(design.get('specVersion')) is int and isinstance(design.get('spec'), list), 'design is a confirmed prototype design (confirmed, specVersion, spec) or null')
        require(test.get('setup') is None or isinstance(test['setup'], dict) and all(v is None or text(v) for v in test['setup'].values()), 'setup holds text fields')
        for key in ['metricVolume', 'overlap', 'fixFirst', 'surface', 'flagKey']:
            require(test.get(key) is None or text(test[key]), f'{key} must be text or null')
        ranks.append(test['rank'])
        titles.append(test['title'])
    require(ranks == list(range(1, len(ranks) + 1)) and len(set(titles)) == len(titles), 'Ranks run 1..n and titles are unique')
    drafts = value.get('drafts', [])
    require(isinstance(drafts, list) and len(drafts) <= 5, 'At most five listed drafts')
    for draft in drafts:
        require(isinstance(draft, dict) and test_id(draft.get('draftId')) and text(draft.get('title')), 'A listed draft needs its numeric id and title')

def validate_candidates(value, warnings=None):
    """Raise ValueError on an invalid handoff; return it unchanged otherwise.

    `warnings`, when given, is a list that notes are appended to.
    """
    warn = warnings if warnings is not None else []
    require(isinstance(value, dict), 'Unsupported handoff schema')
    if value.get('schema') == 'noibu.ab-candidates/2':
        validate_2(value)
    elif value.get('schema') == 'noibu.ab-candidates/3':
        validate_3(value, warn)
    else:
        raise ValueError('Unsupported handoff schema')
    no_nonfinite(value)
    return value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    warnings = []
    try:
        data = validate_candidates(json.loads(args.input.read_text()), warnings)
    except (ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f'Invalid handoff: {exc}\n')
    for note in warnings:
        print('Note: ' + note)
    print(f"Validated {len(data['tests'])} candidates; no Noibu objects were created.")

if __name__ == '__main__':
    main()
