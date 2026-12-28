import pandas as pd

df_wos = pd.read_csv('wos_corpus.tsv', sep='\t', dtype_backend='pyarrow')
df_scopus = pd.read_csv('scopus_corpus.tsv', sep='\t', dtype_backend='pyarrow')
df_oa = pd.read_csv('openalex_corpus.tsv', sep='\t', dtype_backend='pyarrow')

# Languages
for name, df in [('Web of Science', df_wos), ('Scopus', df_scopus), ('OpenAlex', df_oa)]:
    print(name)
    print(df['language_code'].value_counts().head(10))
    print(round(100*df['language_code'].value_counts().head(10)/df.shape[0], 1))
    print('languages:', len(df['language_code'].value_counts()), 'no data:', df['language_code'].isna().sum())

# Non-English records by year
for name, df, en in [('Web of Science', df_wos, 'eng'), ('Scopus', df_scopus, 'eng'), ('OpenAlex', df_oa, 'en')]:
    non_en = df[df.language_code.notnull() & (df.language_code != en)].groupby('publication_year').size()
    print(name)
    print(round(100*non_en/df.groupby('publication_year').size(), 1))

# Languages by period
for name, df in [('Web of Science', df_wos), ('Scopus', df_scopus), ('OpenAlex', df_oa)]:
    p1 = df.loc[df.publication_year <= 2019, 'language_code'].value_counts(dropna=False)
    p2 = df.loc[df.publication_year >= 2020, 'language_code'].value_counts(dropna=False)
    print(name)
    print(pd.DataFrame({'2015-2019': round(100*p1/p1.sum(), 1), '2020-2024': round(100*p2/p2.sum(), 1), 'difference': round(100*(p2/p1-1), 1)}).sort_values('2020-2024', ascending=False).head(15))

# Records without DOI
for name, df in [('Web of Science', df_wos), ('Scopus', df_scopus), ('OpenAlex', df_oa)]:
    no_doi = df[df.doi.isnull()].groupby('publication_year').size()
    print(name)
    print(no_doi)
    print(round(100*no_doi/df.groupby('publication_year').size(), 1))

print(df_oa[df_oa.doi.isnull()]['language_code'].value_counts().head(10))
print(round(100*(df_oa.doi.isnull() & df_oa.language_code.notnull() & (df_oa.language_code != 'en')).sum()/df_oa.doi.isnull().sum(), 1))

# Records with DOI
for name, df, en in [('Web of Science', df_wos, 'eng'), ('Scopus', df_scopus, 'eng'), ('OpenAlex', df_oa, 'en')]:
    df = df[df.doi.notnull()]
    non_en = df[df.language_code.notnull() & (df.language_code != en)].groupby('publication_year').size()
    print(name)
    print(round(100*non_en/df.groupby('publication_year').size(), 1))
