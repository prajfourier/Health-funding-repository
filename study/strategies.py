"""Exploratory text vs primary topic retrieval. Never pool with the legacy extract."""
from link import CACHE, save
from analyze import EXPECTED

TOPICS = {
    'Global Maternal and Child Health',
    'Maternal and Neonatal Healthcare',
    'Maternal and fetal healthcare',
    'Maternal Mental Health During Pregnancy and Postpartum',
    'Maternal and Perinatal Health Interventions'
}


def retrieve(query):
    keyword = {'search':'maternal health'}
    rows, pages = query('awards',keyword,1000)
    save(CACHE/'keyword.json',dict(source_hash=EXPECTED,pages=pages,records=rows))
    ids = {r['topic']:r['topic_id'].split('/')[-1] for r in rows if r['topic'] in TOPICS}
    if ids.keys() != TOPICS:
        raise ValueError('Topic dictionary drift')
    print('Keyword sample',len(rows),ids,flush=True)
    filters = {'filter':'primary_topic.id:'+'|'.join(sorted(ids.values()))}
    for name, params in [('topic',filters),('intersection',dict(**keyword,**filters))]:
        rows, pages = query('awards',params,1000)
        if any(r['topic'] not in TOPICS for r in rows):
            raise ValueError('Primary topic filter was not respected')
        save(CACHE/(name+'.json'),dict(source_hash=EXPECTED,pages=pages,records=rows))
        print(name,len(rows),pages[0]['count'],flush=True)
