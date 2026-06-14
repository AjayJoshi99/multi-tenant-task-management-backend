from locust import HttpUser, task, between
import random
import time


class DepartmentAdminUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.email = "dept_manager@test.com"
        self.password = "password123"

        self.token = None
        self.token_time = None

        self.department_id = None
        self.users = []

        self.login()
        self.load_users()
        self.load_department()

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

    def ensure_token(self):
        if not self.token or time.time() - self.token_time > 300:
            self.login()

    def headers(self):
        self.ensure_token()
        return {"Authorization": f"Bearer {self.token}"}

    def load_users(self):
        res = self.client.get(
            "/app/api/v1/manager/get-users",
            headers=self.headers()
        )
        if res.status_code == 200:
            self.users = res.json().get("users", [])

    def load_department(self):
        res = self.client.get(
            "/app/api/v1/manager/get-departments",
            headers=self.headers()
        )
        if res.status_code == 200:
            depts = res.json().get("departments", [])
            if depts:
                self.department_id = depts[0]["department_id"]

    def random_user_ids(self, n=2):
        return [random.choice(self.users)["user_id"] for _ in range(n)]

    @task(2)
    def add_users(self):
        if not self.department_id or not self.users:
            return

        payload = {
            "user_ids": self.random_user_ids()
        }

        with self.client.post(
            f"/app/api/v1/admin/add-users?department_id={self.department_id}",
            json=payload,
            headers=self.headers(),
            catch_response=True
        ) as res:

            if res.status_code == 200:
                res.success()
            elif res.status_code == 403:
                res.success()  # permission issue sometimes
            else:
                res.failure(res.text)

    @task(2)
    def get_users(self):
        if not self.department_id:
            return

        self.client.get(
            f"/app/api/v1/admin/get-users?department_id={self.department_id}",
            headers=self.headers()
        )

    @task(1)
    def change_role(self):
        if not self.department_id or not self.users:
            return

        user_id = random.choice(self.users)["user_id"]

        with self.client.post(
            f"/app/api/v1/admin/change-role?department_id={self.department_id}&user_id={user_id}",
            headers=self.headers(),
            catch_response=True
        ) as res:

            if res.status_code in [200, 403]:
                res.success()
            else:
                res.failure(res.text)

    @task(1)    
    def delete_user(self):
        if not self.department_id or not self.users:
            return

        user_id = random.choice(self.users)["user_id"]

        with self.client.delete(
            f"/app/api/v1/admin/delete_user?department_id={self.department_id}&user_id={user_id}",
            headers=self.headers(),
            catch_response=True
        ) as res:

            if res.status_code in [200, 403]:
                res.success()
            else:
                res.failure(res.text)