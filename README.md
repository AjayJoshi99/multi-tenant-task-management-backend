# Multi Tenant Task Board


Build a backend system for a task management board used by multiple departments. Build a production-ready backend system using FastAPI that simulates a real-world Multi Tenant Task Board platform with:
- Authentication & authorization
- Email notification
- Background tasks using Celery
- proper data isolation between departments
- Redis caching
- Account Lock
- Route logging
- Function logging
- Full test coverage


## Tech Stack

- FastAPI
- MongoDB (async driver)
- Redis (caching + rate limiting)
- JWT Authentication
- Role-Based Access Control (RBAC)
- Async processing (async/await)
- Celery for Background tasks
- uv (package management)


## Problem Statement
**System where:**
- Logs and system behavior observable
- multiple departments such as:
    - Marketing
    - Engineering
    - HR
- Ensure proper data isolation between departments
- Admins manage departments
- Each department:
    - Has its own set of tasks
    - Can define its own task structure (fields may differ)
- Users should only access tasks belonging to their department
- Users can:
    - Create tasks
    - View tasks
    - Update tasks
- Frequently accessed data cached
- Task assignment trigger notifications 

## Roles
**Super Admin :** 
- Assigns Manager role to user

**Manager :**
- Manage Department(Create or Soft delete)
- Assigns admin role to user and add to department
- Get All departments
- Get All users 

**Admin :** 
- Add user to department
- Remove User from department.
- Assign tasks(created by self or other user) to the user.
- Update any task of same department

**Employee :** 
- Get departments of currect user
- Create tasks
- View tasks of same department as they are
- View all tasks assigned to user
- Update tasks
- Assign their task to other peer users of the same department.
- Delete tasks

**Note :** This is heirarchical structure. All routes of employee can be used by admin. and All routes of employee and admin can be used by manager. 

### Key isolations :
- User can be part of multiple department with different role. They can be normal user in one department and Admin in other department. 
- Manager can perfrom anything without to be part of department. 
- Admin can do anything inside department.
- Normal users can not access manager or admin routes.
- Tasks can be deleted/create/assign by user who created it, admins of department and manager.
- Department can have multiple admins. 
- Admins can create admins in department but admin can not demote admin to user.
- Tasks/Users/Department all things will be soft delete so will be present inside. 


### Core Features
- JWT-based authentication
- Protected routes
- Role-based restrictions (admin/user)
- Heirarchical access
- Department isolations
- Caching 
- Logging : routes and each functions
- Account lock on 3 invalid attempts


### Middleware
- Ratelimiting : Redis based rate limiting using client ip.
- Logging : Route logging to database

## Project Setup

**clone github repo :** 

    git clone https://github.com/ajay-joshi-python-ak/multi-tenanat-task-management.git

**Go to folder :** 

    cd multi-tenanat-task-management

**Install all dependencies :** 

    uv sync

**Run uvicorn server :** 

    uv run run.py

**Run redis server :**

    docker run -d -p 6379:6379 redis

**Rn Celery server :**

    celery -A app.core.celery_setup:celery_app worker


Note : .env.example file contains all variables which must be present inside .env

### Testcases

Run all test cases : 
    
    pytest --cov=app

covarage is **93%** 


## Dockerization : 

**Run below commad :** 

    docker compose up --build

docker compose file contains below three image instaructions :

1. Uvicorn server
2. Reids server 
3. Celery server 