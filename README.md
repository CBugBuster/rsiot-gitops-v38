# devices — рабочий GitOps-репозиторий (ЛР №7)

Этот каталог — шаблон **отдельного публичного рабочего репозитория**. Он повторяет структуру примера: `.github/workflows/`, `app/`, `argocd/`, `demo-infra/`, `infra/`, `scripts/`, `.gitignore`, `README.md` и `demo-application.yaml`. Перенесите его содержимое в отдельный
публичный GitHub-репозиторий аккаунта `CBugBuster` (`rsiot-gitops-v38`).

Важно: приложение `devices` здесь является минимальной заглушкой, поскольку его
исходники не были предоставлены в архивах предыдущих лабораторных работ. Оно нужно,
чтобы продемонстрировать тесты, сборку, GHCR и GitOps-доставку. Заменить его настоящим
кодом можно позднее без изменения общей архитектуры конвейера.

## Первый запуск

GitHub-репозиторий создаётся один раз вручную на GitHub (или через `gh repo create`). GitHub Actions не создаёт сам репозиторий: workflow запускается после push коммита с изменениями в `app/`. В примере имя — `rsiot-gitops-v38`; если GitHub сообщит, что оно занято, выберите другое имя и замените repoURL в `argocd/application.yaml` и `demo-application.yaml`, а также в `task_07/src/argocd/application.yaml` и `task_07/examples/demo-application.yaml`.

1. Создать публичный репозиторий с основной веткой `main`.
2. Скопировать сюда всё содержимое этого каталога и отправить первый push.
3. Изменение `app/**` запустит GitHub Actions: тесты → image `ghcr.io/cbugbuster/devices:<SHA>`
   → multi-platform образ для `linux/amd64` и `linux/arm64` → коммит бота с новым тегом
   в `infra/deployment.yaml`. Multi-platform нужен, чтобы image запускался и на Apple Silicon.
4. После первого успешного workflow откройте GitHub → Packages → `devices` → Package settings
   и сделайте GHCR package публичным. Для Container Registry публичный образ можно
   загружать анонимно; новый package по умолчанию приватный.
5. Argo CD Application уже указывает на `https://github.com/CBugBuster/rsiot-gitops-v38.git`; если имя репозитория изменится, обновите `argocd/application.yaml` и копию в личной сдаче.
6. Создайте Namespace и ConfigMap через OpenTofu, установите Argo CD и примените Application.

Workflow запускается только при изменениях в `app/**`. Коммит бота меняет только
`infra/deployment.yaml`, поэтому он не запускает сборку повторно. Кроме того,
коммиты workflow с `GITHUB_TOKEN` не порождают новый push workflow run.

## Структура рабочего репозитория

- `.github/workflows/ci.yml` — тесты, сборка multi-arch образа, публикация в GHCR и коммит бота.
- `app/` — приложение `devices` и unit-тесты.
- `argocd/application.yaml` — Application для основного приложения.
- `demo-infra/` и `demo-application.yaml` — простой demo-стенд для первого автосинка.
- `infra/` — Deployment и Service `devices`, отслеживаемые Argo CD.
- `scripts/check.sh` — локальные unit-тесты и проверка наличия основных файлов.

## Endpoints

- `GET /` — версия, вариант и имя Pod;
- `GET /health/live` — liveness;
- `GET /health/ready` — readiness;
- `GET /api/v1/devices` — список демонстрационных устройств;
- `GET /api/v1/devices/{id}` — одно устройство.
