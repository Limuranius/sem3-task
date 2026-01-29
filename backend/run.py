from flask import Flask, render_template, request, jsonify
from src import database, connections, image_database, config
from PIL import Image
import json

app = Flask(__name__, template_folder="templates")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/get_info', methods=['GET'])
def get_info():
    """
    Input: id
    Ouput: row from database as json
    """
    id = request.args["id"]
    conn = connections.get_mysql_connection()
    cursor = conn.cursor()
    print(database.get_row(cursor, id).to_dict())
    return jsonify(database.get_row(cursor, id).to_dict())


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
    conn = connections.get_mysql_connection()
    curs = conn.cursor()
    database.insert_row(curs, id)
    conn.commit()

    # print(image, flush=True)
    # print(id, flush=True)
    # print(type(image), flush=True)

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
    id = request.form.get("id")
    corners = request.form.get("corners")
    print("Got corners:", corners)

    database.update_row(
        cursor=connections.get_mysql_connection().cursor(),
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