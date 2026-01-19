# -*- coding: utf-8 -*-

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

import tempfile
import time
import re
import os
import shutil
import logging

_logger = logging.getLogger(__name__)


def get_truper_stock(url, user, password, codigo):
    """
    FUNCIÓN PURA
    - No importa Odoo
    - No usa ORM
    - Retorna float
    """

    profile_dir = tempfile.mkdtemp(prefix="chrome_profile_")
    driver = None

    try:
        options = Options()

        # 🔴 IMPORTANTE PARA SERVICIOS WINDOWS
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--remote-allow-origins=*")
        options.add_argument(f"--user-data-dir={profile_dir}")

        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

        driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )

        wait = WebDriverWait(driver, 30)

        # LOGIN
        driver.get(url)
        wait.until(EC.presence_of_element_located((By.NAME, "user"))).send_keys(user)
        wait.until(EC.presence_of_element_located((By.NAME, "pwd"))).send_keys(password)
        wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "btn-login-index"))).click()

        # NAVEGACIÓN
        wait.until(EC.element_to_be_clickable((By.ID, "navbarDropdownMenuLink_Ped"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@onclick='pedido()']"))).click()

        time.sleep(3)

        # BUSCAR consbus (iframe-safe)
        driver.switch_to.default_content()
        search_input = None
        for frame in driver.find_elements(By.TAG_NAME, "iframe"):
            try:
                driver.switch_to.frame(frame)
                search_input = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.NAME, "consbus"))
                )
                break
            except Exception:
                driver.switch_to.default_content()

        if not search_input:
            raise Exception("No se encontró el campo consbus")

        search_input.clear()
        search_input.send_keys(str(codigo))
        driver.find_element(By.ID, "btn_ir").click()

        time.sleep(3)

        xpath_stock = (
            f"//tr[td//strong[contains(text(), '{codigo}')]]"
            "//td[contains(@class, 'rightPadding15')]//b"
        )

        stock_el = wait.until(EC.visibility_of_element_located((By.XPATH, xpath_stock)))
        raw = stock_el.text.strip()

        clean = re.sub(r"[^\d]", "", raw)
        return float(clean) if clean else 0.0

    finally:
        try:
            if driver:
                driver.quit()
        except Exception:
            pass

        try:
            shutil.rmtree(profile_dir, ignore_errors=True)
        except Exception:
            pass
