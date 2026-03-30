from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time
import os
import random
import pandas as pd

from rag.rag_engine import ResumeRAG


class LinkedInBot:

    def __init__(self, email, password):

        self.email = email
        self.password = password

        self.rag = ResumeRAG("rag_bot.pdf")

        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install())
        )

        self.wait = WebDriverWait(self.driver, 10)

        # ✅ Track results
        self.results = []

    # ---------------- LOGIN ---------------- #

    def login(self):

        self.driver.get("https://www.linkedin.com/login")

        email_field = self.wait.until(
            EC.presence_of_element_located((By.ID, "username"))
        )

        password_field = self.driver.find_element(By.ID, "password")

        email_field.send_keys(self.email)
        password_field.send_keys(self.password)

        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()

        time.sleep(5)

    # ---------------- SEARCH JOBS ---------------- #

    def search_jobs(self, keyword, location):

        url = f"https://www.linkedin.com/jobs/search/?keywords={keyword}&location={location}&f_AL=true"

        self.driver.get(url)

        time.sleep(5)

    # ---------------- GET COMPANY NAME ---------------- #

    def get_company_name(self):

        try:
            company = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".jobs-unified-top-card__company-name a")
                )
            ).text.strip()
            return company
        except:
            try:
                company = self.driver.find_element(
                    By.CSS_SELECTOR, ".jobs-unified-top-card__company-name"
                ).text.strip()
                return company
            except:
                return "Unknown Company"

    # ---------------- APPLY JOBS ---------------- #

    def apply_jobs(self):

        jobs = self.wait.until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "job-card-container"))
        )

        print("Total jobs found:", len(jobs))

        for index in range(min(len(jobs), 10)):

            try:
                jobs = self.driver.find_elements(By.CLASS_NAME, "job-card-container")
                job = jobs[index]

                print(f"\n🔎 Opening job {index + 1}")

                self.driver.execute_script("arguments[0].click();", job)
                time.sleep(random.randint(2, 5))

                company_name = self.get_company_name()
                print("🏢 Company:", company_name)

                apply_buttons = self.driver.find_elements(By.CLASS_NAME, "jobs-apply-button")

                if len(apply_buttons) == 0:
                    print(f"[{index+1}] {company_name} → No Easy Apply ❌")

                    self.results.append({
                        "company": company_name,
                        "status": "SKIPPED"
                    })
                    continue

                self.driver.execute_script("arguments[0].click();", apply_buttons[0])
                print("🟢 Easy Apply opened")

                time.sleep(random.randint(2, 4))

                success = self.handle_application(company_name)

                if success:
                    print(f"[{index+1}] {company_name} → SUCCESS ✅")
                    self.results.append({
                        "company": company_name,
                        "status": "SUCCESS"
                    })
                else:
                    print(f"[{index+1}] {company_name} → FAILED ❌")
                    self.results.append({
                        "company": company_name,
                        "status": "FAILED"
                    })

                time.sleep(random.randint(2, 5))

            except Exception as e:
                print(f"[{index+1}] ERROR → FAILED ❌", e)

                self.results.append({
                    "company": company_name,
                    "status": "ERROR"
                })

        # ✅ Save results
        pd.DataFrame(self.results).to_csv("applications.csv", index=False)
        print("📁 Results saved to applications.csv")

    # ---------------- ANSWER QUESTIONS ---------------- #

    def answer_questions(self, company):

        labels = self.driver.find_elements(By.XPATH, "//label | //span")

        for label in labels:

            question = label.text.strip()

            if not question or len(question) < 3:
                continue

            try:
                input_box = label.find_element(By.XPATH, "./following::input[1]")
            except:
                continue

            if input_box.get_attribute("value"):
                continue

            try:

                # 📄 Resume Upload
                if "upload" in question.lower() or "resume" in question.lower():
                    file_path = os.path.abspath("sutrave_maneesh_resume.pdf")
                    input_box.send_keys(file_path)
                    print("📄 Resume uploaded")
                    continue

                # 🤖 Get AI Answer
                ai_answer = self.rag.answer(question)

                # 🚨 SAFETY VALIDATION (Fix wrong years issue)
                if "year" in ai_answer.lower():
                    try:
                        num = int("".join(filter(str.isdigit, ai_answer)))
                        if num > 5:
                            print("⚠️ Invalid experience detected → corrected")
                            ai_answer = "2 years"
                    except:
                        pass

                input_box.send_keys(ai_answer)

                print(f"\n[{company}] ❓ {question}")
                print(f"[{company}] 🤖 {ai_answer}")

            except Exception as e:

                fallback = self.fallback_answer(question)
                input_box.send_keys(fallback)

                print(f"[{company}] ⚠️ Fallback used:", fallback)

    # ---------------- FALLBACK ---------------- #

    def fallback_answer(self, question):

        q = question.lower()

        if "location" in q:
            return "Bangalore"

        if "experience in" in q:
            return "No"

        if "experience" in q:
            return "2 years"

        if "salary" in q or "ctc" in q:
            return "8 LPA"

        if "notice" in q:
            return "Immediate"

        if "authorized" in q:
            return "Yes"

        return "Yes"

    # ---------------- HANDLE APPLICATION ---------------- #

    def handle_application(self, company):

        while True:

            time.sleep(random.randint(2, 4))

            self.answer_questions(company)

            try:
                next_button = self.driver.find_element(
                    By.XPATH, "//button//span[text()='Next']"
                )

                self.driver.execute_script("arguments[0].click();", next_button)

                print("➡️ Next clicked")
                continue

            except:
                pass

            try:
                review_button = self.driver.find_element(
                    By.XPATH, "//button//span[text()='Review']"
                )

                self.driver.execute_script("arguments[0].click();", review_button)

                print("📝 Review clicked")
                continue

            except:
                pass

            try:
                # 🧠 HUMAN CHECK
                input(f"\n⚠️ Review answers for {company} → Press Enter to Submit")

                submit_button = self.driver.find_element(
                    By.XPATH, "//button//span[text()='Submit application']"
                )

                self.driver.execute_script("arguments[0].click();", submit_button)

                print("✅ Application Submitted")

                time.sleep(3)

                self.close_application()
                return True

            except:
                pass

            return False

    # ---------------- CLOSE POPUP ---------------- #

    def close_application(self):

        try:
            close_button = self.driver.find_element(
                By.XPATH, "//button[@aria-label='Dismiss']"
            )

            self.driver.execute_script("arguments[0].click();", close_button)

            time.sleep(2)

        except:
            pass