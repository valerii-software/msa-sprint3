from locust import HttpUser, between, task
import logging


class CircuitBreakerTestUser(HttpUser):
    """Тестирование Circuit Breaker для логистического сервиса.

    Сценарий:
    1. Отправляем запросы, которые вызывают ошибки (5 подряд -> circuit открывается)
    2. После открытия circuit - ожидаем fallback-ответ (503)
    3. Через 30 секунд circuit закрывается - запросы снова проходят
    """

    wait_time = between(0.5, 1)

    @task(10)
    def send_error_request(self):
        """Запрос, вызывающий ошибку на стороне логистического сервиса."""
        with self.client.get(
            "/logistics/error",
            catch_response=True,
            name="/logistics/ [error]",
        ) as response:
            if response.status_code == 503:
                body = response.text
                if "temporarily unavailable" in body.lower():
                    response.failure("Circuit OPEN: fallback response received")
                    logging.warning(
                        "CIRCUIT BREAKER OPEN: Fallback response returned (503)"
                    )
                else:
                    response.failure("Backend error (503)")
                    logging.info("Backend returned 503 error")
            elif response.status_code == 500:
                response.failure("Backend error (500)")
                logging.info("Backend returned 500 error")
            elif response.status_code == 200:
                response.success()
                logging.info("Request succeeded - circuit is CLOSED")
            else:
                response.failure(f"Unexpected status: {response.status_code}")

    @task(1)
    def send_normal_request(self):
        """Нормальный запрос к логистическому сервису для проверки восстановления."""
        with self.client.get(
            "/logistics/?type=fast",
            catch_response=True,
            name="/logistics/ [normal]",
        ) as response:
            if response.status_code == 200:
                response.success()
                logging.info("Normal request succeeded - circuit is CLOSED")
            elif response.status_code == 503:
                body = response.text
                if "temporarily unavailable" in body.lower():
                    response.failure("Circuit OPEN: fallback on normal request")
                    logging.warning(
                        "CIRCUIT BREAKER OPEN: Even normal requests get fallback"
                    )
                else:
                    response.failure("Service unavailable")
            else:
                response.failure(f"Unexpected status: {response.status_code}")
