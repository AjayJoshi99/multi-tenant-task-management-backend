from locust import HttpUser, task, between
import random
import uuid


class BaseUser(HttpUser):
    abstract = True
    wait_time = between(1, 3)

    def on_start(self):
        self.email = self.get_email()
        self.password = "password123"
        self.token = None

        self.login()

    def get_email(self):
        return "test@example.com"

    def login(self):
        response = self.client.post(
            "/app/api/v1/auth/login",
            data={
                "username": self.email,
                "password": self.password
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        if response.status_code == 200:
            self.token = response.json().get("access_token")
            print(f"Login success: {self.email}")
        else:
            print(f"Login failed ({self.email}):", response.text)
            self.token = None

    def auth_headers(self):
        if not self.token:
            self.login()
            if not self.token:
                return None
        return {
            "Authorization": f"Bearer {self.token}"
        }


class ManagerUser(BaseUser):

    def get_email(self):
        return "manager@test.com"

    def on_start(self):
        super().on_start()
        self.department_id = None
        self.user_id = None

        self.get_users()

    def get_users(self):
        headers = self.auth_headers()
        if not headers:
            return

        res = self.client.get(
            "/app/api/v1/manager/get-users",
            headers=headers
        )

        if res.status_code == 200:
            users = res.json().get("users", [])
            if users:
                self.user_id = random.choice(users)["user_id"]


    @task(2)
    def get_departments(self):
        headers = self.auth_headers()
        if not headers:
            return

        self.client.get(
            "/app/api/v1/manager/get-departments",
            headers=headers
        )

    @task(1)
    def create_department(self):
        headers = self.auth_headers()
        if not headers:
            return

        dept_name = f"dept_{uuid.uuid4().hex[:6]}"

        res = self.client.post(
            "/app/api/v1/manager/create-department",
            json={
                "department_name": dept_name,
                "description": "Load test department"
            },
            headers=headers
        )

        if res.status_code == 200:
            self.extract_department_id()

    def extract_department_id(self):
        headers = self.auth_headers()
        if not headers:
            return

        res = self.client.get(
            "/app/api/v1/manager/get-departments",
            headers=headers
        )

        if res.status_code == 200:
            depts = res.json().get("departments", [])
            if depts:
                self.department_id = depts[-1]["department_id"]


class EmployeeUser(BaseUser):

    def get_email(self):
        return f"user{random.randint(1, 5)}@test.com"

    def on_start(self):
        super().on_start()
        self.department_id = None
        self.task_id = None

        self.get_departments()

    def get_departments(self):
        headers = self.auth_headers()
        if not headers:
            return

        res = self.client.get(
            "/app/api/v1/employee/get-departments",
            headers=headers
        )

        if res.status_code == 200:
            depts = res.json().get("departments", [])
            if depts:
                self.department_id = random.choice(depts)["department_id"]

    @task(2)
    def get_tasks(self):
        headers = self.auth_headers()
        if not headers or not self.department_id:
            return

        self.client.get(
            f"/app/api/v1/employee/get-tasks-department?department_id={self.department_id}",
            headers=headers
        )

    @task(1)
    def create_task(self):
        headers = self.auth_headers()
        if not headers or not self.department_id:
            return

        payload = {
            "title": f"task_{uuid.uuid4().hex[:5]}",
            "description": "Load test task",
            "priority": "high",
            "assign_ids": [],
            "custom_field": {},
        }

        res = self.client.post(
            f"/app/api/v1/employee/create-task?department_id={self.department_id}",
            json=payload,
            headers=headers
        )

        if res.status_code == 200:
            self.task_id = res.json().get("task_id")

    @task(1)
    def get_my_tasks(self):
        headers = self.auth_headers()
        if not headers:
            return

        self.client.get(
            "/app/api/v1/employee/get-task-me",
            headers=headers
        )
