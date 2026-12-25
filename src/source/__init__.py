import os
from datetime import date

from .arxiv import Arxiv
from .base import Source
from .crossref import Crossref
from .europepmc import EuropePMC
from .openalex import OpenAlex


def sources():
    clients = dict(arxiv=Arxiv, crossref=Crossref, openalex=OpenAlex,
                   europepmc=EuropePMC)
    try:
        start = date.fromisoformat(os.environ["DATE_FROM"])
        end = date.fromisoformat(os.environ["DATE_TO"])
    except (KeyError, ValueError) as error:
        raise ValueError("Задайте DATE_FROM и DATE_TO в формате ГГГГ-ММ-ДД") from error
    limit = int(os.environ["LIMIT"])
    if start > end or limit < 1:
        raise ValueError("Проверьте DATE_FROM, DATE_TO и LIMIT")
    configured = {}
    for name, client in clients.items():
        prefix = name.upper()
        url = os.getenv(f"{prefix}_URL", "").strip()
        if not url:
            continue
        if not url.startswith("https://"):
            raise ValueError(f"Укажите HTTPS-адрес в {prefix}_URL")
        count = int(os.getenv("ARXIV_LIMIT", limit)) if name == "arxiv" else limit
        if count <= 0:
            raise ValueError("ARXIV_LIMIT должен быть положительным")
        token = os.getenv(f"{prefix}_KEY", "").strip()
        configured[name] = client(url, token, start, end, count)
    if not configured:
        raise ValueError("Укажите хотя бы один адрес источника в .env")
    return configured
