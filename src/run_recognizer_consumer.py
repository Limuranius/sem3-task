import database, image_database, connections, config
import json

import my_logger
logger = my_logger.create_logger("Recognizer")

import ShogiVision.extra.factories
import ShogiVision.Elements
import numpy as np
from PIL import Image


reader = ShogiVision.extra.factories.image_reader()


def callback(ch, method, properties, body):
    """Callback function for RabbitMQ messages"""
    data = json.loads(body)
    id = data.get('id')
    
    logger.info(f"Received data: {data}")

    
    logger.info("Running ONNX recognizer...")
    corners = database.get_row(id).corners
    img = image_database.ImageDB().get(id)
    img = np.array(img.convert("RGB"))
    logger.info(f"Image shape: {img.shape}")
    logger.info(f"Corners: {corners}")
    reader.get_board_splitter().set_image_getter(ShogiVision.Elements.ImageGetters.Photo(img))
    reader.get_board_splitter().set_corner_detector(ShogiVision.Elements.HardcodedCornerDetector(corners))
    reader.update()
    sfen = reader.get_board().lishogi_link()

    board_img = reader.get_board().to_image()
    board_img = Image.fromarray(board_img)
    name = f"board_{id}"
    image_database.ImageDB().create(name, board_img)
    logger.info(f"Stored image of board with name: {name}")

    # Store in MySQL
    database.update_row(id, sfen=sfen)
    logger.info(f"Stored sfen {sfen} in database with ID: {id}")
    
    # Acknowledge the message
    ch.basic_ack(delivery_tag=method.delivery_tag)


if __name__ == '__main__':
    connections.start_consumer(
        queue_name=config.RECOGNIZE_Q_NAME,
        callback=callback
    )