import pandas as pd

# Web of Science
df_wos = pd.read_csv('../wos.csv', sep=';', na_values='NULL', dtype_backend='pyarrow')
df_wos['document_type'].value_counts()

df_wos.loc[df_wos.source_isbn_1.notnull() & df_wos.document_type.isin(['Article']), 'document_type'] = 'Chapter'
df_wos.loc[df_wos.source_type.isin(['book']) & df_wos.document_type.isin(['Article']), 'document_type'] = 'Chapter'

df_wos = df_wos[df_wos['document_type'].isin(['Article', 'Review', 'Letter'])][['database_id', 'doi', 'document_type', 'publication_year', 'language_code']].drop_duplicates()
print(df_wos['document_type'].value_counts())
print(df_wos['publication_year'].value_counts().sort_index())
print(df_wos.loc[df_wos['publication_year'].isin([2015,2016,2017,2018,2019]), 'document_type'].value_counts())
print(df_wos.loc[df_wos['publication_year'].isin([2020,2021,2022,2023,2024]), 'document_type'].value_counts())
df_wos.to_csv('wos_corpus.tsv', sep='\t', index=False)

# Scopus
df_scopus = pd.read_csv('../scopus.csv', sep=';', na_values='NULL', dtype_backend='pyarrow')
df_scopus['document_type'].value_counts()

df_scopus = df_scopus[df_scopus['document_type'].isin(['Article', 'Review', 'Letter'])][['database_id', 'doi', 'document_type', 'publication_year', 'language_code']].drop_duplicates()
print(df_scopus['document_type'].value_counts())
print(df_scopus['publication_year'].value_counts().sort_index())
print(df_scopus.loc[df_scopus['publication_year'].isin([2015,2016,2017,2018,2019]), 'document_type'].value_counts())
print(df_scopus.loc[df_scopus['publication_year'].isin([2020,2021,2022,2023,2024]), 'document_type'].value_counts())
df_scopus.to_csv('scopus_corpus.tsv', sep='\t', index=False)

# OpenAlex
df_oa = pd.read_csv('../openalex.csv', sep=';', na_values='NULL', dtype_backend='pyarrow')

df_oa = df_oa[df_oa.document_type.isin(['article', 'review', 'letter']) & df_oa.source_type.isin(['journal'])][['database_id', 'doi', 'document_type', 'publication_year', 'language_code', 'source_issn_l']]
df_oa = df_oa.drop_duplicates()
print(df_oa['document_type'].value_counts())
print(df_oa['publication_year'].value_counts().sort_index())
print(df_oa.loc[df_oa['publication_year'].isin([2015,2016,2017,2018,2019]), 'document_type'].value_counts())
print(df_oa.loc[df_oa['publication_year'].isin([2020,2021,2022,2023,2024]), 'document_type'].value_counts())
df_oa.to_csv('openalex_corpus.tsv', sep='\t', index=False)
