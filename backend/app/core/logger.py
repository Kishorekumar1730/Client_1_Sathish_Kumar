import logging
import sys

from pythonjsonlogger import jsonlogger


def setup_logger():
    logger = logging.getLogger("govschemes")
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)

        # Structured JSON formatter
        formatter = jsonlogger.JsonFormatter(
            '%(asctime)s %(levelname)s %(name)s %(message)s',
            timestamp=True
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger

log = setup_logger()

# Convenience methods for specific audit events
def log_auth_event(admin_email: str, success: bool, ip_address: str = "Unknown"):
    log.info(
        "Authentication event",
        extra={
            "event_type": "AUTH",
            "admin_email": admin_email,
            "success": success,
            "ip_address": ip_address
        }
    )

def log_admin_modification(admin_id: int, action: str, entity: str, entity_id: str):
    log.info(
        "Admin modification event",
        extra={
            "event_type": "ADMIN_MOD",
            "admin_id": admin_id,
            "action": action,
            "entity": entity,
            "entity_id": entity_id
        }
    )

def log_enquiry_submission(scheme_id: int, enquiry_id: int):
    log.info(
        "Enquiry submission event",
        extra={
            "event_type": "ENQUIRY_SUBMITTED",
            "scheme_id": scheme_id,
            "enquiry_id": enquiry_id
        }
    )

def log_error(error_category: str, detail: str, exc_info=True):
    log.error(
        f"Application Error: {detail}",
        extra={
            "event_type": "ERROR",
            "error_category": error_category
        },
        exc_info=exc_info
    )
