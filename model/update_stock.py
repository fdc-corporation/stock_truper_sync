# -*- coding: utf-8 -*-
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re
import time
from webdriver_manager.chrome import ChromeDriverManager

CHROMEDRIVER_PATH = r"C:\Users\Usuario\OneDrive\Documentos\chromedriver_win32\chromedriver.exe"

def get_truper_stock(url, user, password, codigo) -> float:
    options = webdriver.ChromeOptions()
    # 🔒 Invisible
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-features=VizDisplayCompositor")

    # 🚫 Evita ventanas y avisos de Google
    options.add_argument("--disable-infobars")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")

    # 🕵️ Oculta automatización
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # 📴 Extra estabilidad
    options.add_argument("--remote-debugging-port=0")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")

    driver  = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

    wait = WebDriverWait(driver, 30)

    try:
        driver.get(url)
        wait.until(EC.presence_of_element_located((By.NAME, "user"))).send_keys(user)
        wait.until(EC.presence_of_element_located((By.NAME, "pwd"))).send_keys(password)
        wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "btn-login-index"))).click()

        wait.until(EC.element_to_be_clickable((By.ID, "navbarDropdownMenuLink_Ped"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@onclick='pedido()']"))).click()
        time.sleep(1)

        driver.switch_to.default_content()
        consbus = None
        for frame in driver.find_elements(By.TAG_NAME, "iframe"):
            driver.switch_to.default_content()
            try:
                driver.switch_to.frame(frame)
                consbus = WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.NAME, "consbus"))
                )
                break
            except Exception:
                pass

        if consbus is None:
            raise Exception("No se encontró 'consbus' en ningún iframe.")

        consbus.clear()
        consbus.send_keys(str(codigo))
        WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "btn_ir"))).click()
        time.sleep(1)

        xpath_stock = (
            f"//tr[td//strong[contains(normalize-space(), '{codigo}')]]"
            "//td[contains(@class, 'rightPadding15')]//b"
        )
        raw = WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((By.XPATH, xpath_stock))
        ).text.strip()

        digits = re.sub(r"[^\d]", "", raw)
        return float(digits) if digits else 0.0

    finally:
        driver.quit()
