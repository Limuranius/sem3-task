from flask import Flask, render_template, request, jsonify
import database, connections, image_database, config
from PIL import Image
import json

import io, base64

import my_logger
logger = my_logger.create_logger("Backend")

app = Flask(__name__, template_folder="templates")
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0 


@app.route('/')
def index():
    return render_template('ababa.html')


@app.route('/get_info', methods=['GET'])
def get_info():
    """
    Input: id
    Ouput: row from database as json
    """
    id = request.args["id"]
    logger.info("Get info: " + str(database.get_row(id).to_dict()))
    info = database.get_row(id).to_dict()

    name = f"board_{id}"
    db = image_database.ImageDB()
    if db.exists(name):
        img = db.get(name)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        img_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    else:
        img_base64 = None
    info["image"] = img_base64

    return jsonify(info)


@app.route('/send_image', methods=['POST'])
def send_image():
    """
    Input: id, image
    Ouput: image saved to database, added to corners queue
    """

    file = request.files.get('image')
    id = request.form.get("id")

    tmp_pth = "/image_db/tmp.jpg"
    file.save(tmp_pth)
    img = Image.open(tmp_pth)

    # Создать изображение в БД изображений
    image_database.ImageDB("/image_db").create(id, img)

    # Сохранить данные о изображении в бд
    database.insert_row(id)

    mq_conn = connections.get_rabbitmq_connection()
    channel = mq_conn.channel()
    channel.queue_declare(queue=config.CORNERS_Q_NAME, durable=True)

    # Publish the message
    channel.basic_publish(
        exchange='',
        routing_key=config.CORNERS_Q_NAME,
        body=json.dumps({'id': id}),
        # properties=pika.BasicProperties(
        #     delivery_mode=2,  # make message persistent
        # )
    )

    return jsonify({"message": "success"})


@app.route('/send_corners', methods=['POST'])
def send_corners():
    """
    Input: id, corners
    Ouput: corners saved to database, added to recognizer queue
    """
    data = request.get_json()
    id = data["id"]
    corners = data["corners"]
    # id = request.form.get("id")
    # corners = request.form.get("corners")
    print("Got corners:", corners)

    database.update_row(
        row_id=id,
        corners=corners,
    )

    mq_conn = connections.get_rabbitmq_connection()
    channel = mq_conn.channel()
    channel.queue_declare(queue=config.RECOGNIZE_Q_NAME, durable=True)

    # Publish the message
    channel.basic_publish(
        exchange='',
        routing_key=config.RECOGNIZE_Q_NAME,
        body=json.dumps({'id': id}),
        # properties=pika.BasicProperties(
        #     delivery_mode=2,  # make message persistent
        # )
    )

    return jsonify({"message": "success"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)