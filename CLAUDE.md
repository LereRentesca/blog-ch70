# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

A Django 6.1 learning-project blog app (course: SDGKU FSDI 112). Three local apps — `pages`, `posts`, `accounts` — plus `config` as the Django project package.

## Commands

Activate the venv first (already created at `venv/`):

```
source venv/bin/activate
```

Common commands (use `python3`/`pip3` on Mac if `python`/`pip` aren't aliased):

```
python manage.py runserver                # run dev server at localhost:8000
python manage.py check                    # verify no system/config errors
python manage.py makemigrations           # generate migration files after model changes
python manage.py migrate                  # apply migrations to db.sqlite3
python manage.py createsuperuser          # create an admin user
python manage.py test                     # run all tests
python manage.py test posts               # run tests for a single app
python manage.py test posts.tests.ClassName.test_method  # run a single test
pip freeze > requirements.txt             # regenerate requirements.txt after adding deps
```

There is no linter/formatter configured in this repo.

## Architecture

**Routing**: `config/urls.py` is the root URLconf and dispatches by prefix to each app's own `urls.py`:
- `""` → `pages.urls` (home, about, contact)
- `"posts/"` → `posts.urls` (list/detail/new/edit/delete/drafts/archived)
- `"accounts/"` → `accounts.urls` (login/logout/signup/password change & reset)

**Templates**: all templates live under the top-level `templates/` directory (configured via `TEMPLATES[0]['DIRS']` in `config/settings.py`), not inside each app. Each app has its own subfolder by convention: `templates/pagesTemplates/`, `templates/postsTemplates/`, `templates/accountsTemplates/`. `templates/base.html` and `templates/navbar.html` are shared across apps.

**Static files**: served from the top-level `static/` directory (`css/`, `js/`, `images/`), not per-app.

**posts app — status workflow**: `Post` has a required FK to `Status` (`posts/models.py`), and the three post list views in `posts/views.py` filter on `Status.objects.get(name=...)`:
- `PostListView` → posts with status `"Published"` (public feed)
- `PostDraftListView` → posts with status `"Draft"`, scoped to `request.user`
- `PostArchivedListView` → posts with status `"Archived"`, scoped to `request.user`

This means `Status` rows (`Published`, `Draft`, `Archived`, etc.) must exist in the database — seeded via the admin or `python manage.py shell` — or these views raise `Status.DoesNotExist`. There is no migration-based data seed for `Status`.

**posts app — combined detail/comment view**: `post_detail` (`/posts/<pk>/`) is routed to `PostView`, a plain `View` that dispatches GET to `PostDetailView` and POST to `PostCommentFormView` (`posts/views.py`). This lets one URL serve both the post page and comment submission on the same template (`postsTemplates/detail.html`). `Comment` is many-to-many with `Post` (not a FK), so a single comment could in principle be attached to multiple posts — `PostCommentFormView.form_valid` saves the comment first (to get a PK) before calling `comment.posts.add(self.object)`.

**Authorization pattern**: `PostUpdateView` and `PostDeleteView` both use `LoginRequiredMixin` + `UserPassesTestMixin`, with `test_func` checking `self.request.user == post.author` — only the post's author can edit/delete it. `PostDetailView` only requires login (no ownership check).

**accounts app**: wraps Django's built-in auth class-based views (`LoginView`, `LogoutView`, `PasswordChangeView`, `PasswordResetView`, etc.) with custom templates and a custom `SignUpForm` (`accounts/forms.py`) that extends `UserCreationForm` to require a unique email. `LOGIN_REDIRECT_URL`/`LOGOUT_REDIRECT_URL` are set in `config/settings.py`.

**Email backend**: `accounts/mail.py` defines `PlainConsoleEmailBackend`, a custom override of Django's console email backend that writes the raw subject/body instead of MIME-encoded/quoted-printable output — this avoids password-reset links getting corrupted by soft line-wrapping. It's wired up via the `MAILERS` setting in `config/settings.py` (note: this is a custom setting, not Django's standard `EMAIL_BACKEND`).

**Forms/styling**: `django-crispy-forms` with the `crispy_bootstrap5` pack is installed and configured in `config/settings.py` (`CRISPY_TEMPLATE_PACK = "bootstrap5"`) for form rendering in templates.

## Known gaps to be aware of

- `Comment` is not registered in `posts/admin.py` (only `Post` and `Status` are).
- App `tests.py` files are all empty boilerplate — no test coverage currently exists.
- `SECRET_KEY` is hardcoded in `config/settings.py` and `DEBUG = True` — this is dev-only config, not production-ready.
