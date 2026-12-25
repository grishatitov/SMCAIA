import requests


class PMC:
    endpoint = "https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/"
    storage = "https://pmc-oa-opendata.s3.amazonaws.com"

    @classmethod
    def open_pdf(cls, doi):
        """Сформировать ссылку на PDF в PubMed Central по DOI статьи."""
        response = requests.get(cls.endpoint, params={"ids": doi, "format": "json"}, timeout=15)
        response.raise_for_status()
        for entry in response.json().get("records", []):
            if entry.get("pmcid"):
                uid = entry["pmcid"].split(".")[0] + ".1"
                return f"{cls.storage}/{uid}/{uid}.pdf"
        return None
