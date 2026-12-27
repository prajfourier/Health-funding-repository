// Compute once per evidence dimension. Each row enters exactly one bucket per dimension.
(function (root) {
  'use strict';
  const dimensions = {
    recipient: 'Recipient country',
    institution: 'Awardee institution',
    affiliation: 'Researcher affiliation',
    site: 'Research location'
  };
  const MULTIPLE = 'Multiple countries', UNMAPPED = 'Income unclassified', ABSENT = 'No country evidence';
  const reserved = [MULTIPLE, UNMAPPED, ABSENT];
  const codeOK = c => typeof c === 'string' && /^[A-Z]{2}$/.test(c);
  const list = v => Array.isArray(v) ? v : [];
  const nonempty = x => typeof x === 'string' && x.trim().length > 0;

  function validateIncome(income) {
    if (!income || typeof income !== 'object' || Array.isArray(income) ||
        Object.entries(income).some(([k,v]) => !codeOK(k) || !nonempty(v) || reserved.includes(v))) {
      throw Error('Use uppercase two-letter country codes and distinct nonempty income labels.');
    }
    return income;
  }

  function readEvidence(file, dataset) {
    const ids = new Set(dataset.records.map(r => r.id));
    if (!nonempty(file?.version) || file.dataset_type !== dataset.dataset_type ||
        !Array.isArray(file.records) || !file.records.length) {
      throw Error('Provide a versioned evidence file for the current dataset type.');
    }
    const byId = new Map();
    for (const entry of file.records) {
      if (!ids.has(entry?.id) || !['affiliation','site'].includes(entry.kind) ||
          !codeOK(entry.country_code) || !nonempty(entry.source) || entry.status !== 'verified') {
        throw Error('Each entry needs a loaded award ID, affiliation or site, two-letter country code, source and verified status.');
      }
      if (!byId.has(entry.id)) byId.set(entry.id, {affiliation:[], site:[]});
      byId.get(entry.id)[entry.kind].push(entry);
    }
    return {version:file.version, byId};
  }

  function countries(row, kind, evidence, synthetic) {
    const reviewed = evidence?.byId.get(row.id)?.[kind] || [];
    if (kind === 'site') return reviewed.map(x => x.country_code);
    if (kind === 'affiliation') {
      const extracted = list(row.researcher_affiliations).filter(x =>
        ['investigator_affiliation','investigator_institution_match'].includes(x?.basis));
      return [...extracted, ...reviewed].map(x => x.country_code).filter(codeOK);
    }
    const recipient = kind === 'recipient';
    const entries = recipient ? row.recipient_countries : row.institution_awarded;
    const codes = list(entries).map(x => x?.country_code).filter(codeOK);
    if (codes.length) return codes;
    const bases = recipient ? ['Award recipient geography','Multiple recipient countries']
                            : ['Matched institution location','Multiple institution countries'];
    if (recipient && synthetic) bases.push('Synthetic geography');
    if (bases.includes(row.country_basis) && (codeOK(row.country) || row.country === 'Multiple')) {
      return [row.country];
    }
    return [];
  }

  function bucket(codes, income) {
    const unique = new Set(codes);
    if (!unique.size) return ABSENT;
    if (unique.size > 1 || unique.has('Multiple')) return MULTIPLE;
    const [code] = unique;
    return Object.hasOwn(income, code) ? income[code] : UNMAPPED;
  }

  function summarize(group, rows) {
    const child = rows.filter(r => r.child_award === true).length;
    const usable = rows.filter(r => r.child_award === false);
    const values = usable.map(r => r.amount_usd).filter(Number.isFinite).sort((a,b) => a-b);
    const n = values.length, mid = Math.floor(n/2);
    const cents = values.map(v => Math.round(v * 100));
    return {
      group, awards:rows.length, child, unknownHierarchy:rows.length-child-usable.length,
      known:n, missing:usable.length-n,
      sumUSD:n ? cents.reduce((a,b) => a+b,0)/100 : null,
      medianUSD:n ? (cents[mid]+cents[Math.floor((n-1)/2)])/200 : null
    };
  }

  function compare(filtered, reference, {all=false, evidence=null, synthetic=false}={}) {
    const income = validateIncome(reference.income);
    const labels = [...new Set(Object.values(income))];
    const rows = all ? filtered : filtered.filter(r => r.scope === true);
    const views = {};
    const pairs = new Map();
    const bins = Object.fromEntries(Object.keys(dimensions).map(k =>
      [k,new Map([...labels,...reserved].map(g => [g,[]]))]));
    for (const row of rows) {
      const group = {};
      for (const k of Object.keys(dimensions)) {
        group[k] = bucket(countries(row, k, evidence, synthetic), income);
        bins[k].get(group[k]).push(row);
      }
      if (labels.includes(group.affiliation) && labels.includes(group.site)) {
        const key = JSON.stringify([group.affiliation,group.site]);
        if (!pairs.has(key)) pairs.set(key, []);
        pairs.get(key).push(row);
      }
    }
    for (const [k,groups] of Object.entries(bins)) {
      const stats = [...groups].map(([name,g]) => summarize(name,g));
      views[k] = {classified:stats.slice(0,labels.length).reduce((s,g)=>s+g.awards,0),
                  absent:groups.get(ABSENT).length, groups:stats};
    }
    return {
      cohort:all ? 'All filtered awards' : 'Research flag true',
      filtered:filtered.length, research:filtered.filter(r=>r.scope===true).length,
      flagFalse:filtered.filter(r=>r.scope===false).length,
      unknownScope:filtered.filter(r=>typeof r.scope!=='boolean').length,
      total:rows.length, labels, views,
      paired:[...pairs].map(([key,g]) => {
        const [affiliation,site] = JSON.parse(key);
        const {group,...stats} = summarize(null,g);
        return {affiliation,site,...stats};
      })
    };
  }

  const api = {dimensions, compare, readEvidence, validateIncome};
  if (typeof module !== 'undefined') module.exports = api;
  else root.Equity = api;
})(globalThis);
