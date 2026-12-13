"""Sonda de diagnostico da pagina de microdados (so leitura, nao baixa nada).

Responde se a tabela de arquivos falta porque a pagina e montada por script
(requests ve, Chromium ve) ou porque o gov.br filtra o IP do GitHub (os dois
nao veem). Nao clica, nao resolve verificacao nenhuma.
"""
import re

import requests
from playwright.sync_api import sync_playwright

URL = ("https://www.gov.br/anac/pt-br/assuntos/regulados/empresas-aereas/"
       "Instrucoes-para-a-elaboracao-e-apresentacao-das-demonstracoes-contabeis/"
       "envio-de-informacoes/microdados")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
RE_LINK = re.compile(r"(basica|combinada)\d{4}-?\d{2}\.zip", re.IGNORECASE)


def _resumo(nome, html, extra=""):
    links = RE_LINK.findall(html)
    titulo = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    mod = re.search(r"Modificado em\s*([0-9/ :]+)", html)
    meses = sorted(set(m.group(0).lower() for m in RE_LINK.finditer(html)))
    print(f"[{nome}] {extra} tamanho={len(html)} links={len(links)} "
          f"titulo={titulo.group(1).strip()[:80] if titulo else None!r} "
          f"modificado={mod.group(1).strip() if mod else None}")
    print(f"[{nome}] ultimos: {meses[-4:]}")
    print(f"[{nome}] 'Basica' no texto: {html.count('Básica')} | "
          f"'human visitor': {'human visitor' in html.lower()} | "
          f"'Access Denied': {'access denied' in html.lower()}")
    corpo = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    corpo = re.sub(r"<[^>]+>", " ", corpo)
    corpo = re.sub(r"\s+", " ", corpo).strip()
    print(f"[{nome}] trecho do texto: {corpo[:400]!r}")


def main():
    try:
        r = requests.get(URL, headers={"User-Agent": UA}, timeout=60)
        cab = {k: v for k, v in r.headers.items()
               if k.lower() in ("server", "content-type", "x-cache", "via", "cf-ray")}
        _resumo("requests", r.text, f"status={r.status_code} final={r.url} cab={cab}")
    except Exception as e:
        print(f"[requests] erro: {e}")

    try:
        with sync_playwright() as p:
            nav = p.chromium.launch()
            ctx = nav.new_context(user_agent=UA, locale="pt-BR")
            page = ctx.new_page()
            resp = page.goto(URL, wait_until="networkidle", timeout=90000)
            page.wait_for_timeout(5000)
            html = page.content()
            _resumo("chromium", html, f"status={resp.status if resp else None} final={page.url}")
            nav.close()
    except Exception as e:
        print(f"[chromium] erro: {e}")


if __name__ == "__main__":
    main()
