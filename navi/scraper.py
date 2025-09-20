import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Output file
OUTPUT_JSON = "navi_pdf_links_flat.json"

# Setup Chrome options
chrome_options = Options()
# chrome_options.add_argument("--headless=new")
chrome_options.add_argument("--disable-popup-blocking")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

# Start driver
driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 15)

# Open target page
driver.get("https://navi.com/insurance/downloads/insurance-documents-24")

# Wait for tab buttons to appear
tab_buttons = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'button[role="tab"]')))

# Final flat JSON list
final_data = []

for tab_button in tab_buttons:
    tab_name = tab_button.text.strip().replace("Download", "").lower()
    print(f"\n📁 Tab: {tab_name}")
    driver.execute_script("arguments[0].click();", tab_button)
    time.sleep(1.5)

    # Find accordions
    accordions = driver.find_elements(By.CSS_SELECTOR, 'div.MuiAccordionSummary-root')
    for accordion in accordions:
        try:
            sub_type = accordion.text.strip().lower()
            print(f"   📌 Accordion: {sub_type}")
            driver.execute_script("arguments[0].click();", accordion)
            time.sleep(1)
        except:
            continue

        # Get PDF blocks inside the expanded accordion
        pdf_blocks = driver.find_elements(By.CSS_SELECTOR, 'div.MuiAccordionDetails-root ul div.MuiBox-root.css-o8l87j')
        for block in pdf_blocks:
            try:
                # Extract title
                name_elem = block.find_element(By.CSS_SELECTOR, 'div.MuiGrid-root')
                title = name_elem.text.strip()

                if not title.lower().endswith(".pdf"):
                    continue

                # Click the "Download" button
                current_tabs = driver.window_handles
                download_button = block.find_element(By.XPATH, './/span[text()="Download"]')
                driver.execute_script("arguments[0].click();", download_button)
                time.sleep(2)

                # Find new tab and capture URL
                new_tabs = driver.window_handles
                new_tab = [t for t in new_tabs if t not in current_tabs]
                if not new_tab:
                    print(f"⚠️ No new tab opened for {title}")
                    continue

                driver.switch_to.window(new_tab[0])
                time.sleep(1)
                pdf_link = driver.current_url

                # Add entry
                final_data.append({
                    "company_name": "navi",
                    "type": "health",
                    "sub_type": sub_type,
                    "title": title,
                    "pdf_link": pdf_link
                })

                print(f"      ✅ {title} → {pdf_link}")

                # Close tab and switch back
                driver.close()
                driver.switch_to.window(current_tabs[0])
                time.sleep(0.5)

            except Exception as e:
                print(f"❌ Error: {e}")
                continue

# Save flat JSON
with open(OUTPUT_JSON, "w") as f:
    json.dump(final_data, f, indent=2)

print("\n✅ Done. PDF links saved.")
driver.quit()
