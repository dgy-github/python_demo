import pytz
from celery import Celery
from celery.schedules import crontab

from app.configs import app_config

celery_app = Celery(
    'rag-tasks',
    broker=app_config.CELERY_BROKER_URL,
    # backend=app_config.CELERY_BACKEND,
    task_ignore_result=True,
    include=[
        'app.tasks.batch_document_parse_task',
        'app.tasks.document_parse_task',
        'app.tasks.document_chunk_task',
        'app.tasks.update_document_chunk_hit_task',
        'app.tasks.clean_dataset_task',
        'app.tasks.update_document_embedding_task',
        'app.tasks.clean_document_embedding_task',
        'app.tasks.add_document_embedding_task',
        'app.tasks.add_document_chunk_embedding_task',
        'app.tasks.update_document_chunk_embedding_task',
        'app.tasks.document_re_parse_task',
        'app.tasks.document_re_chunk_task',
        'app.tasks.document_qa_generate_task',
        'app.tasks.document_metadata_extract_task',
        'app.tasks.external_dataset_import_task',
        'app.tasks.clean_document_lightrag_task'
    ]
)

celery_app.conf.update(
    result_backend=app_config.CELERY_RESULT_BACKEND,
    broker_connection_retry_on_startup=True,
    worker_log_format=app_config.LOG_FORMAT,
    worker_task_log_format=app_config.LOG_FORMAT,
    worker_hijack_root_logger=False,
    timezone=pytz.timezone(app_config.LOG_TZ or "UTC"),
)

if app_config.LOG_FILE:
    celery_app.conf.update(
        worker_logfile=app_config.LOG_FILE,
    )

celery_app.set_default()

imports = [
    "app.schedules.refresh_feishu_doc_dataset_task",
]

beat_schedule = {
    "refresh_feishu_doc_dataset_task": {
        "task": "app.schedules.refresh_feishu_doc_dataset_task.refresh_feishu_doc_dataset_task",
        "schedule": crontab(minute=0),
    }
}

celery_app.conf.update(beat_schedule=beat_schedule, imports=imports)
