# News Application - Design Documentation

Author: Annuschka Abrahams

## 1. Project Overview

The News Application is a Django-based platform
for creating, reviewing and publishing news articles
and newsletters.

The application supports readers, editors and
journalists with role-based permissions.

## 2. Functional Requirements

### Readers
- Register and log in.
- View approved articles and newsletters.
- Subscribe to publishers and journalists.
- Retrieve subscribed articles through the API.

### Journalists
- Register and log in.
- Create articles and newsletters.
- Update and delete their own content.
- Submit articles for editorial approval.

### Editors
- Register and log in.
- Review, edit, delete and approve articles.
- Manage newsletters.
- Create publishers and assign members.
- Manage publishers to which they are assigned.

### Administrators
- Manage application records.
- Manage users and permissions.

## 3. Non-Functional Requirements

- Security: Authentication, password hashing,
  CSRF protection and role-based permissions.
- Usability: Consistent navigation and clear forms.
- Maintainability: Modular Django architecture
  with documented functions and methods.
- Reliability: Input validation and automated tests.
- Performance: Database filtering and related queries.
- Portability: Documented installation instructions
  for macOS, Linux and Windows.

## 4. Application Architecture

The application follows Django's
Model-View-Template architecture.

- Models define database entities.
- Views handle application logic.
- Templates provide the user interface.
- Forms validate user input.
- Serializers convert model data into API responses.
- MariaDB provides persistent data storage.
- Django REST Framework provides API functionality.

## 5. Database Design

![Entity Relationship Diagram](diagrams/database_erd.svg)

The database contains five main application entities:

- CustomUser
- Publisher
- Article
- Newsletter
- ApprovedArticleLog

### Relationships

- Publishers can have multiple editors and journalists.
- Readers can subscribe to multiple publishers.
- Readers can subscribe to multiple journalists.
- Journalists can author multiple articles.
- Articles can optionally belong to a publisher.
- Journalists can author multiple newsletters.
- Newsletters can contain multiple articles.
- Articles can have one approval log.

## 6. User Interface Design

![Interface Wireframes](diagrams/interface_wireframes.svg)

The visual wireframes illustrate eight key screens:

1. Home and latest articles.
2. Login.
3. Registration with role selection.
4. Article creation.
5. Editorial review.
6. Reader subscriptions.
7. Publisher management.
8. Newsletter creation.

The interface uses consistent navigation,
clear form labels and role-specific actions.

## 7. Registration Workflow

1. The user enters their account information.
2. The user selects reader, editor or journalist.
3. The application validates the registration.
4. Duplicate email addresses are rejected.
5. The account is created.
6. The appropriate permission group is assigned.
7. The user is logged in.

## 8. Article Approval Workflow

1. A journalist creates an article.
2. The article remains unapproved.
3. An editor reviews the article.
4. The editor approves the article.
5. The internal API records the approval.
6. If API logging fails, approval is reversed.
7. After successful logging, subscribers are notified.
8. The approved article becomes available to readers.

## 9. Permissions

| Operation | Reader | Journalist | Editor |
|---|---|---|---|
| View approved articles | Yes | Yes | Yes |
| Create articles | No | Yes | No |
| Edit articles | No | Own | Yes |
| Delete articles | No | Own | Yes |
| Approve articles | No | No | Yes |
| Create newsletters | No | Yes | No |
| Edit newsletters | No | Own | Yes |
| Delete newsletters | No | Own | Yes |
| Manage subscriptions | Yes | No | No |
| Create publishers | No | No | Yes |
| Manage publishers | No | No | Assigned |

## 10. REST API Design

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/articles/ | All approved articles |
| POST | /api/articles/ | Create article |
| GET | /api/articles/subscribed/ | Subscribed articles |
| GET | /api/articles/{id}/ | Retrieve article |
| PUT/PATCH | /api/articles/{id}/ | Update article |
| DELETE | /api/articles/{id}/ | Delete article |
| GET | /api/newsletters/ | List newsletters |
| POST | /api/approved/ | Record approval |
| POST | /api/token/ | Obtain token |

The API uses authentication and role-based permissions.

Serializers are provided for users, articles,
publishers and newsletters.

## 11. Testing

Automated tests cover:

- Authentication.
- Registration and role assignment.
- Duplicate email validation.
- Publisher creation and management.
- Article permissions.
- Article approval.
- Email notifications.
- Subscription filtering.
- REST API operations.

Verified results:

- 25 automated tests passed.
- Zero test failures.
- Zero Django system check errors.
- MariaDB connection successful.
- Database migrations up to date.

## 12. Development Limitations

Email notifications use the console email backend.

The internal approval API uses the local development
server.

Self-selected privileged roles are supported for
educational purposes. Production systems should
require approval for privileged accounts.

Publisher management is restricted to assigned editors,
while article editorial permissions are broader.

SQLite remains an optional development fallback.
MariaDB is the configured and tested submission database.

## 13. Conclusion

The application implements role-based news management,
publisher management, editorial approval, subscriptions,
REST API functionality and automated testing.

The visual diagrams document the logical database
structure and proposed user interface layouts.
