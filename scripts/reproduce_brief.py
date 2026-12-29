"""Recalculate principal brief findings from released aggregates; no raw data needed."""
import csv
from decimal import Decimal
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT/'reports/v2'/name).open(encoding='utf8',newline='') as f: return list(csv.DictReader(f))


def run():
    cohort=rows('cohorts.csv')[0]
    annual=rows('annual_amounts.csv')
    funders=rows('funder_amounts.csv')
    equity=rows('recipient_income_amounts.csv')
    nominal=Decimal(cohort['observed_nominal_usd'])
    for table in (annual,funders):
        assert sum(int(r['n']) for r in table)==int(cohort['n'])
        assert sum(Decimal(r['observed_nominal_usd']) for r in table if r['observed_nominal_usd'])==nominal
    assert abs(sum(float(r['fractional_awards']) for r in equity)-580)<1e-8
    assert sum(Decimal(r['fractional_nominal_usd']) for r in equity if r['fractional_nominal_usd'])==nominal
    assert sum(int(r['n']) for r in rows('review_sampling.csv'))==90
    top_five=sum(sorted((int(r['n']) for r in funders if r['funder_id']!='Unknown'),reverse=True)[:5])
    result=dict(unique_awards=int(cohort['n']),eligible=int(cohort['eligible_denominator']),
        known_usd=int(cohort['known_usd']),missing_usd=int(cohort['missing_usd']),
        missing_percent=100*int(cohort['missing_usd'])/int(cohort['eligible_denominator']),
        nominal_usd=str(nominal),top_five_funder_awards=top_five,
        incomplete_groups=sum(r['complete']=='False' for r in rows('aggregate_audit.csv')),
        reproduction_scope='Released aggregate arithmetic; independent record-level rebuilding requires the reviewed frozen deposit.')
    assert result['unique_awards']==580 and result['known_usd']==484 and result['incomplete_groups']==19
    print(json.dumps(result,indent=2))


if __name__=='__main__': run()
