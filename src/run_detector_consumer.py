import database, image_database, connections, config
import json

import my_logger
logger = my_logger.create_logger("Corner detector")

from ShogiVision.Elements.CornerDetectors import YOLOSegmentationCornerDetector
import numpy as np


corner_detector = YOLOSegmentationCornerDetector()


def callback(ch, method, properties, body):
    """Callback function for RabbitMQ messages"""
    data = json.loads(body)
    id = data.get('id')
    
    logger.info(f"Received data: {data}")

    logger.info("Running YOLO...")
    img = image_database.ImageDB().get(id)
    img = np.array(img.convert("RGB"))
    corners = corner_detector.get_corners(img).tolist()
    
    # Store in MySQL
    database.update_row(id, corners=corners)
    logger.info(f"Stored corners {corners} in database with ID: {id}")
    
    # Acknowledge the message
    ch.basic_ack(delivery_tag=method.delivery_tag)


if __name__ == '__main__':
    connections.start_consumer(
        queue_name=config.CORNERS_Q_NAME,
        callback=callback
    )