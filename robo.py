from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

def extrair_dados_imoveis(url_alvo: str):
    
    # 1. Iniciamos o Playwright (O nosso robô controlador de navegadores)
    with sync_playwright() as p:
        # Lançamos o navegador. headless=False faz ele aparecer na tela!
        navegador = p.chromium.launch(headless=False)
        pagina = navegador.new_page()
        
        # 2. Acessamos a página e aguardamos o carregamento
        print("Acessando a página e enfrentando o Cloudflare...")
        pagina.goto(url_alvo)
        
        # 3. A MÁGICA: O robô vai esperar até 15 segundos para que a classe 
        # "imovel-card" apareça na tela. Isso burla a tela do "Just a moment".
        pagina.wait_for_selector(".imovel-card", timeout=15000)
        
        # 4. Agora que passou a segurança, pegamos o HTML final da página
        html_completo = pagina.content()
        
        # Fechamos o navegador fantasma
        navegador.close()

    # Daqui para baixo, é o nosso código antigo que já funciona perfeitamente!
    sopa = BeautifulSoup(html_completo, 'html.parser')
    imoveis_extraidos = []

    cards_anuncios = sopa.find_all("a", class_="imovel-card")

    def obter_texto(card, tag, classe):
        elemento = card.find(tag, class_=classe)
        return elemento.text.strip() if elemento else None

    for card in cards_anuncios:
        endereco_completo = obter_texto(card, "h2", "ellipse-text")
        
        descricao = obter_texto(card, "h3", "ellipse-text")
        if not descricao:
            continue
            
        if "apartamento" in descricao.lower():
            meu_codigo = "202"
        else:
            meu_codigo = "101" 

        preco = obter_texto(card, "strong", "body-large")

        quartos = vagas = suites = tamanho_m2 = None
        pilulas = card.find_all("div", class_="rounded-pill")
        
        for p in pilulas:
            texto = p.text.strip().lower()
            if "quarto" in texto:
                quartos = p.text.strip()
            elif "vaga" in texto:
                vagas = p.text.strip()
            elif "suíte" in texto or "suite" in texto:
                suites = p.text.strip()
            elif "m²" in texto:
                tamanho_m2 = p.text.strip()

        dados_imovel = {
            "codigo_personalizado": meu_codigo,
            "endereco": endereco_completo,
            "bairro": "Asa Sul", 
            "tamanho_m2": tamanho_m2,
            "preco": preco,
            "quartos": quartos,
            "vagas": vagas,
            "suites": suites,
            "url_anuncio": url_alvo
        }
        
        imoveis_extraidos.append(dados_imovel)

    return imoveis_extraidos