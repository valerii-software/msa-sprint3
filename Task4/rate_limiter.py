from locust import HttpUser, between, task, events
import logging


class WebAppUser(HttpUser):
    """Имитация пользователя веб-приложения.
    Лимит: 50 запросов в секунду с одного IP.
    """

    wait_time = between(0.01, 0.05)
    weight = 5

    @task
    def web_request(self):
        with self.client.get(
            "/api/web/",
            headers={"Client-Type": "web"},
            catch_response=True,
        ) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 429:
                response.failure("Rate limited (429)")
                logging.info("WEB rate limit triggered: 429 Too Many Requests")
            else:
                response.failure(f"Unexpected status: {response.status_code}")


class MobileAppUser(HttpUser):
    """Имитация пользователя мобильного приложения.
    Лимит: 30 запросов в секунду с одного IP.
    """

    wait_time = between(0.01, 0.05)
    weight = 5

    @task
    def mobile_request(self):
        with self.client.get(
            "/api/mobile/",
            headers={"Client-Type": "mobile"},
            catch_response=True,
        ) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 429:
                response.failure("Rate limited (429)")
                logging.info("MOBILE rate limit triggered: 429 Too Many Requests")
            else:
                response.failure(f"Unexpected status: {response.status_code}")
