from locust import HttpUser, task, between
import random
import uuid
import time


class ManagerUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.email = "manager@test.com"
        self.password = "password123"

        self.token = None
        self.token_time = None

        self.department_id = None
        self.users = []

        self.login()
        self.load_users()

    def login(self):
        res = self.client.post(
            "/app/api/v1/auth/login",
            data={
                "username": self.email,
                "password": self.password
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        if res.status_code == 200:
            self.token = res.json()["access_token"]
            self.token_time = time.time()
        else:
            print("Login failed:", res.text)

    def ensure_token(self):
        if not self.token or (time.time() - self.token_time > 300):
            self.login()

    def auth_headers(self):
        self.ensure_token()
        return {"Authorization": f"Bearer {self.token}"}

    def load_users(self):
        res = self.client.get(
            "/app/api/v1/manager/get-users",
            headers=self.auth_headers()
        )

        if res.status_code == 200:
            self.users = res.json().get("users", [])

    def get_random_user(self):
        if not self.users:
            return None
        return random.choice(self.users)["user_id"]

    @task(2)
    def get_departments(self):
        self.client.get(
            "/app/api/v1/manager/get-departments",
            headers=self.auth_headers()
        )

    @task(1)
    def create_department(self):
        dept_name = f"{self.email}_{uuid.uuid4().hex[:6]}"

        with self.client.post(
            "/app/api/v1/manager/create-department",
            json={
                "department_name": dept_name,
                "description": "Load test department"
            },
            headers=self.auth_headers(),
            catch_response=True
        ) as res:

            if res.status_code == 200:
                self.department_id = self.get_department_id_by_name(dept_name)
                res.success()
            else:
                res.failure(res.text)

    def get_department_id_by_name(self, name):
        res = self.client.get(
            "/app/api/v1/manager/get-departments",
            headers=self.auth_headers()
        )

        if res.status_code == 200:
            for dept in res.json().get("departments", []):
                if dept["department_name"] == name:
                    return dept["department_id"]
        return None

    @task(1)
    def add_admin(self):
        if not self.department_id:
            return

        user_id = self.get_random_user()
        if not user_id:
            return

        with self.client.post(
            f"/app/api/v1/manager/add-admin?department_id={self.department_id}&user_id={user_id}",
            headers=self.auth_headers(),
            catch_response=True
        ) as res:

            if res.status_code in [200, 409]:
                res.success()
            elif res.status_code == 403:
                res.success()  
            else:
                res.failure(res.text)

    @task(1)
    def delete_department(self):
        if not self.department_id:
            return

        with self.client.delete(
            f"/app/api/v1/manager/delete-department?department_id={self.department_id}",
            headers=self.auth_headers(),
            catch_response=True
        ) as res:

            if res.status_code in [200, 403]:
                res.success()
            else:
                res.failure(res.text)

        self.department_id = None