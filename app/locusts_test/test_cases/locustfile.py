from locust import HttpUser, task, between
import random

class AuthUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        user_id = random.randint(0, 49)
        self.email = f"test{user_id}@example.com"
        self.password = "password123"

        self.token = None
        self.login()

    def login(self):
        response = self.client.post(
            "/app/api/v1/auth/login",
            data={
                "username": self.email,
                "password": self.password
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded"
            }
        )

        if response.status_code == 200:
            self.token = response.json().get("access_token")
        else:
            print("Login failed:", response.text)

    @task(3)
    def get_me(self):
        if not self.token:
            self.login()
            return

        self.client.get(
            "/app/api/v1/auth/me",
            headers={
                "Authorization": f"Bearer {self.token}"
            }
        )

    @task(1)
    def relogin(self):
        self.login()