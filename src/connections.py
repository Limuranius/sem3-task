import os
import pika
import mysql.connector
import time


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


def start_consumer(queue_name, callback):
    """Main consumer function"""
    print("Starting RabbitMQ consumer...")
    
    # Wait for services to be ready
    time.sleep(3)
    
    connection = get_rabbitmq_connection()
    channel = connection.channel()
    channel.queue_declare(queue=queue_name, durable=True)

    # Start consuming
    channel.basic_consume(
        queue=queue_name,
        on_message_callback=callback
    )
    
    print(' [*] Waiting for messages. To exit press CTRL+C')
    channel.start_consuming()
