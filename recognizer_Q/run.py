from src import database, image_database, connections, config
import json
import os
import time

def callback(ch, method, properties, body):
    """Callback function for RabbitMQ messages"""
    data = json.loads(body)
    id = data.get('id')
    
    print(f"Received data: {data}")

    img = image_database.ImageDB().get(id)
    print("Running ONNX recognizer...")
    ...
    sfen = ""
    
    # Store in MySQL
    conn = connections.get_mysql_connection()
    database.update_row(conn.cursor(), id, sfen=sfen)
    print(f"Stored sfen {sfen} in database with ID: {id}")
    conn.commit()
    
    # Acknowledge the message
    ch.basic_ack(delivery_tag=method.delivery_tag)


def main():
    """Main consumer function"""
    print("Starting RabbitMQ consumer...")
    
    # Wait for services to be ready
    time.sleep(10)
    
    while True:
        try:
            connection = connections.get_rabbitmq_connection()
            channel = connection.channel()
            channel.queue_declare(queue=config.RECOGNIZE_Q_NAME, durable=True)

            # Start consuming
            channel.basic_consume(
                queue=config.RECOGNIZE_Q_NAME,
                on_message_callback=callback
            )
            
            print(' [*] Waiting for messages. To exit press CTRL+C')
            channel.start_consuming()
            
        except Exception as e:
            print(f"Connection error: {e}")
            print("Retrying in 5 seconds...")
            time.sleep(5)
            continue
        except KeyboardInterrupt:
            print("Consumer stopped by user")
            break

if __name__ == '__main__':
    main()