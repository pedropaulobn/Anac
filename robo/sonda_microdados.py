"""Sonda de diagnostico da pagina de microdados (so leitura, nao baixa nada).

Mostra como os links da Basica/Combinada aparecem no html cru que o robo
recebe e testa se o endereco do arquivo responde (pede so 4 bytes).
Nao clica, nao resolve verificacao nenhuma.
"""
import re

import requests

URL = ("https://www.gov.br/anac/pt-br/assuntos/regulados/empresas-aereas/"
       "Instrucoes-para-a-elaboracao-e-apresentacao-das-demonstracoes-contabeis/"
       "envio-de-informacoes/microdados")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
RE_URL = re.compile(r"https?:[^\s\"'<>]*?(basica|combinada)(\d{4})-?(\d{2})\.zip", re.IGNORECASE)
RE_HREF_ROBO = re.compile(r"""href\s*=\s*["']([^"']+)["']""", re.IGNORECASE)


def main():
    r = requests.get(URL, headers={"User-Agent": UA}, timeout=60)
    html = r.text
    print(f"status={r.status_code} tamanho={len(html)}")
    hrefs = [h for h in RE_HREF_ROBO.findall(html) if "basica" in h.lower()]
    print(f"hrefs que o robo enxerga com 'basica': {len(hrefs)} | exemplo: {hrefs[:2]}")
    for alvo in ("basica2026-10.zip", "combinada2026-10.zip"):
        i = html.find(alvo)
        print(f"contexto de {alvo}: {html[max(0, i - 300):i + 120]!r}" if i >= 0 else f"{alvo}: ausente")
    print(f"contagem de 'Atualizado em': {html.count('Atualizado em')} | 'Modificado em': {html.count('Modificado em')}")

    achados = {}
    for m in RE_URL.finditer(html.replace("\\/", "/")):
        achados.setdefault(m.group(0), None)
    print(f"urls de zip achadas por regex direta: {len(achados)}")
    teste = [u for u in achados if "2026-10" in u or "202610" in u]
    print(f"urls de 2026-10: {teste}")
    for u in teste[:1]:
        for suf in ("/@@download/file", "/@@display-file/file", ""):
            try:
                t = requests.get(u + suf, headers={"User-Agent": UA, "Range": "bytes=0-3"},
                                 timeout=60, stream=True)
                ini = t.raw.read(4)
                print(f"  {suf or '(sem sufixo)'}: status={t.status_code} "
                      f"tipo={t.headers.get('content-type')} faixa={t.headers.get('content-range')} "
                      f"inicio={ini!r}")
                t.close()
            except Exception as e:
                print(f"  {suf}: erro {e}")


if __name__ == "__main__":
    main()
