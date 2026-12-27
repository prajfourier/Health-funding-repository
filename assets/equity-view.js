// Offline dashboard view. Enrollment in a geography dimension requires its own evidence.
(function (root) {
  'use strict';
  const {dimensions, compare, readEvidence} = root.Equity;
  const descriptions = {
    recipient: 'Countries listed as award recipients. These may reflect organizational addresses or places of performance. They cannot establish study sites.',
    institution: 'Locations of matched awardee institutions. An institution receiving an award need not employ every investigator or host the research.',
    affiliation: 'Countries of investigators’ affiliations, including matches to their affiliated institutions. These describe work affiliations, not nationality or field sites.',
    site: 'Countries where research was conducted, based only on reviewed site evidence. An associated award value does not measure local expenditure.'
  };
  let dataset, evidence, selected = 'recipient', all = false;
  const usd = new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2});
  const money = x => x === null ? '—' : usd.format(x);
  const percent = (n,d) => d ? (100*n/d).toFixed(1)+'%' : '—';

  function el(tag, text, cls) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function button(label, action) {
    const b = el('button',label);
    b.onclick = action;
    return b;
  }

  function statsTable(stats, paired=false) {
    const wrap = el('div',undefined,'eq-scroll');
    const t = el('table'), head = el('tr');
    const labels = paired ? ['Affiliation','Research site'] : ['Income group'];
    const headers = [...labels,'Awards','Child','Flag unknown','USD known','USD missing','Sum (USD)','Median (USD)'];
    for (const name of headers) head.append(el('th', name));
    t.append(head);
    for (const g of stats) {
      const tr = el('tr');
      const group = paired ? [g.affiliation,g.site] : [g.group];
      for (const x of [...group,g.awards,g.child,g.unknownHierarchy,g.known,g.missing,
                       money(g.sumUSD),money(g.medianUSD)]) tr.append(el('td', x));
      t.append(tr);
    }
    wrap.append(t);
    return wrap;
  }

  function render(target, rows, data, custom, download) {
    if (dataset !== data) {
      dataset = data;
      evidence = null;
      selected = 'recipient';
      all = false;
    }
    const synthetic = data.dataset_type === 'synthetic_demo';
    const ref = custom && Object.keys(custom.income).length ? custom : root.IncomeReference;
    const result = compare(rows,ref,{all,evidence,synthetic});
    const view = result.views[selected];
    const redraw = () => {
      target.replaceChildren();
      render(target, rows, data, custom, download);
    };
    const box = el('div',undefined,'equity');
    target.append(box);
    if (synthetic) box.append(el('p','SYNTHETIC DEMONSTRATION · All geography and award values here are fictional.','eq-warning'));
    const top = el('div',undefined,'eq-head');
    const scope = el('select');
    scope.setAttribute('aria-label','Equity cohort');
    scope.append(new Option('Research flag true','research'), new Option('All filtered awards','all'));
    scope.value = all ? 'all' : 'research';
    scope.onchange = () => {all = scope.value === 'all'; redraw();};
    top.append(el('h2','Award values by country income group'),scope);
    box.append(top,el('p',result.total+' awards in this comparison · '+result.filtered+' filtered records ('+
      result.research+' research, '+result.flagFalse+' flagged false, '+result.unknownScope+' unknown).'));
    const source = el('p',ref.version+' · Fixed classification from '+ref.effective_date+
      ' across all years. '+(ref === root.IncomeReference ? '' : 'Imported reference. '),'eq-note');
    if (ref === root.IncomeReference) {
      const a = el('a','World Bank classification');
      a.href = ref.source;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
      source.append(a);
    } else source.append(document.createTextNode(String(ref.source)));
    box.append(source);
    const cards = el('div',undefined,'eq-cards');
    for (const [k, title] of Object.entries(dimensions)) {
      const count = result.views[k].classified;
      const b = button(title,()=>{selected=k; redraw(); target.querySelector('[aria-pressed=true]').focus();});
      b.dataset.kind = k;
      b.setAttribute('aria-pressed',String(k===selected));
      b.append(el('strong',count+' / '+result.total),el('small','single country classified'));
      cards.append(b);
    }
    box.append(cards,el('p',descriptions[selected],'eq-callout'));
    if (!all && !result.total) box.append(el('p','No research-flagged records match. Review your filters or select all filtered awards.'));
    else if (!result.total) box.append(el('p','No records match your filters.'));
    else if (view.absent === result.total) box.append(el('p','No '+dimensions[selected].toLowerCase()+
      ' evidence for these awards. The distribution is unknown. Other geography fields are never substituted.','eq-warning'));
    if (data.schema_version==='1.0' && !synthetic) {
      box.append(el('p','Legacy extract · Only the chosen recipient or institution country was retained per award. Affiliation and site comparisons require additional evidence.','eq-note'));
    }
    if (view.classified && !view.groups.slice(0,result.labels.length).some(g=>g.known)) {
      box.append(el('p','No eligible USD amounts are recorded for the classified awards.','eq-note'));
    } else if (view.classified) {
      const chart = el('div',undefined,'eq-bars');
      const groups = view.groups.slice(0,result.labels.length);
      const max = Math.max(...groups.map(g=>Math.abs(g.sumUSD ?? 0)));
      box.append(el('h3','Recorded nominal USD by '+dimensions[selected].toLowerCase()));
      for (const g of groups) {
        const line = el('div'), track = el('div'), fill = el('span');
        fill.style.width = max && g.sumUSD != null ? Math.abs(g.sumUSD)/max*100+'%' : '0';
        if (g.sumUSD < 0) fill.className = 'negative';
        track.append(fill);
        line.append(el('span',g.group),track,el('strong',money(g.sumUSD)));
        chart.append(line);
      }
      box.append(chart,el('p',percent(view.classified,result.total)+' of selected awards have one classified country. Bars show absolute sum size. Negative sums appear in orange.','eq-note'));
    }
    box.append(statsTable(view.groups),el('p','Counts include all awards. USD summaries exclude children and unknown child flags before counting known and missing values. A dash means no usable amount. Multiple countries remain separate. Each view describes the same cohort, so never add views together.','eq-note'));
    box.append(el('h3','Researcher affiliation and research location on the same award'));
    const pairedCount = result.paired.reduce((s,g)=>s+g.awards,0);
    box.append(el('p',pairedCount+' of '+result.total+' awards have a single classified country in both views. '+
      (pairedCount ? 'These values describe associated awards. The direction of funding flows is unknown.' :
        'No paired comparison is possible with the selected evidence.')));
    if (pairedCount) box.append(statsTable(result.paired,true));

    const actions = el('div',undefined,'eq-head');
    const upload = el('input');
    upload.type = 'file';
    upload.accept = '.json';
    upload.hidden = true;
    const error = el('p',undefined,'error');
    error.setAttribute('role','alert');
    upload.onchange = async () => {
      const file = upload.files[0];
      if (!file) return;
      try {
        const contents = JSON.parse(await file.text());
        if (data !== dataset || !box.isConnected) return;
        evidence = readEvidence(contents,data);
        redraw();
      } catch (err) {
        error.textContent = err.message;
        upload.value = '';
      }
    };
    actions.append(button('Load reviewed evidence',()=>upload.click()),upload);
    if (evidence) actions.append(button('Remove evidence',()=>{evidence=null; redraw();}));
    actions.append(button('Export comparison (JSON)',()=>{
      const filters = Object.fromEntries(['search','funder','topic','country','year'].map(k =>
        [k,document.getElementById(k).value]));
      download((synthetic?'SYNTHETIC_':'')+'equity.json',{
        dataset_type:data.dataset_type, extraction:data.generated_at??null,
        evidenceVersion:evidence?.version??null, filters, classification:ref,
        method:'Single countries only. Nominal USD excludes child awards and unknown child flags. Overlapping views. Selected sample only.',
        ...result
      });
    }));
    box.append(actions,error,el('p', (evidence ? 'Loaded '+evidence.version+' for '+evidence.byId.size+' award IDs. ' : '')+
      'Use a reviewed JSON file with award ID, evidence type, country, source and verification status. Reviews are user supplied and cleared when the dataset changes.','eq-note'));
    if (evidence) {
      const details = el('details');
      details.append(el('summary','Reviewed sources for this cohort'));
      for (const row of rows) {
        if (!all && row.scope!==true) continue;
        const item = evidence.byId.get(row.id);
        if (item) for (const x of [...item.affiliation,...item.site]) {
          details.append(el('p',[row.id,dimensions[x.kind],x.country_code,x.source].join(' · ')));
        }
      }
      box.append(details);
    }
    box.append(el('p','This convenience sample cannot establish global equity, beneficiary locations or local expenditure. The dashboard country filter uses recipient geography with awardee fallback, even when comparing sites or affiliations.','eq-note'));
  }
  root.EquityView = {render, reset() {dataset = null; evidence = null;}};
})(globalThis);
