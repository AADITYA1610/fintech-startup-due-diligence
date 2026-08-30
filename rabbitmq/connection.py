from __future__ import annotations

import os

import pika
from dotenv import load_dotenv


load_dotenv()


RABBITMQ_HOST = os.getenv(
    "RABBITMQ_HOST",
    "localhost",
)

RABBITMQ_PORT = int(
    os.getenv(
        "RABBITMQ_PORT",
        "5672",
    )
)

RABBITMQ_USERNAME = os.getenv(
    "RABBITMQ_USERNAME",
    "guest",
)

RABBITMQ_PASSWORD = os.getenv(
    "RABBITMQ_PASSWORD",
    "guest",
)


def create_connection() -> pika.BlockingConnection:
    """
    Create and return a RabbitMQ connection.
    """

    credentials = pika.PlainCredentials(
        username=RABBITMQ_USERNAME,
        password=RABBITMQ_PASSWORD,
    )

    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300,
    )

    return pika.BlockingConnection(parameters)