"""Editorial text for one checksum-locked snapshot. All tables use the local analysis."""
import base64
from html import escape
from analyze import CORE, EXPECTED, HRSA, money, profile


def table(cols, rows):
    header = ''.join(f'<th>{escape(str(x))}</th>' for x in cols)
    body = ''.join('<tr>'+''.join(f'<td>{escape(str(v))}</td>' for v in row)+'</tr>'
                   for row in rows)
    return f'<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>'


def report(out, groups, data):
    rows = groups['All']
    research = groups['Research']
    n = len(rows)
    p = {k: profile(g) for k, g in groups.items()}
    m = {k: money(g) for k, g in groups.items()}
    labels = ['All', 'Research', 'Flag false', 'Unknown']
    source = [r for r in rows if r['provenance'] == HRSA]
    outside = groups['Outside HRSA feed']
    # Guard the main comparisons in the editorial text as well as checking the input hash.
    assert [p[k]['n'] for k in labels] == [1000, 397, 456, 147]
    assert p['All']['country_missing'] == 547 and p['All']['complete_five'] == 313
    assert p['Research']['direct'] == 51 and p['Research']['proxy'] == 286
    assert m['All']['analyzed'] == 906 and m['Research']['analyzed'] == 345
    assert profile(source)['country_missing'] == len(source) == 428
    assert sum(m[k]['sum'] for k in labels[1:]) == m['All']['sum']

    def figure(key, alt):
        img = base64.b64encode((out / (key+'.png')).read_bytes()).decode()
        return f'<img src="data:image/png;base64,{img}" alt="{escape(alt)}">'

    def page(i, title, content):
        return f"""<section><header>OPENALEX &nbsp; / &nbsp; MATERNAL HEALTH
        <span>DESCRIPTIVE PILOT &nbsp; • &nbsp; {i} / 4</span></header>
        <h1>{title}</h1>{content}
        <footer>OpenAlex Awards &nbsp; / &nbsp; Extracted {data['generated_at'][:10]} UTC
        <span>Selected search results only &nbsp; • &nbsp; {i}</span></footer></section>"""

    scope_table = table(['Research flag', 'Records', 'Share', 'USD known', 'Geography assigned',
                         'Five fields known'],
                        [[k, p[k]['n'], f"{p[k]['n']/n:.1%}", p[k]['amount_usd_known'],
                          p[k]['country_known'], p[k]['complete_five']] for k in labels[1:]+['All']])
    pages = [page(1, 'What did the maternal health search capture?', f"""
    <p class="lead">Of 1,000 awards returned for “maternal health”, OpenAlex flagged
    <b>397 as research</b>. The distinction matters for both the recorded award values and
    the availability of recipient information.</p>
    <h2>Study design</h2>
    <p>We examined the first 1,000 unique award IDs in the saved API order on 22 December 2026.
    The query had no additional filter and reported 13,133 matches. We kept all records and
    described the subset with a true research flag separately. Neither the free-text match nor
    the flag establishes maternal health research eligibility. No manual screening was performed.</p>
    {scope_table}
    <p class="caption">Research = flag true. Unknown means the flag was null. The five fields are
    geography, research status, USD amount, start year and primary topic. A false flag is known.</p>
    <h2>Start years in the retrieved records</h2>
    {figure('starts','2023 was the most common recorded start year with 196 awards. Ten records had no start year.')}
    <p class="caption">Bar labels count awards. The first bar pools 167 starts from 1977 to 2014.
    One 2027 start postdates the extract and was retained for review. The distribution cannot establish a time trend.</p>
    <h2>Search composition</h2>
    <p>Across 106 funder names, the Health Resources and Services Administration accounted for
    432 records. Only 17 of these had a true research flag. Among research-flagged records,
    the Canadian Institutes of Health Research appeared most often (48 of 397).</p>
    <p>“Global Maternal and Child Health” was the primary topic on 505 of 1,000 records,
    including 56 of 397 in the research subset. Topic labels and research flags answer different
    questions. The sample cannot estimate global funding or the prevalence of research among all matches.</p>""")]

    def missing(k, a):
        x = p[k][a+'_missing']
        return f"{x} ({x/p[k]['n']:.1%})"

    coverage = table(['Field', 'Known / 1,000', 'Missing / 1,000', 'Missing / 397 research'],
                     [[name, p['All'][a+'_known'], missing('All', a), missing('Research', a)]
                      for a, name in zip(CORE, ['Geography', 'Research status', 'Recorded USD',
                                                'Start year', 'Primary topic'])])
    pages.append(page(2, 'Where does metadata go missing?', f"""
    <p class="lead">Geography was missing from <b>547 records</b>. One data feed accounted for
    {len(source)/547:.1%} of this gap. Reporting one completeness rate obscures large differences between sources.</p>
    {coverage}
    <p class="caption">Missing = null in a captured field. Research status is complete in the subset by definition.
    The full field inventory is in completeness.csv.</p>
    <h2>Missing values within each source feed</h2>
    {figure('missing','The HRSA feed lacks geography for 428 of 428 records. The NIH exporter lacks amounts for 26 of 149.')}
    <p class="caption">Each cell gives the percentage missing within its row. Darker cells indicate more missing data.
    The eight largest of 66 provenance labels are shown separately. Parentheses give row sizes.</p>
    <h2>Why complete records would change the sample</h2>
    <p>Only 313 records had all five fields. Among these, 292 (93.3%) were research-flagged,
    compared with 39.7% of the full sample. Geography alone was missing in 481 records.
    We therefore used field-specific denominators and retained incomplete records.</p>
    <p>All 428 records from <code>hrsa_data_warehouse</code> lacked geography, and 411 had a
    false research flag. Excluding that feed leaves {p['Outside HRSA feed']['country_missing']}
    of {len(outside)} ({119/len(outside):.1%}) without geography. This sensitivity check describes the
    influence of source mix. It cannot identify where the information was lost.</p>"""))
    def geo(g):
        return [sum(r['country_basis'] == basis for r in g) for basis in
                ('Award recipient geography','Multiple recipient countries',
                 'Matched institution location','Multiple institution countries', None)]

    geography = table(['Evidence', 'All records', 'Research flag true'],
                      [[label, f'{a} ({a/n:.1%})', f'{b} ({b/len(research):.1%})']
                       for label, a, b in zip(['Recipient · one country', 'Recipient · multiple',
                                               'Institution · one country', 'Institution · multiple',
                                               'No assignment'], geo(rows), geo(research))])
    pages.append(page(3, 'How much geography is directly recorded?', f"""
    <p class="lead">Recipient evidence alone covers <b>122 of 1,000</b> records. Including
    institution locations increases coverage to 453. The additional 331 assignments are proxies.</p>
    {geography}
    <p>Among the 397 research-flagged awards, 337 (84.9%) had an assignment but only
    51 (12.8%) had recipient evidence. Institution matches supplied the other 286.
    Treating every assignment as direct recipient evidence would overstate geographic coverage.</p>
    <h2>Country assignments by evidence source</h2>
    {figure('geography','US 227, Canada 71 and UK 29. The chart includes 437 single-country and 16 multiple-country assignments.')}
    <p class="caption">Of 453 assignments, 437 specify a single country across 44 country codes.
    The six most frequent codes are shown individually. The 547 unassigned records are excluded from the chart.</p>
    <p>Institution matches account for 179 of the 227 US assignments and 70 of the 71 Canadian
    assignments. The remaining counts based on recipient evidence are 48 and 1, respectively.
    An institution’s address cannot locate study participants or establish who benefited.</p>
    <h2>What the geography can support</h2>
    <p>The extractor preferred recipient countries, then matched institutions. Each award occupies
    one category. We retained multi-country awards together and allocated no money by country.
    Regional funding shares and equity comparisons would require additional recipient evidence,
    validated coverage and a defined population of eligible awards.</p>"""))

    def dollars(x):
        return f'${x:,.0f}'

    amount_table = table(['Group', 'Used / group', 'Median', 'Middle 50% (USD)', 'Sum (USD m)'],
                         [[k, f"{m[k]['analyzed']} / {m[k]['n']}", dollars(m[k]['median']),
                           f"{dollars(m[k]['q1'])} – {dollars(m[k]['q3'])}",
                           f"{m[k]['sum']/1000000:,.2f}"] for k in labels])
    pages.append(page(4, 'What do the recorded amounts show?', f"""
    <p class="lead">The median was <b>{dollars(m['Research']['median'])}</b> for 345 eligible
    research-flagged records and <b>{dollars(m['All']['median'])}</b> for 906 eligible records overall.
    The full sample includes large awards with a false research flag.</p>
    <p>USD values were present for 947 records and missing for 53. We excluded 51 flagged
    child awards (41 known amounts) to reduce double counting, then omitted 43 remaining
    missing values. In the research subset, 14 child awards and 38 other records with missing
    amounts were excluded. Quartiles use inclusive linear interpolation.</p>
    {amount_table}
    <p class="caption">Signed nominal amounts. Sums describe recorded values only. They cannot establish spending,
    disbursements or unique funding because hierarchy links may be incomplete. No inflation adjustment was applied.</p>
    <h2>Distribution of recorded values</h2>
    {figure('values','Distribution by recorded USD amount for 906 records overall and the overlapping 345 research records.')}
    <p class="caption">Heights are percentages within each group. Labels count records. Bins include their upper endpoint.
    k = thousand USD, m = million USD. The research group is part of the full sample.</p>
    <p>Seven zeros and one negative value (−$2,607) were kept as recorded. Restricting to
    positive values gives a median of {dollars(money(rows, True)['median'])} (n = 898).
    The negative value needs source verification. The largest ten values accounted for
    {m['All']['top10_pct']}% of the signed sum.</p>
    <h2>Evidence limits and reproducibility</h2>
    <p>All records had an output count, including 859 zeros. Zero links cannot establish
    absence of outputs. The schema 1.0 extract omitted original currencies, exact dates,
    ranked topics and recipient shares. Their upstream completeness cannot be assessed.
    No external verification or population inference was attempted.</p>
    <p class="caption">Source &nbsp; OpenAlex Awards · maternal_health_1000.json · {data['generated_at']}<br>
    SHA-256 &nbsp; <code>{EXPECTED}</code> &nbsp; · &nbsp; See manifest.json.</p>"""))
    css = """
    @page {size:A4; margin:0}
    * {box-sizing:border-box}
    body {margin:0; color:#17334a; background:#eef3f5; font:14px/1.36 Arial,sans-serif}
    section {background:white; margin:18px auto; width:210mm; height:296mm; padding:12mm 15mm 17mm; position:relative}
    section:first-child h1 {font-size:27px}
    section:first-child img {max-height:186px}
    header,footer {color:#086d67; font-size:11px; font-weight:bold; letter-spacing:.85px}
    header {border-top:4px solid #087b73; padding-top:11px}
    footer {position:absolute; bottom:10mm; left:15mm; right:15mm; border-top:1px solid #bdd1d4;
            padding-top:8px; font-weight:normal; letter-spacing:.25px}
    span {float:right}
    h1 {font: bold 30px/1.13 Georgia,serif; letter-spacing:-.45px; margin:23px 0 13px}
    h2 {font-size:17px; margin:13px 0 6px; color:#086d67}
    p {margin:8px 0 11px}
    .lead {font-size:16px; border-left:4px solid #dea242; padding:5px 0 5px 13px; margin-bottom:15px}
    table {border-collapse:collapse; font-size:13px; width:100%; margin:13px 0 6px; font-variant-numeric:tabular-nums}
    th,td {padding:6px 8px; text-align:right; border-bottom:1px solid #dae4e5}
    th:first-child,td:first-child {text-align:left}
    th {background:#18374b; color:white; font-size:12px}
    tr:nth-child(even) {background:#edf5f4}
    img {display:block; width:100%; object-fit:contain; max-height:297px; margin:6px auto}
    .caption {font-size:12px; line-height:1.4; color:#486074; margin:6px 0 12px}
    code {font-size:.92em}
    @media print {body {background:white} section {margin:0; break-after:page} section:last-child {break-after:auto}}
    """
    html = '<!doctype html><html lang="en"><meta charset="utf-8"><title>Maternal health | OpenAlex pilot</title>'
    (out / 'report.html').write_text(html+'<style>'+css+'</style><body>'+''.join(pages)+'</body></html>',
                                     encoding='utf-8')
