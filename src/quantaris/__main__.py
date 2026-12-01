import json
import logging
import uvicorn
from .api import create_app
from .config import Settings


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({"level": record.levelname, "event": record.getMessage(),
                           "exchange": getattr(record, "exchange", None),
                           "error_type": getattr(record, "error_type", None)})


def main():
    settings = Settings.from_env()
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.getLogger("quantaris").addHandler(handler)
    logging.getLogger("quantaris").setLevel(logging.INFO)
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port, access_log=False)


if __name__ == "__main__":
    main()
