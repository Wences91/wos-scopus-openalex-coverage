import pandas as pd

df_wos = pd.read_csv('wos_corpus.tsv', sep='\t', dtype_backend='pyarrow')[['database_id', 'doi', 'publication_year']]
df_scopus = pd.read_csv('scopus_corpus.tsv', sep='\t', dtype_backend='pyarrow')[['database_id', 'doi', 'publication_year']]
df_oa = pd.read_csv('openalex_corpus.tsv', sep='\t', dtype_backend='pyarrow')[['database_id', 'doi', 'publication_year']]

# OpenAlex
df_oa_t = pd.read_csv('../openalex_topics.csv', sep=';', na_values='NULL')
df_oa = df_oa.merge(df_oa_t[['database_id', 'main_field_id']], how='left', on='database_id')
print(sum(df_oa.main_field_id.notnull()))

df_wos.doi = df_wos.doi.str.lower()
df_scopus.doi = df_scopus.doi.str.lower()
df_oa.doi = df_oa.doi.str.lower()

# Web of Science and Scopus
oa_dict = df_oa[df_oa.doi.notnull() & df_oa.main_field_id.notnull()].groupby('doi')['main_field_id'].min()
df_wos['main_field_id'] = df_wos['doi'].map(oa_dict)
df_scopus['main_field_id'] = df_scopus['doi'].map(oa_dict)

# Records by area
for name, df in [('Web of Science', df_wos), ('Scopus', df_scopus), ('OpenAlex', df_oa)]:
    print(name, sum(df.main_field_id.notnull()), round(100*sum(df.main_field_id.notnull())/df.shape[0], 1))
    print(df.main_field_id.value_counts().sort_index())
    print(round(100*df.main_field_id.value_counts().sort_index()/sum(df.main_field_id.notnull()), 1))

# Areas by year and period
for name, df in [('Web of Science', df_wos), ('Scopus', df_scopus), ('OpenAlex', df_oa)]:
    print(name)
    print(round(100*df.main_field_id.notnull().groupby(df.publication_year).mean(), 1))
    print(round(100*pd.crosstab(df.publication_year, df.main_field_id, normalize='index'), 1))
    t = pd.crosstab(df.main_field_id, df.publication_year >= 2020)
    print(round(100*t/t.sum(), 1), round(100*(t[True]/t[False]-1), 1))

# Records without area
oa_dois = pd.Index(df_oa.doi.dropna().unique())
for name, df in [('Web of Science', df_wos), ('Scopus', df_scopus)]:
    no_area = df[df.main_field_id.isnull()]
    print(name)
    print('no DOI', round(100*no_area.doi.isnull().sum()/df.shape[0], 1),
          'DOI not in OpenAlex', round(100*(no_area.doi.notnull() & ~no_area.doi.isin(oa_dois)).sum()/df.shape[0], 1),
          'no area in OpenAlex', round(100*no_area.doi.isin(oa_dois).sum()/df.shape[0], 1))

df_wos.to_csv('wos_areas.tsv', sep='\t', index=False)
df_scopus.to_csv('scopus_areas.tsv', sep='\t', index=False)
df_oa.to_csv('openalex_areas.tsv', sep='\t', index=False)
