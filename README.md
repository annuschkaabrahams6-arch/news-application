# News Application

A Django news management application supporting readers,
editors, journalists, publishers and newsletters.

## 1. Clone the Repository

```bash
git clone https://github.com/annuschkaabrahams6-arch/news-application.git
cd news-application
```

## 2. Requirements

- Python 3.13
- MariaDB
- Git
- Django
- Django REST Framework

## 3. Create a Virtual Environment

macOS and Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Install the MariaDB client development libraries if
required by mysqlclient.

## 4. Configure MariaDB

Start MariaDB and connect using an administrator account.

```bash
mariadb -u root -p
```

Execute the following SQL commands:

```sql
CREATE DATABASE IF NOT EXISTS news_db
CHARACTER SET utf8mb4;

CREATE USER IF NOT EXISTS 'news_user'@'localhost'
IDENTIFIED BY 'your_secure_password';

GRANT ALL PRIVILEGES ON news_db.*
TO 'news_user'@'localhost';

GRANT ALL PRIVILEGES ON test_news_db.*
TO 'news_user'@'localhost';

FLUSH PRIVILEGES;
EXIT;
```

## 5. Environment Configuration

macOS and Linux:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit the .env file and provide the correct database
credentials and a secure Django secret key.

```env
DJANGO_SECRET_KEY=your_secure_secret_key
NEWS_DB_NAME=news_db
NEWS_DB_USER=news_user
NEWS_DB_PASSWORD=your_secure_password
NEWS_DB_HOST=localhost
NEWS_DB_PORT=3306
NEWS_DB_SOCKET=
```

Environment variables can also be configured directly.

macOS and Linux:

```bash
export NEWS_DB_NAME=news_db
export NEWS_DB_USER=news_user
export NEWS_DB_PASSWORD='your_secure_password'
```

Windows PowerShell:

```powershell
$env:NEWS_DB_NAME = "news_db"
$env:NEWS_DB_USER = "news_user"
$env:NEWS_DB_PASSWORD = "your_secure_password"
```

Never commit the actual .env file to GitHub.

## 6. Apply Database Migrations

```bash
python manage.py migrate
python manage.py createsuperuser
```

## 7. Run the Application

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in a browser.

## 8. User Roles

### Reader

- Register and log in.
- View approved articles and newsletters.
- Subscribe to publishers and journalists.
- Retrieve subscribed articles through the REST API.

### Journalist

- Register and log in.
- Create articles and newsletters.
- Update and delete their own content.
- Submit articles for editorial approval.

### Editor

- Register and log in.
- Review and approve articles.
- Update and delete articles and newsletters.
- Create publishers.
- Manage assigned publisher members.

## 9. REST API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/articles/ | List all approved articles |
| POST | /api/articles/ | Create an article as a journalist |
| GET | /api/articles/subscribed/ | List subscribed articles |
| GET | /api/articles/{id}/ | Retrieve an article |
| PUT/PATCH | /api/articles/{id}/ | Update an article |
| DELETE | /api/articles/{id}/ | Delete an article |
| GET | /api/newsletters/ | List newsletters |
| POST | /api/approved/ | Record article approval |
| POST | /api/token/ | Obtain an authentication token |

API requests require authentication.

Token authentication uses the following header:

Authorization: Token YOUR_TOKEN

Article creation, updates and deletion are restricted
according to user roles and ownership.

## 10. Article Approval

Journalists submit articles for editorial approval.
Editors approve articles through the application.

Approved articles are recorded through the internal API.
Subscribers are notified by email after successful
approval. If API logging fails, approval is reversed.

## 11. Automated Testing

```bash
python manage.py check
python manage.py test news
```

Verified results:

- 25 automated tests passed.
- Zero test failures.
- Zero Django system check errors.
- MariaDB connection verified.
- Database migrations successfully applied.

Tests cover registration, duplicate email validation,
publisher management, authentication, permissions,
article approval, subscriptions and REST API operations.

## 12. Design Documentation

See DESIGN.md for the application architecture,
database design, workflows and interface documentation.

## 13. Development Limitations

The development email backend displays notifications
in the terminal rather than delivering real emails.

The internal approval API uses the local development
server at http://127.0.0.1:8000/.

Self-selected account roles are intended for this
educational application. A production deployment should
require authorisation for privileged roles.

SQLite is available as a development fallback when
database credentials are not configured. MariaDB is
the configured and tested database for this submission.

## Author

Annuschka Abrahams
Software Engineering Capstone Project

## Running with Docker

Install Docker and ensure the Docker engine is running.

Clone the repository:

```bash
git clone https://github.com/annuschkaabrahams6-arch/news-application.git
cd news-application
```

Build the Docker image:

```bash
docker build -t news-application:latest .
```

Run the application:

```bash
docker run --rm -p 127.0.0.1:8000:8000 news-application:latest
```

Open http://127.0.0.1:8000/ in your browser.

Database migrations run automatically when the container starts.
The standalone Docker demonstration uses SQLite by default.
MariaDB remains supported through environment variables.
For MariaDB inside Docker, configure a database host accessible
from the container and provide credentials through an environment file.

Never commit passwords, private environment files or secret keys.
The Docker configuration is intended for development and testing.
Data in the standalone container is temporary unless persistent
storage is configured.

## Sphinx Documentation

Activate the project virtual environment and install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Generate the documentation:

```bash
cd docs
make html
```

Open docs/build/html/index.html from the project root
to view the generated documentation.

## Docker Verification

The Docker application was successfully built and tested on
macOS and an independent Ubuntu environment.

All database migrations completed successfully, Django reported
zero system check issues, and the homepage returned HTTP 200.


## Running with Docker

Install Docker and ensure the Docker engine is running.

Clone the repository:

```bash
git clone https://github.com/annuschkaabrahams6-arch/news-application.git
cd news-application
```

Build the Docker image:

```bash
docker build -t news-application:latest .
```

Run the application:

```bash
docker run --rm -p 127.0.0.1:8000:8000 news-application:latest
```

Open http://127.0.0.1:8000/ in your browser.

Database migrations run automatically when the container starts.
The standalone Docker demonstration uses SQLite by default.
MariaDB remains supported through environment variables.
For MariaDB inside Docker, configure a database host accessible
from the container and provide credentials through an environment file.

Never commit passwords, private environment files or secret keys.
The Docker configuration is intended for development and testing.
Data in the standalone container is temporary unless persistent
storage is configured.

## Sphinx Documentation

Activate the project virtual environment and install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Generate the documentation:

```bash
cd docs
make html
```

Open docs/build/html/index.html from the project root
to view the generated documentation.

## Docker Verification

The Docker application was successfully built and tested on
macOS and an independent Ubuntu environment.

All database migrations completed successfully, Django reported
zero system check issues, and the homepage returned HTTP 200.

