from __future__ import annotations

import json
from typing import Any

from rabbitmq.connection import create_connection


REQUEST_QUEUE = "ai_requests"


def publish_ai_request(
    question: str,
    analysis: dict[str, Any],
) -> None:
    """
    Publish an AI request to the RabbitMQ request queue.
    """

    connection = create_connection()

    try:
        channel = connection.channel()

        channel.queue_declare(
            queue=REQUEST_QUEUE,
            durable=True,
        )

        message = {
            "question": question,
            "analysis": analysis,
        }

        channel.basic_publish(
            exchange="",
            routing_key=REQUEST_QUEUE,
            body=json.dumps(message),
            properties={
                "delivery_mode": 2,
            },
        )

    finally:
        connection.close()