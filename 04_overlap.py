import pandas as pd

df_wos = pd.read_csv('wos_areas.tsv', sep='\t', dtype_backend='pyarrow')
df_scopus = pd.read_csv('scopus_areas.tsv', sep='\t', dtype_backend='pyarrow')
df_oa = pd.read_csv('openalex_areas.tsv', sep='\t', dtype_backend='pyarrow')
df_corpus = pd.read_csv('openalex_corpus.tsv', sep='\t', usecols=['database_id', 'language_code', 'source_issn_l'], dtype_backend='pyarrow')
df_oa = df_oa.merge(df_corpus, how='left', on='database_id')

# Unique DOIs
wos = set(df_wos.doi.dropna())
scopus = set(df_scopus.doi.dropna())
oa = set(df_oa.doi.dropna())
print(len(wos), len(scopus), len(oa))

# Pairwise overlap
print('WoS in Scopus', len(wos & scopus), len(wos & scopus)/len(wos))
print('WoS in OpenAlex', len(wos & oa), len(wos & oa)/len(wos))
print('Scopus in WoS', len(scopus & wos)/len(scopus))
print('Scopus in OpenAlex', len(scopus & oa), len(scopus & oa)/len(scopus))
print('OpenAlex in WoS', len(oa & wos)/len(oa))
print('OpenAlex in Scopus', len(oa & scopus)/len(oa))

# Shared and exclusive
print('All three', len(wos & scopus & oa))
print('Only WoS', len(wos - scopus - oa), 'Only Scopus', len(scopus - wos - oa), 'Only OpenAlex', len(oa - wos - scopus))

# Overlap by area
df_wos = df_wos[df_wos.doi.notnull()]
df_scopus = df_scopus[df_scopus.doi.notnull()]
df_oa = df_oa[df_oa.doi.notnull()]
for i in [1, 2, 3, 4, 5]:
    print(i,
          'WoS in Scopus', round(100*df_wos.loc[df_wos.main_field_id == i, 'doi'].isin(scopus).mean()),
          'Scopus in WoS', round(100*df_scopus.loc[df_scopus.main_field_id == i, 'doi'].isin(wos).mean()),
          'OpenAlex in WoS', round(100*df_oa.loc[df_oa.main_field_id == i, 'doi'].isin(wos).mean()),
          'OpenAlex in Scopus', round(100*df_oa.loc[df_oa.main_field_id == i, 'doi'].isin(scopus).mean()),
          'only in OpenAlex', round(100*(~df_oa.loc[df_oa.main_field_id == i, 'doi'].isin(wos) & ~df_oa.loc[df_oa.main_field_id == i, 'doi'].isin(scopus)).mean()))

# Overlap by year
u_wos = df_wos.drop_duplicates('doi')
u_scopus = df_scopus.drop_duplicates('doi')
u_oa = df_oa.drop_duplicates('doi')
print('WoS in Scopus', round(100*u_wos.doi.isin(scopus).groupby(u_wos.publication_year).mean(), 1))
print('WoS in OpenAlex', round(100*u_wos.doi.isin(oa).groupby(u_wos.publication_year).mean(), 1))
print('Scopus in WoS', round(100*u_scopus.doi.isin(wos).groupby(u_scopus.publication_year).mean(), 1))
print('Scopus in OpenAlex', round(100*u_scopus.doi.isin(oa).groupby(u_scopus.publication_year).mean(), 1))
print('OpenAlex in WoS', round(100*u_oa.doi.isin(wos).groupby(u_oa.publication_year).mean(), 1))
print('OpenAlex in Scopus', round(100*u_oa.doi.isin(scopus).groupby(u_oa.publication_year).mean(), 1))
print('Only in OpenAlex', round(100*(~u_oa.doi.isin(wos) & ~u_oa.doi.isin(scopus)).groupby(u_oa.publication_year).mean(), 1))

for y in range(2015, 2025):
    last = u_oa[u_oa.publication_year == y]
    w = u_wos.loc[u_wos.publication_year <= y, 'doi']
    s = u_scopus.loc[u_scopus.publication_year <= y, 'doi']
    print(y, round(100*(~last.doi.isin(w) & ~last.doi.isin(s)).mean(), 1))

# Only in OpenAlex
only_oa = df_oa[~df_oa.doi.isin(wos) & ~df_oa.doi.isin(scopus)]
print(only_oa.shape[0])
print(only_oa.main_field_id.value_counts(dropna=False).sort_index())
print(only_oa.groupby('publication_year').size())
print(round(100*only_oa.main_field_id.value_counts(normalize=True).sort_index(), 1))

# Languages
shared_oa = df_oa[df_oa.doi.isin(wos) | df_oa.doi.isin(scopus)]
for df in [only_oa, shared_oa]:
    print(round(100*(df.language_code.notnull() & (df.language_code != 'en')).mean(), 1))
print(only_oa.language_code.value_counts().head(5))

# Sources
covered = pd.Index(shared_oa.source_issn_l.dropna().unique())
no_issn = only_oa.source_issn_l.isnull()
not_covered = ~no_issn & ~only_oa.source_issn_l.isin(covered)
print('sources without records in WoS or Scopus', only_oa.loc[not_covered, 'source_issn_l'].nunique(), not_covered.sum(), round(100*not_covered.mean(), 1))
print('other sources', round(100*(~no_issn & ~not_covered).mean(), 1), 'no ISSN', round(100*no_issn.mean(), 1))
print(only_oa.source_issn_l.value_counts().head(20))
