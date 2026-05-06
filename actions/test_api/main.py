from forepaas.dwh import connect, bulk_insert
import requests
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def get_inpi_token():
    response = requests.post(
        "https://registre-national-entreprises.inpi.fr/api/sso/login",
        json={
            "username": "interfaces.api@ccifrance.fr",
            "password": "4d4#6QcZ5Y#L@$pq2M@m"
            }
    )
    return response.json()["token"]

def get_inpi_diff(token, date_from, date_to):
    headers = {"Authorization": f"Bearer {token}"}
    records = []
    search_after = None
    
    while True:
        params = {
            "pageSize": 10,  # petit pour le test
            "from": date_from,
            "to": date_to,
        }
        if search_after:
            params["searchAfter"] = search_after
            
        response = requests.get(
            "https://registre-national-entreprises.inpi.fr/api/companies/diff",
            headers=headers,
            params=params
        )
        
        data = response.json()
        if not data:
            break
            
        records.extend(data)
        
        search_after = response.headers.get("pagination-search-after")
        if not search_after or len(records) >= 10:  # limite à 10 pour le test
            break
    
    return records


def customfunc(event):
    logger.info("Test API INPI...")
    
    token = get_inpi_token()
    logger.info("Token OK")
    
    records = get_inpi_diff(token, "2026-01-01", "2026-01-02")
    logger.info(f"{len(records)} entreprises récupérées")
    
    rows = []
    for i, record in enumerate(records):
        company = record.get("company", {})
        rows.append({
            "siren": company.get("formality", {}).get("siren"),
            "date_mise_a_jour_rne": company.get("updatedAt"),
        })

    
    cn = connect("dwh/rne_public/")
    df = pd.DataFrame(rows)
    stats = bulk_insert(cn, "test_api", df)
    logger.info(f"✅ test_api : {len(df)} lignes insérées — {stats}")
    del cn