from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

EDGEDRIVER_PATH = r"C:\\Users\\tbhas\\Downloads\\edgedriver_win64\\msedgedriver.exe"

options = webdriver.EdgeOptions()
options.add_argument("--start-maximized")

driver = webdriver.Edge(service=Service(EDGEDRIVER_PATH), options=options)


def scrape_jobs():
    jobs_data = []

    try:
        # Step 1: Load the search page
        driver.get("http://job.nvoids.com/search_sph.jsp")
        time.sleep(1)

        # Step 2: Fill and submit the search form
        driver.find_element(By.NAME, "search_val").send_keys("gen ai")
        hotlist_dropdown = driver.find_element(By.NAME, "hotlist")
        hotlist_dropdown.find_element(By.CSS_SELECTOR, "option[value='1']").click()
        driver.find_element(By.XPATH, "//input[@type='submit']").click()
        time.sleep(2)

        # Step 3: Collect top 5 job links
        links = driver.find_elements(By.CSS_SELECTOR, "td > a")
        jobs = []
        for link in links[:5]:
            title = link.text.strip()
            href = link.get_attribute("href")
            if href:
                jobs.append((title, href))

        # Step 4: Scrape job details and save into dictionary
        for title, href in jobs:
            driver.get(href)
            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, "reply_text"))
                )
                job_elem = driver.find_element(By.ID, "reply_text")
                job_text = job_elem.get_attribute("value").strip()

                # Extract job_id from URL
                job_id = href.split("id=")[1].split("&")[0] if "id=" in href else "unknown"

                jobs_data.append({
                    "job_id": job_id,
                    "title": title,
                    "url": href,
                    "description": job_text,
                })

                print(f"✅ Saved: {title} | Job ID: {job_id}")

            except Exception as e:
                print(f"❌ Failed to extract job: {title} → {e}")

    finally:
        driver.quit()
        print("🚪 Browser closed")
        return jobs_data

if __name__ == "__main__":
    jobs_data=scrape_jobs()


