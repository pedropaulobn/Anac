"""Sonda de diagnostico da pagina de microdados (so leitura, nao baixa nada).

A pagina passou a trazer a tabela dentro de um bloco de script, com as barras
escritas como \\u002F. Esta sonda desfaz o escape, conta os meses e testa se o
endereco do arquivo responde pedindo so 4 bytes. Nao clica em nada.
"""
import re

import requests

URL = ("https://www.gov.br/anac/pt-br/assuntos/regulados/empresas-aereas/"
       "Instrucoes-para-a-elaboracao-e-apresentacao-das-demonstracoes-contabeis/"
       "envio-de-informacoes/microdados")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
RE_URL = re.compile(r"https://[^\s\"'<>\\]*?(basica|combinada)(\d{4})-?(\d{2})\.zip", re.IGNORECASE)


def main():
    r = requests.get(URL, headers={"User-Agent": UA}, timeout=60)
    html = r.text.replace("\\u002F", "/").replace("\\/", "/")
    print(f"status={r.status_code} tamanho={len(html)}")
    meses = {}
    for m in RE_URL.finditer(html):
        meses.setdefault((m.group(1).lower(), m.group(2) + m.group(3)), m.group(0))
    for seg in ("basica", "combinada"):
        refs = sorted(ref for s, ref in meses if s == seg)
        print(f"{seg}: {len(refs)} meses, de {refs[:1]} a {refs[-1:]}; 2026: {[x for x in refs if x.startswith('2026')]}")
    u = meses.get(("basica", "202610"))
    print(f"url basica 2026-10: {u}")
    if u:
        for suf in ("/@@download/file", "/@@display-file/file"):
            try:
                t = requests.get(u + suf, headers={"User-Agent": UA, "Range": "bytes=0-3"},
                                 timeout=60, stream=True)
                ini = t.raw.read(4)
                print(f"  {suf}: status={t.status_code} tipo={t.headers.get('content-type')} "
                      f"faixa={t.headers.get('content-range')} inicio={ini!r}")
                t.close()
            except Exception as e:
                print(f"  {suf}: erro {e}")


if __name__ == "__main__":
    main()
