#!/usr/bin/env python3

import requests
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
API_URL = os.getenv("API_URL")
API_HEADERS = {"Authorization": f"Token {API_TOKEN}"}

def load_enums(api_url, token, keyfield):
    headers = {'Authorization': f'Token {token}'}
    response = requests.get(api_url + "?page_size=100000", headers=headers, verify=False)
    enums = response.json()
    filtered_enums = {}
    for k in enums["results"]:
        filtered_enums[k["id"]] = k[keyfield]
    return filtered_enums

correspondents = load_enums(API_URL + "/correspondents/", API_TOKEN, "name")
document_types = load_enums(API_URL + "/document_types/", API_TOKEN, "name")

documents = requests.get(API_URL + "/documents/?archive_serial_number__isnull=0&ordering=archive_serial_number&truncate_content=true&page_size=100000", headers=API_HEADERS, verify=False)

if documents.status_code == 200:
    data = documents.json()
    # show selected columns from results semicolon-separated
    print("ASN;Korrespondent;Titel;Dokumenttyp;Ausgestellt;gelöscht")
    for item in data["results"]:
        asn = item['archive_serial_number']
        correspondent = correspondents.get(item['correspondent'], '')
        document_type = document_types.get(item['document_type'], '')
        title = item['title']
        created = datetime.strptime(item['created'], '%Y-%m-%d').strftime('%d.%m.%Y')
        deleted_at = datetime.strptime(item['deleted_at'], '%Y-%m-%d').strftime('%d.%m.%Y') if item['deleted_at'] else ''
        print(f"{asn};{correspondent};{title};{document_type};{created};{deleted_at}")
else:
    print("Error fetching data.")
