"""Build a daily treasury cash forecast with committed-only versus planned scenarios."""
import argparse
import json
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date, timedelta


def day(value, name):
    try:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError()
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} must be YYYY-MM-DD") from None

def money(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(f"{name} must be numeric") from None
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result

from datetime import timedelta


def run(data):
    start=day(data['start'],'start'); end=day(data['end'],'end')
    if end<start or (end-start).days>3660: raise ValueError('invalid forecast horizon; maximum 3661 days')
    opening=money(data['opening_cash'],'opening_cash')
    floor=money(data.get('minimum_cash',0),'minimum_cash')
    amounts={}; seen=set(); omitted=[]
    for f in data['flows']:
        ident=f['id']; when=day(f['date'],'date'); amount=money(f['amount'],'amount')
        state=f['status']
        if not isinstance(ident,str) or not ident or ident in seen: raise ValueError('duplicate or invalid flow ID')
        seen.add(ident)
        if state not in ('committed','planned'): raise ValueError('status must be committed or planned')
        if when<start: raise ValueError('historical flows must be included in opening cash instead')
        if when>end: omitted.append(ident); continue
        amounts.setdefault(when,{'committed':Decimal(0),'planned':Decimal(0)})[state]+=amount
    rows=[]; committed=planned=opening
    breach_c=breach_p=None
    for t in range((end-start).days+1):
        now=start+timedelta(days=t)
        a=amounts.get(now,{'committed':Decimal(0),'planned':Decimal(0)})
        committed+=a['committed']; planned+=a['committed']+a['planned']
        if committed<floor and breach_c is None: breach_c=now.isoformat()
        if planned<floor and breach_p is None: breach_p=now.isoformat()
        rows.append({'date':now.isoformat(),'committed_flow':str(a['committed']),'planned_flow':str(a['planned']),'committed_only_balance':str(committed),'all_plans_balance':str(planned),'committed_shortfall':str(max(floor-committed,Decimal(0))),'all_plans_shortfall':str(max(floor-planned,Decimal(0)))})
    return {'opening_cash':str(opening),'minimum_cash':str(floor),'daily':rows,'first_breach_committed_only':breach_c,'first_breach_all_plans':breach_p,'after_horizon_flow_ids':omitted}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
