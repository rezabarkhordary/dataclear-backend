import pandas as pd
import phonenumbers, pycountry
from email_validator import validate_email

def normalize_name(s):
    if not isinstance(s,str): return s
    s = s.strip()
    return ' '.join([w.capitalize() for w in s.split()])

def fix_email(e):
    try:
        v = validate_email(e)
        return v.email
    except Exception:
        if not isinstance(e,str): return e
        return e.strip().lower()

def standardize_phone(p, default_country=None):
    if not isinstance(p,str): return p
    try:
        pn = phonenumbers.parse(p, default_country)
        return phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        return p

def normalize_country(c):
    if not isinstance(c,str): return c
    try:
        country = pycountry.countries.get(name=c) or pycountry.countries.get(alpha_2=c.upper())
        if country: return country.name
    except Exception:
        pass
    return c

def dedupe_dataframe(df):
    df = df.copy()
    if 'Email' in df.columns:
        df['__key'] = df['Email'].fillna('').str.lower()
        df = df.sort_values('__key')
        df = df.drop_duplicates(subset='__key', keep='first')
        df = df.drop(columns=['__key'])
    return df

def clean_dataframe(df):
    if 'Name' in df.columns:
        df['Name'] = df['Name'].apply(normalize_name)
    if 'Email' in df.columns:
        df['Email'] = df['Email'].apply(fix_email)
    if 'Phone' in df.columns:
        df['Phone'] = df['Phone'].apply(lambda x: standardize_phone(x, default_country='GB'))
    if 'Country' in df.columns:
        df['Country'] = df['Country'].apply(normalize_country)
    df = dedupe_dataframe(df)
    return df
