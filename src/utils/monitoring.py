from prometheus_client import Counter, Histogram, Gauge
import structlog
from functools import wraps
import time

# Метрики Prometheus
notification_sent_total = Counter(
    'notification_sent_total',
    'Total notifications sent',
    ['channel', 'status']
)

notification_duration = Histogram(
    'notification_duration_seconds',
    'Time spent sending notification',
    ['channel']
)

active_providers = Gauge(
    'active_providers',
    'Number of active notification providers',
    ['type']
)

# Структурированное логирование
logger = structlog.get_logger()

def track_notification(channel: str):
    """Декоратор для отслеживания метрик уведомлений"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = await func(*args, **kwargs)
                notification_sent_total.labels(
                    channel=channel,
                    status='success' if result.success else 'failed'
                ).inc()
                
                logger.info(
                    "notification_sent",
                    channel=channel,
                    success=result.success,
                    duration=time.time() - start_time
                )
                
                return result
                
            except Exception as e:
                notification_sent_total.labels(
                    channel=channel,
                    status='error'
                ).inc()
                
                logger.error(
                    "notification_error",
                    channel=channel,
                    error=str(e),
                    duration=time.time() - start_time
                )
                raise
                
            finally:
                notification_duration.labels(channel=channel).observe(
                    time.time() - start_time
                )
        
        return wrapper
    return decorator
