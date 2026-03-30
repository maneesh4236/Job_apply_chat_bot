from bot.linkedin_bot import LinkedInBot
import config

bot = LinkedInBot(
    config.LINKEDIN_EMAIL,
    config.LINKEDIN_PASSWORD
)

bot.login()

bot.search_jobs("Java Developer", "Bangalore")

bot.apply_jobs()

input("Press Enter to close...")