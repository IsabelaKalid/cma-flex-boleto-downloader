import argparse
import asyncio
import os
import zipfile
from datetime import datetime
from dotenv import load_dotenv
from playwright.async_api import async_playwright

# PT: Carregar variáveis de ambiente do arquivo .env
# EN: Load environment variables from .env file
load_dotenv()

# ==============================================================================
# CONFIGURAÇÃO DE ARGUMENTOS / ARGUMENT CONFIGURATION
# ==============================================================================
parser = argparse.ArgumentParser(
    description="Portal Flex Boleto Auto-Downloader / Automação de Boletos Portal Flex"
)
parser.add_argument(
    "--output-dir",
    default=os.getenv("OUTPUT_FOLDER", "downloads/boletos"),
    help="Diretório de destino dos PDFs / PDF output destination directory",
)
parser.add_argument(
    "--headless",
    action="store_true",
    help="Executar navegador em modo invisível / Run browser in headless mode",
)

args = parser.parse_args()

# PT: Obter credenciais de forma segura via ambiente
# EN: Retrieve credentials securely via environment
PORTAL_URL = os.getenv(
    "PORTAL_FLEX_URL",
    "https://www.portalcobrancaflex.com.br/CMA/MainLogin.aspx",
)
USUARIO = os.getenv("PORTAL_FLEX_USER")
SENHA = os.getenv("PORTAL_FLEX_PASS")

PASTA_DESTINO = args.output_dir
os.makedirs(PASTA_DESTINO, exist_ok=True)


async def process_boletos():
    """PT: Executa a rotina de login, navegação, registro de boletos e download de PDFs.

    EN: Executes login routine, navigation, boleto registration, and PDF
    downloads.
    """
    if not USUARIO or not SENHA:
        print(
            "❌ [ERRO/ERROR] Credenciais não configuradas. Verifique o arquivo .env"
        )
        print("   Credentials not set. Please check your .env file.")
        return

    async with async_playwright() as p:
        # PT: Inicialização do navegador
        # EN: Browser initialization
        browser = await p.chromium.launch(headless=args.headless)
        context = await browser.new_context(accept_downloads=True)
        page = await context.new_page()

        print(f"🔄 Acessando portal / Accessing portal: {PORTAL_URL}")
        await page.goto(PORTAL_URL)

        # ---------- LOGIN ----------
        print("🔑 Efetuando autenticação / Authenticating...")
        await page.fill("#LoginCtrl_UserName", USUARIO)
        await page.fill("#LoginCtrl_Password", SENHA)
        await page.click("#LoginCtrl_LoginButton")
        await page.wait_for_load_state("networkidle")

        # ---------- NAVEGAÇÃO DE MENU / MENU NAVIGATION ----------
        print("📌 Navegando até Emissão de Boletos / Navigating to Boletos...")
        await page.hover("text=Operações")
        await page.click("text=Emissão de boletos")
        await page.wait_for_load_state("networkidle")

        # ---------- PROCESSAMENTO DAS LINHAS / ROW PROCESSING ----------
        print("🔍 Buscando registros de boletos / Querying boleto rows...")
        linhas = await page.query_selector_all("tr[onmouseover*='underline']")
        total_baixados = 0

        for i, linha in enumerate(linhas, start=1):
            texto = await linha.inner_text()

            # PT: Ignora boletos com entradas já confirmadas
            # EN: Skip boletos that are already processed
            if "ENTRADA CONFIRMADA" in texto:
                print(f"⏭️ Linha/Row {i} já processada. Ignorando...")
                continue

            print(f"⚙️ Processando linha/Row {i}...")

            # ---------- POPUP & REGISTRO DO BOLETO ----------
            async with page.expect_popup() as popup_info:
                botao = await linha.query_selector("input[id*='btnBoleto2Via']")
                if botao:
                    await botao.click()
                else:
                    print(
                        f"⚠️ Botão de emissão não localizado na linha {i}. Pulando..."
                    )
                    continue

            boleto_page = await popup_info.value
            await boleto_page.wait_for_load_state("domcontentloaded")

            # PT: Prevenir bloqueio por caixas de diálogo confirm() nativas do navegador
            # EN: Override native window.confirm() dialogs to prevent script freezing
            await boleto_page.evaluate("window.confirm = () => true;")

            btn_registrar = boleto_page.locator("#btnRegistrar")
            await btn_registrar.wait_for(state="attached")
            await btn_registrar.evaluate(
                "el => el.scrollIntoView({block: 'center'})"
            )
            await btn_registrar.evaluate("el => el.click()")

            await boleto_page.wait_for_timeout(3000)

            # ---------- DOWNLOAD DO PDF ----------
            try:
                async with boleto_page.expect_download() as download_info:
                    await boleto_page.locator("#btnPDF").click()

                download = await download_info.value
                nome_original = download.suggested_filename
                caminho_final = os.path.join(PASTA_DESTINO, nome_original)

                await download.save_as(caminho_final)
                print(f"✅ PDF salvo / Saved: {caminho_final}")
                total_baixados += 1

            except Exception as e:
                print(f"❌ Erro ao baixar PDF da linha {i}: {e}")

            # ---------- FECHAMENTO DA JANELA DE POPUP ----------
            await boleto_page.close()
            await page.wait_for_timeout(1000)

        await browser.close()

        # ---------- COMPACTAÇÃO DOS ARQUIVOS (EXTERNA AO LOOP) ----------
        # PT: Zipar a pasta inteira apenas uma vez ao finalizar todas as baixas
        # EN: Compress the entire output folder once after all downloads complete
        if total_baixados > 0:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nomes_zip = os.path.join(
                os.path.dirname(PASTA_DESTINO), f"boletos_{timestamp}.zip"
            )

            with zipfile.ZipFile(nome_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
                for pasta_raiz, _, arquivos in os.walk(PASTA_DESTINO):
                    for arquivo in arquivos:
                        caminho_completo = os.path.join(pasta_raiz, arquivo)
                        nome_no_zip = os.path.relpath(
                            caminho_completo, PASTA_DESTINO
                        )
                        zipf.write(caminho_completo, nome_no_zip)

            print(
                f"📦 Arquivo ZIP gerado com sucesso / ZIP generated successfully: {nome_zip}"
            )
        else:
            print("ℹ️ Nenhum novo boleto foi baixado para compactação.")

        print("🏁 Processo finalizado / Process completed.")


if __name__ == "__main__":
    asyncio.run(process_boletos())