import os
import pika
import mysql.connector


def get_mysql_connection():
    """Create and return a MySQL connection"""
    return mysql.connector.connect(
        # host=os.getenv('MYSQL_HOST'),
        # user=os.getenv('MYSQL_USER'),
        # password=os.getenv('MYSQL_PASSWORD'),
        # database=os.getenv('MYSQL_DATABASE')
        host="mysql_database",
        user="root",
        password="root",
        database="my_db",
    )

def get_rabbitmq_connection():
    """Create and return a RabbitMQ connection"""
    credentials = pika.PlainCredentials(
        # os.getenv('RABBITMQ_USER', 'guest'),
        # os.getenv('RABBITMQ_PASSWORD', 'guest'),
        'guest',
        'guest',
    )
    parameters = pika.ConnectionParameters(
        # host=os.getenv('RABBITMQ_HOST', 'rabbitmq'),
        host='rabbitmq',
        credentials=credentials
    )
    return pika.BlockingConnection(parameters)