(() => {
  'use strict';
  const {summary:s,tables:t} = window.PilotStudy;
  const node = id => document.getElementById(id);
  const pct = (n,d) => d ? (100*n/d).toFixed(1)+'%' : '—';
  function el(tag,text,cls) {
    const e=document.createElement(tag);
    e.textContent=text;
    if(cls) e.className=cls;
    return e;
  }
  function table(id, titles, rows) {
    const view=node(id), grid=el('table','');
    view.className='eq-scroll';
    for(const [i,row] of [titles,...rows].entries()) {
      const tr=el('tr','');
      for(const val of row) tr.append(el(i?'td':'th',val));
      grid.append(tr);
    }
    view.append(grid);
  }
  table('searchTable',['Strategy','API matches','Research flag true','USD known','Institution country','Recipient country'],
    t.searches.map(r=>[r.strategy,r.reported,pct(r.research,r.n),pct(r.usd_known,r.n),pct(r.institution_known,r.n),pct(r.recipient_known,r.n)]));
  const a=t.coverage[0];
  node('scope').textContent=`The original 22 December extract contained ${a.research} awards flagged as research, ${a.flag_false} flagged false and ${a.unknown_scope} with unknown status.`;
  node('funders').textContent=`${a.amount_usd_known} awards had USD amounts and ${a.amount_usd_missing} lacked them. The table measures concentration by award count among identified funders. Other feeds excludes the HRSA warehouse.`;
  table('concentration',['Cohort','Identified / awards','Distinct funders','Largest share','Top five share','HHI'],
    t.concentration.map(r=>[r.cohort,r.identified+' / '+r.awards,r.distinct,pct(r.largest,r.identified),pct(r.top5,r.identified),r.hhi.toFixed(4)]));
  node('workNote').textContent=`${s.linked_awards} awards had links to ${s.works.n} distinct works. Of these, ${s.papers.n} were articles or reviews. No recorded link does not establish absence of outputs.`;
  const annual=t.publication_year.filter(r=>r.year!=null);
  function drawYears() {
    const series=annual.filter(r=>r.year>=Number(node('start').value) && r.year<=Number(node('end').value));
    const sum=k=>series.reduce((n,r)=>n+r[k],0);
    node('period').textContent=series.length ?
      `${sum('n')} papers · ${sum('open')} open out of ${sum('known')} known (${pct(sum('open'),sum('known'))}) · ${sum('missing')} unknown` :
      'Choose an end year at or after the start year.';
    const box=node('annual');
    box.replaceChildren();
    const max=Math.max(1,...series.map(r=>r.n));
    for(const r of series) {
      const row=el('div','','bar-row'), track=el('div','','bar-track'), bar=el('div','','bar-fill');
      bar.style.width=(100*r.n/max)+'%';
      track.append(bar);
      row.append(el('span',r.year+' · '+pct(r.open,r.known)+' open','label'),track,el('span',r.n,'val'));
      box.append(row);
    }
  }
  for(const key of ['start','end']) {
    for(const r of annual) node(key).append(new Option(r.year,r.year));
    node(key).onchange=drawYears;
  }
  node('start').value='2014';
  node('end').value=annual.at(-1).year;
  drawYears();
  table('availability',['Amounts on linked awards','Papers','OA known','Open','Open share'],
    t.oa_by_amount.map(r=>[r.amount_group,r.n,r.known,r.open,pct(r.open,r.known)]));
  const d=s.oa_sensitivity;
  node('influence').textContent=`The open share differed by ${d.gap_pp.toFixed(1)} percentage points (all missing minus all known). Dropping one award and its papers at a time yielded ${d.minimum.toFixed(1)} to ${d.maximum.toFixed(1)} points. This influence range cannot establish causation.`;
  node('places').textContent=`${s.any_lmic} of ${s.papers.n-s.no_income} papers with classified countries had at least one low- or middle-income country affiliation. ${s.mixed_income} of those also included a high-income country. The table groups papers with several countries separately. World Bank FY2027 groups apply to all years.`;
  const units=[...new Set(t.income.map(r=>r.unit))];
  table('placesTable',['Income group',...units],[...new Set(t.income.map(r=>r.category))].map(g=>
    [g,...units.map(unit=>t.income.find(r=>r.unit===unit&&r.category===g).n)]));
  node('auditNote').textContent=`${s.audit.flags} unverified flags across ${s.audit.distinct} records. Several flags can refer to the same record. Each requires review before drawing conclusions about error rates.`;
  table('auditTable',['Review rule','Flags'],t.audit_counts.map(r=>[r.rule.replaceAll('_',' '),r.flags]));
})();
