from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from rag_engine import ResumeRAG


class LinkedInBot:

    def __init__(self, email, password):

        self.email = email
        self.password = password

        # RAG engine using your resume
        self.rag = ResumeRAG("sutrave_maneesh_resume.pdf")

        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install())
        )

    # ---------------- LOGIN ---------------- #

    def login(self):

        self.driver.get("https://www.linkedin.com/login")

        wait = WebDriverWait(self.driver, 10)

        email_field = wait.until(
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

    # ---------------- APPLY TO JOBS ---------------- #

    def apply_jobs(self):

        jobs = self.driver.find_elements(By.CLASS_NAME, "job-card-container")

        print("Total jobs found:", len(jobs))

        for index, job in enumerate(jobs[:10]):

            try:

                print("Opening job", index + 1)

                self.driver.execute_script("arguments[0].click();", job)

                time.sleep(3)

                apply_buttons = self.driver.find_elements(By.CLASS_NAME, "jobs-apply-button")

                if len(apply_buttons) == 0:
                    print("No Easy Apply")
                    continue

                apply_buttons[0].click()

                print("Easy Apply opened")

                time.sleep(3)

                self.handle_application()

                time.sleep(3)

            except Exception as e:

                print("Error applying:", e)

    # ---------------- ANSWER QUESTIONS USING RAG ---------------- #

    def answer_questions(self):

        labels = self.driver.find_elements(By.TAG_NAME, "label")

        for label in labels:

            question = label.text.strip()

            if question == "":
                continue

            try:
                input_box = label.find_element(By.XPATH, "./following::input[1]")
            except:
                continue

            if input_box.get_attribute("value") != "":
                continue

            try:

                # send question to RAG
                ai_answer = self.rag.answer(question)

                input_box.send_keys(ai_answer)

                print("Question:", question)
                print("AI Answer:", ai_answer)

            except Exception as e:

                print("AI failed, fallback answer")

                input_box.send_keys("1")

    # ---------------- HANDLE EASY APPLY ---------------- #

    def handle_application(self):

        while True:

            time.sleep(2)

            self.answer_questions()

            try:

                next_button = self.driver.find_element(
                    By.XPATH, "//button//span[text()='Next']"
                )

                next_button.click()

                print("Next clicked")

                time.sleep(2)
                continue

            except:
                pass

            try:

                review_button = self.driver.find_element(
                    By.XPATH, "//button//span[text()='Review']"
                )

                review_button.click()

                print("Review clicked")

                time.sleep(2)
                continue

            except:
                pass

            try:

                submit_button = self.driver.find_element(
                    By.XPATH, "//button//span[text()='Submit application']"
                )

                submit_button.click()

                print("Application Submitted ✅")

                time.sleep(3)

                self.close_application()

                break

            except:
                pass

    # ---------------- CLOSE APPLICATION POPUP ---------------- #

    def close_application(self):

        try:

            close_button = self.driver.find_element(
                By.XPATH, "//button[@aria-label='Dismiss']"
            )

            close_button.click()

            time.sleep(2)

        except:
            pass