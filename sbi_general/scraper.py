from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time, json

# Setup
options = webdriver.ChromeOptions()
# options.add_argument("--start-maximized")
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

driver.get("https://www.sbigeneral.in/downloads")

# Wait for initial tab load
wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".nav-tabs .nav-link")))
time.sleep(20)
results = []

# Number of tabs — update this if needed
TAB_COUNT = 4

for i in range(TAB_COUNT):
    try:
        # Re-fetch tabs every time to avoid stale element
        top_tabs = driver.find_elements(By.CSS_SELECTOR, ".nav-tabs .nav-link")
        top_tab = top_tabs[i]
        type_name = top_tab.text.strip()

        driver.execute_script("arguments[0].scrollIntoView(true);", top_tab)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", top_tab)
        print(f"[CLICK] Top Tab {i+1}: {type_name}")
        time.sleep(2)

        # Now extract accordion panels inside the current tab
        accordions = driver.find_elements(By.CSS_SELECTOR, ".MuiAccordionSummary-root")
        for j, acc in enumerate(accordions):
            try:
                title = acc.text.strip()
                driver.execute_script("arguments[0].scrollIntoView(true);", acc)
                driver.execute_script("arguments[0].click();", acc)
                print(f"    [CLICK] Accordion {j+1}: {title}")
                time.sleep(1)

                # Find PDF link
                pdf_elem = driver.find_element(By.CSS_SELECTOR, ".MuiCollapse-root .download-pdf a")
                pdf_link = pdf_elem.get_attribute("href")
                print(f"        [PDF LINK] {pdf_link}")

                results.append({
                    "type": type_name,
                    "title": title,
                    "pdf_link": pdf_link
                })

            except Exception as acc_error:
                print(f"    [SKIP] Accordion {j+1} failed: {acc_error}")
                continue

    except Exception as tab_error:
        print(f"[ERROR] Top Tab {i+1}: {tab_error}")
        continue

driver.quit()

# Save result
with open("sbi_general_pdfs.json", "w") as f:
    json.dump(results, f, indent=2)

print("\n✅ Done. Extracted PDF links saved to sbi_general_pdfs.json")
