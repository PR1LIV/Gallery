import logging
from datetime import datetime, timezone
import requests
from app.core.config import settings


#Собственный обработчик, который отправляет логи в Seq по HTTP
class SeqHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            message = self.format(record)

            #Seq принимает события в специальном JSON-формате
            event = {
                "Events": [
                    {
                        "Timestamp": datetime.fromtimestamp(
                            record.created,
                            tz=timezone.utc,
                        ).isoformat(),
                        "Level": record.levelname,
                        "MessageTemplate": message,
                        "Properties": {
                            "Logger": record.name,
                            "Module": record.module,
                            "Function": record.funcName,
                        },
                    }
                ]
            }

            response = requests.post(
                f"{settings.seq_url}/api/events/raw",
                json=event,
                timeout=2,
            )

            if response.status_code >= 400:
                print("Seq error:", response.status_code, response.text)

        except Exception as error:
            print("Seq logging failed:", error)


#Настройки вывод логов в консоль и на внешний сервис Seq.
def setup_logging() -> None:
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    seq_handler = SeqHandler()
    seq_handler.setLevel(logging.INFO)
    seq_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)
    root_logger.addHandler(seq_handler)

    logging.getLogger(__name__).info("Seq logging configured")
