import time
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
def scroll_to_middle(driver):
    """Função para scrollar até o meio da página.
    
    Args:
        driver: Instância do Selenium WebDriver.
    """
    # Obter a altura total da página
    total_height = driver.execute_script("return document.body.scrollHeight")
    
    # Calcular a posição do meio da página
    middle_position = total_height // 2
    
    # Scrollar até o meio
    driver.execute_script(f"window.scrollTo(0, {middle_position});")


# Configurando o driver (Chrome, neste caso)
driver = webdriver.Chrome()
driver.maximize_window()
# Abrindo o Google
driver.get("https://pedido.anota.ai/loja/coliseu-hamburgueria-artesanal?f=msa")
time.sleep(2)
# Encontrando o campo de busca e digitando uma consulta
hamburguer_Apolo  = driver.find_element( By.XPATH,"/html/body/div/main/section/div[4]/div[1]/div/div[2]/div[4]/div")
hamburguer_Apolo.click()
time.sleep(1)
driver.find_element( By.XPATH,"/html/body/div/main/section/footer/div/button").click()
time.sleep(1)
driver.find_element( By.XPATH,"/html/body/div/main/div[1]/div/div/div/div[4]/button[1]").click()
time.sleep(3)
scroll_to_middle(driver)
driver.find_element( By.XPATH,"//*[@id='app']/main/section/div[5]/div[4]/div/div[2]/div[3]/div").click()
time.sleep(1)
driver.find_element( By.XPATH,"/html/body/div/main/section/footer/div/button").click()
time.sleep(1)
driver.find_element( By.XPATH,"/html/body/div/main/div[1]/div/div/div/div[4]/button[2]").click()
time.sleep(1)
driver.find_element( By.XPATH,"//html/body/div/main/section/footer/div/button").click()
time.sleep(1)
telefone = driver.find_element(By.XPATH,"/html/body/div/main/section/div[2]/form/div[1]/input")
telefone.send_keys("81999976953")
telefone.send_keys(Keys.RETURN)
time.sleep(2)
driver.find_element( By.XPATH,"/html/body/div/main/section/div[2]/form/button").click()
time.sleep(1)
driver.find_element( By.XPATH,"/html/body/div/main/div[6]/div/div/div/div[2]/button[2]").click()
driver.find_element( By.XPATH,"/html/body/div/main/section/div[2]/div[2]/div[1]/div[2]/div[2]/div/div[1]/div/div[2]/div[2]/div[2]/div").click()
time.sleep(1)
driver.find_element( By.XPATH,"/html/body/div/main/section/div[2]/div[2]/div[2]/div[2]/div[2]/div/div[1]/div[2]/div/div/div[2]/div").click()
time.sleep(2)
driver.find_element( By.XPATH,"/html/body/div/main/section/div[2]/footer/div/button").click()
# Esperando um momento para visualizar os resultados (opcional)
time.sleep(15)

# Fechando o navegador
driver.quit()

