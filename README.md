# Coderr Backend

REST API for the freelancer platform Coderr, built with Django and Django REST Framework.
Business users offer services, customers order and review them.

## Requirements

- Python 3.12 or newer (Django 6.1)
- Git
- SQLite ships with Python, no database server is needed.

## Installation

Clone the repository first:

```bash
git clone https://github.com/Xargall/coderr-backend.git
cd coderr-backend
```

Then follow the section for your operating system.

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks the activation, run this once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

In the Command Prompt (cmd) use `.venv\Scripts\activate.bat` and `copy .env.example .env`
instead.

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

On Debian and Ubuntu you may need to run `sudo apt install python3-venv` first.

### macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

The `python3` shipped with macOS is often too old. Check with `python3 --version` and install
a current version if needed, for example with `brew install python`.

## Configuration (.env)

Generate your own secret key (with the virtual environment activated):

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Put the value into `SECRET_KEY` in `.env`.

| Variable        | Required | Default                     | Meaning                         |
|-----------------|----------|-----------------------------|---------------------------------|
| `SECRET_KEY`    | yes      | none                        | Django does not start without.  |
| `DEBUG`         | no       | `True`                      | Only `True` enables debug mode. |
| `ALLOWED_HOSTS` | no       | `127.0.0.1,localhost,[::1]` | Comma separated host names.     |

## Database and start

From here on the commands are the same on all systems:

```bash
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000/api/`.

### Demo data and guest login

`seed_demo_data` creates users, offers, orders and reviews.
All demo accounts use the password `demo12345`.

| Type     | Usernames                                    |
|----------|----------------------------------------------|
| Business | `lena_vogel`, `sophie_braun`, `daniel_weber` |
| Customer | `jonas_fischer`, `anna_klein`, `tom_berger`  |

The command can be run more than once.

**Important for the guest logins:** The frontend ships with its own guest credentials, which do
not exist in this backend. In your cloned frontend, change them in `shared/scripts/config.js`
to demo accounts, otherwise the guest login fails:

```js
const GUEST_LOGINS = {
    customer : {
        username: 'jonas_fischer',
        password: 'demo12345'
    },
    business : {
        username: 'lena_vogel',
        password: 'demo12345'
    }
}
```

### Admin interface (optional)

```bash
python manage.py createsuperuser
```

The interface is available at `http://127.0.0.1:8000/admin/`.
Users, offers (with their details), orders and reviews can be managed there.

## Frontend

The frontend is a separate project and expects the API at `http://127.0.0.1:8000/api/`
(setting `API_BASE_URL` in `shared/scripts/config.js`).
For the guest login, also [change `GUEST_LOGINS`](#demo-data-and-guest-login) there.

CORS only allows `http://127.0.0.1:5500` and `http://localhost:5500`, the default port of
VS Code Live Server. For another port, adjust `CORS_ALLOWED_ORIGINS` in `core/settings.py`.

## Authentication

Registration and login return a token. Protected endpoints expect this header:

```
Authorization: Token <token>
```

## Endpoints

All paths start with `/api/`. "Authenticated" means a valid token is required.

| Method        | Path                          | Access                 |
|---------------|-------------------------------|------------------------|
| POST          | `registration/`               | public                 |
| POST          | `login/`                      | public                 |
| GET           | `base-info/`                  | public                 |
| GET           | `profile/{id}/`               | authenticated          |
| PATCH         | `profile/{id}/`               | own profile            |
| GET           | `profiles/business/`          | authenticated          |
| GET           | `profiles/customer/`          | authenticated          |
| GET           | `offers/`                     | public                 |
| POST          | `offers/`                     | business               |
| GET           | `offers/{id}/`                | authenticated          |
| PATCH, DELETE | `offers/{id}/`                | creator                |
| GET           | `offerdetails/{id}/`          | authenticated          |
| GET           | `orders/`                     | authenticated, own     |
| POST          | `orders/`                     | customer               |
| PATCH         | `orders/{id}/`                | business of the order  |
| GET           | `order-count/{id}/`           | authenticated          |
| GET           | `completed-order-count/{id}/` | authenticated          |
| GET           | `reviews/`                    | authenticated          |
| POST          | `reviews/`                    | customer               |
| PATCH, DELETE | `reviews/{id}/`               | author                 |

Query parameters:

- `offers/`: `creator_id`, `min_price`, `max_delivery_time`, `search`,
  `ordering` (`updated_at`, `min_price`), `page`, `page_size` (default 6)
- `reviews/`: `business_user_id`, `reviewer_id`, `ordering` (`updated_at`, `rating`,
  default `-updated_at`)

## Things to know

- **Offers** need exactly one detail each of the types `basic`, `standard` and `premium`.
  Updates may send single details, `offer_type` is then required.
- **Orders** copy the values of the offer detail. Later changes to the offer do not affect
  them. Only `status` can be changed (`in_progress`, `completed`, `cancelled`).
- **Reviews:** only one per customer and business user, rating 1 to 5.
- **Email addresses** are unique on registration and profile update.
- **Passwords:** Registration deliberately applies no password rules, so that the frontend
  and test accounts can use simple passwords. Change this before going to production.
- **Uploads** are stored in `media/` (not in Git). The profile picture (`file`) only accepts
  JPG, PNG, GIF and WEBP. The offer image (`image`) is not checked for its file type.
- **`DEBUG=False`:** Django then serves neither uploads nor static files, the web server has
  to do that. Run `python manage.py collectstatic` to collect the static files (including the
  admin styles) in `staticfiles/`. In production set `DEBUG=False` and `ALLOWED_HOSTS`.

## Tests

```bash
pytest
```

Coverage is measured automatically. The run fails below 95 %.
The tests need a `.env` with `SECRET_KEY`.

## Updating dependencies

`requirements.txt` is UTF-8 encoded. PowerShell 5 writes UTF-16 with `>`, so use this there:

```powershell
pip freeze | Out-File -Encoding utf8 requirements.txt
```

On Linux and macOS `pip freeze > requirements.txt` is enough.
