from .tasks import (
    test_celery_task as celery_health_task,
)


def test_celery_task():
    """Перевірка успішного виконання Celery-завдання."""

    result = celery_health_task.delay()

    assert result.successful()

    assert result.result == "Celery працює!"