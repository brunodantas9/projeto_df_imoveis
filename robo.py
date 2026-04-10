from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
import random

FRASES_CLOUDFLARE = [
    "Just a moment",
    "Executando verificação de segurança",
    "cf-browser-verification",
    "Confirme que é humano",
    "checking your browser",
]

def esta_bloqueado(conteudo: str) -> bool:
    return any(frase.lower() in conteudo.lower() for frase in FRASES_CLOUDFLARE)

def detectar_operacao(url: str) -> str:
    if "/aluguel/" in url.lower():
        return "aluguel"
    elif "/venda/" in url.lower():
        return "venda"
    return "desconhecido"

def detectar_tipo(url: str, descricao: str) -> str:
    if "apartamento" in url.lower() or "apartamento" in descricao.lower():
        return "apt"
    return "casa"

def extrair_bairro_do_endereco(endereco: str) -> str:
    if not endereco:
        return "Desconhecido"
    partes = [p.strip() for p in endereco.split(",")]
    if len(partes) >= 2:
        return partes[1].title()
    return "Desconhecido"

def extrair_dados_imoveis(url_alvo: str, max_paginas: int = 300, pagina_inicial: int = 1):
    operacao = detectar_operacao(url_alvo)
    print(f"[Operação detectada] {operacao}")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        context = browser.contexts[0]
        page = context.pages[0]

        for num_pag in range(pagina_inicial, max_paginas + 1):
            separador = "&" if "?" in url_alvo else "?"
            url_paginada = f"{url_alvo}{separador}pagina={num_pag}"

            sucesso_pagina = False
            for tentativa in range(3):
                try:
                    print(f"\n[Auto] Tentando Página {num_pag} (Tentativa {tentativa+1})")
                    page.goto(url_paginada, wait_until="domcontentloaded", timeout=60000)
                    time.sleep(random.uniform(4, 7))

                    if esta_bloqueado(page.content()):
                        print("[!] Cloudflare detectado. RESOLVA O CAPTCHA NO BROWSER...")
                        for i in range(120):
                            time.sleep(1)
                            if not esta_bloqueado(page.content()):
                                print("[✓] Liberado!")
                                break
                            if i % 15 == 0 and i > 0:
                                print(f"[...] Aguardando há {i}s...")
                        else:
                            break

                    page.wait_for_selector(".imovel-card", timeout=30000)
                    sucesso_pagina = True
                    break
                except Exception as e:
                    print(f"[!] Erro: {e}")
                    time.sleep(5)

            if not sucesso_pagina:
                print(f"[Fim] Encerrando na página {num_pag}.")
                break

            html_completo = page.content()
            sopa = BeautifulSoup(html_completo, 'html.parser')
            cards_anuncios = sopa.find_all("a", class_="imovel-card")

            if not cards_anuncios:
                print("[Fim] Última página atingida.")
                break

            def obter_texto(card, tag, classe):
                elemento = card.find(tag, class_=classe)
                return elemento.text.strip() if elemento else None

            imoveis_da_pagina = []
            for card in cards_anuncios:
                endereco_completo = obter_texto(card, "h2", "ellipse-text")
                descricao = obter_texto(card, "h3", "ellipse-text")
                if not descricao:
                    continue

                bairro = extrair_bairro_do_endereco(endereco_completo)
                tipo = detectar_tipo(url_alvo, descricao)
                preco = obter_texto(card, "strong", "body-large")

                nome_imobiliaria = None
                anunciante = card.find("div", class_="imovel-anunciante")
                if anunciante:
                    img = anunciante.find("img")
                    if img:
                        nome_imobiliaria = img.get("alt", "").strip() or None

                quartos = vagas = suites = tamanho_m2 = None
                pilulas = card.find_all("div", class_="rounded-pill")
                for p in pilulas:
                    texto = p.text.strip().lower()
                    if "quarto" in texto: quartos = p.text.strip()
                    elif "vaga" in texto: vagas = p.text.strip()
                    elif "suíte" in texto or "suite" in texto: suites = p.text.strip()
                    elif "m²" in texto: tamanho_m2 = p.text.strip()

                link_parcial = card.get("href")
                url_unica = f"https://www.dfimoveis.com.br{link_parcial}" if link_parcial else url_alvo

                imoveis_da_pagina.append({
                    "tipo": tipo,
                    "operacao": operacao,
                    "endereco": endereco_completo,
                    "bairro": bairro,
                    "tamanho_m2": tamanho_m2,
                    "preco": preco,
                    "quartos": quartos,
                    "vagas": vagas,
                    "suites": suites,
                    "url_anuncio": url_unica,
                    "nome_imobiliaria": nome_imobiliaria
                })

            print(f"[Progresso] {len(imoveis_da_pagina)} imóveis lidos. Enviando para o banco...")
            yield imoveis_da_pagina

        page.close()