import trafilatura


def extract_url_text(url: str) -> str:
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        raise ValueError(f"Nao foi possivel baixar o conteudo de: {url}")

    text = trafilatura.extract(
        downloaded,
        include_comments=False,
        include_tables=True,
        favor_precision=True,
    )
    if not text or not text.strip():
        raise ValueError(f"Nenhum texto util encontrado em: {url}")

    return text.strip()
