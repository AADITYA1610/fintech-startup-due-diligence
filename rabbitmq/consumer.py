from __future__ import annotations

import json
from typing import Any

from rabbitmq.connection import create_connection


RESPONSE_QUEUE = "ai_responses"


def consume_ai_response(
    timeout: int = 30,
) -> dict[str, Any] | None:
    """
    Wait for an AI response from RabbitMQ.

    Returns the response message as a dictionary.
    Returns None if no response arrives within the timeout.
    """

    connection = create_connection()

    try:
        channel = connection.channel()

        channel.queue_declare(
            queue=RESPONSE_QUEUE,
            durable=True,
        )

        method, properties, body = channel.basic_get(
            queue=RESPONSE_QUEUE,
            auto_ack=False,
        )

        if method is None:
            return None

        try:
            response = json.loads(
                body.decode("utf-8")
            )

            channel.basic_ack(
                delivery_tag=method.delivery_tag
            )

            return response

        except (json.JSONDecodeError, UnicodeDecodeError):

            channel.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=False,
            )

            return None

    finally:
        connection.close()