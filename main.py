import time
import re
import logging
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

# --- CONFIGURAÇÃO DOS LOGS ---
logging.basicConfig(
    filename='registro_acoes.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)
# -----------------------------

def valida_nome(nome):
    """Valida se o nome contém APENAS letras e tem no mínimo 3 caracteres."""
    padrao = r'^[a-zA-ZÀ-ÿ\s]{3,}$'
    return bool(re.match(padrao, nome))

def valida_url(url):
    """Verifica se a URL tem um formato básico válido."""
    try:
        resultado = urlparse(url)
        return all([resultado.scheme, resultado.netloc])
    except ValueError:
        return False

def interagir_outra_pagina(driver, valor_antigo, valor_novo, url_form):
    logging.info("Iniciando registro da alteração no Google Forms...")
    print(">>> Iniciando registro no Google Forms...")
    try:
        driver.execute_script("window.open('');")
        driver.switch_to.window(driver.window_handles[1])
        driver.get(url_form)
        
        campos = WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "input[type='text']"))
        )
        
        if len(campos) >= 2:
            campos[0].send_keys(valor_antigo)
            campos[1].send_keys(valor_novo)
            logging.info(f"Dados inseridos no formulário: Antigo={valor_antigo}, Novo={valor_novo}")
        else:
            logging.error("Campos insuficientes no Google Forms.")
            return
        
        botao_enviar = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//div[@role='button'][.//span[contains(text(), 'Enviar') or contains(text(), 'Submit')]]"))
        )
        botao_enviar.click()
        time.sleep(3)
        logging.info("Registro no Google Forms concluído com sucesso!")
        print(">>> Interação e registro concluídos com sucesso!")
        
    except Exception as e:
        logging.error(f"Falha ao interagir com Forms: {e}")
        print(f"[ERRO] Falha ao tentar interagir com o Google Forms. Detalhes: {e}")
    finally:
        if len(driver.window_handles) > 1:
            driver.close()
            driver.switch_to.window(driver.window_handles[0])

def iniciar_monitoramento():
    print("="*40)
    print("ASSISTENTE DE LANCES WEB")
    print("="*40)
    logging.info("--- SISTEMA INICIADO ---")

    while True:
        usuario = input("Digite seu nome (apenas letras, min. 3 caracteres): ").strip()
        if valida_nome(usuario):
            logging.info(f"Usuário autenticado: {usuario}")
            print(f"Bem-vindo, {usuario}!")
            break
        logging.warning(f"Tentativa de nome inválido: {usuario}")
        print("Erro: Nome inválido. Tente novamente.")

    while True:
        url_alvo = input("\nInsira a URL do produto que deseja monitorar: ").strip()
        if valida_url(url_alvo):
            logging.info(f"URL de monitoramento definida: {url_alvo}")
            break
        logging.warning(f"Tentativa de URL de produto inválida: {url_alvo}")
        print("Erro: URL inválida. Inclua http:// ou https://.")

    xpath_alvo = input("\nInsira o XPath do campo de preço na página: ").strip()
    logging.info(f"XPath definido pelo usuário: {xpath_alvo}")
    
    while True:
        url_form = input("\nInsira a URL do seu Google Forms (Deve ser público): ").strip()
        if valida_url(url_form):
            logging.info(f"URL do Forms definida: {url_form}")
            break
        logging.warning(f"Tentativa de URL de Forms inválida: {url_form}")
        print("Erro: URL inválida. Inclua http:// ou https://.")

    tempo_espera = 10 
    print("\nIniciando o navegador...")
    
    options = webdriver.ChromeOptions()
    options.add_argument('--disable-gpu')
    
    try:
        servico = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=servico, options=options)
        driver.set_page_load_timeout(30)
        
        logging.info(f"Navegador aberto. Acessando {url_alvo}...")
        driver.get(url_alvo)
        valor_atual = None

        while True:
            try:
                elemento = WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.XPATH, xpath_alvo))
                )
                texto_coletado = elemento.text.strip()
                
                if valor_atual is None:
                    valor_atual = texto_coletado
                    logging.info(f"Valor inicial identificado: {valor_atual}")
                    print(f"Valor inicial identificado: {valor_atual}")
                    print("Monitorando alterações... (Pressione Ctrl+C para parar)")
                
                elif texto_coletado != valor_atual:
                    logging.info(f"Alteração detectada! Antigo: {valor_atual} | Novo: {texto_coletado}")
                    print(f"\n[ALERTA] Alteração identificada!")
                    print(f"Valor Antigo: {valor_atual} | Valor Novo: {texto_coletado}")
                    
                    interagir_outra_pagina(driver, valor_atual, texto_coletado, url_form)
                    valor_atual = texto_coletado
                    print("\nRetomando monitoramento...")

            except TimeoutException:
                logging.warning("Tempo de espera excedido buscando o elemento.")
            except NoSuchElementException:
                logging.warning("Elemento não encontrado com o XPath fornecido.")
            
            time.sleep(tempo_espera)

    except KeyboardInterrupt:
        logging.info("Monitoramento encerrado manualmente pelo usuário.")
        print("\nMonitoramento encerrado pelo usuário.")
    except Exception as e:
        logging.critical(f"Erro crítico no sistema: {e}")
    finally:
        logging.info("--- SISTEMA ENCERRADO ---")
        try:
            driver.quit()
        except:
            pass

if __name__ == "__main__":
    iniciar_monitoramento()