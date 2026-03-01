from celery.result import AsyncResult
from app.celery_app import celery  # твой celery объект
import redis
import json
import time

# Настройки Redis (где хранятся мета-данные задач)
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_DB = 1  # Celery backend db
TASK_PREFIX = 'celery-task-meta-'

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)


def get_all_tasks():
    """Получаем все задачи из Redis"""
    keys = r.keys(f'{TASK_PREFIX}*')
    tasks = []
    for key in keys:
        task_id = key.replace(TASK_PREFIX, '')
        tasks.append(task_id)
    return tasks


def check_and_retry_tasks():
    """Проверяем задачи и перезапускаем подвисшие"""
    tasks = get_all_tasks()
    print(f'Всего задач в Redis: {len(tasks)}\n')

    for task_id in tasks:
        result = AsyncResult(task_id, app=celery)
        status = result.status
        res = result.result

        print(f'Task {task_id}: status={status}, result={res}')

        # Если задача подвисла — повторяем
        if status in ('PENDING', 'queued', 'RETRY', 'FAILURE'):
            print(f'  -> Подвисшая задача {task_id}, повторная постановка...')

            # Получаем оригинальные аргументы задачи из мета
            meta = r.get(f'{TASK_PREFIX}{task_id}')
            if meta:
                try:
                    data = json.loads(meta)
                    args = data.get('args', [])
                    kwargs = data.get('kwargs', {})

                    # Повторная постановка задачи
                    celery.send_task(data['task'], args=args, kwargs=kwargs)
                    print(f'     Задача {task_id} повторно поставлена.')
                except Exception as e:
                    print(f'     Ошибка при повторной постановке: {e}')
            else:
                print('     Метаданные задачи не найдены, пропускаем.')

            # Удаляем старую запись
            r.delete(f'{TASK_PREFIX}{task_id}')
            print(f'     Старые метаданные задачи {task_id} удалены.')

        elif status == 'FAILURE':
            print(f'  -> Задача {task_id} завершилась с ошибкой: {res}')
        elif status == 'SUCCESS':
            print(f'  -> Задача {task_id} успешно выполнена: {res}')
        else:
            print(f'  -> Задача {task_id} в статусе {status}')


if __name__ == "__main__":
    while True:
        check_and_retry_tasks()
        print('\nОжидание 30 секунд перед следующей проверкой...\n')
        time.sleep(30)