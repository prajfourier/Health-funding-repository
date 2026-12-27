// World Bank Country and Lending Groups, FY2027. Codes follow the source table row order.
// Channel Islands are represented by GG and JE. Kosovo uses XK.
(function (root) {
  const codes = {
    'Low income': 'AF GW SL BF KP SO BI LR SS CF MG SD TD MW SY CD ML UG ER MZ YE ET NE GM RW',
    'Lower middle income': 'AO IN SN BD KE SB BJ KI TJ BT KG TZ BO LA TL KH LB TG CM LS TN KM MR UZ CG MA VU CI MM VE DJ NA PS EG NP ZM SZ NI ZW GH NG GN PK HT PG HN ST',
    'Upper middle income': 'AL GA ME DZ GE MK AR GD PY AM GT PE AZ ID PH BY IR WS BZ IQ RS BA JM ZA BW JO LK BR KZ LC CV XK VC CN LY SR CO MY TH CU MV TO DM MH TR DO MU TM EC MX TV SV FM UA GQ MD VN FJ MN',
    'High income': 'AS GI PA AD GR PL AG GL PT AW GU PR AU GY QA AT HK RO BS HU RU BH IS SM BB IE SA BE IM SC BM IL SG VG IT SX BN JP SK BG KR SI CA KW ES KY LV KN GG JE LI MF CL LT SE CR LU CH HR MO TW CW MT TT CY MC TC CZ NR AE DK NL GB EE NC US FO NZ UY FI MP VI FR NO PF OM DE PW'
  };
  const income = {};
  for (const [group, list] of Object.entries(codes)) {
    for (const code of list.split(' ')) {
      if (income[code]) throw Error('Duplicate economy code ' + code);
      income[code] = group;
    }
  }
  const reference = {
    version: 'World Bank FY2027',
    effective_date: '2026-07-01',
    source: 'https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups',
    income
  };
  if (typeof module !== 'undefined') module.exports = reference;
  else root.IncomeReference = reference;
})(globalThis);
