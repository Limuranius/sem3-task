from dataclasses import dataclass
import json
import connections

import my_logger
logger = my_logger.create_logger("Database")


PointXY = tuple[int, int]
Corners = tuple[PointXY, PointXY, PointXY, PointXY] 


import time
time.sleep(3)

conn = connections.get_mysql_connection()
cursor = conn.cursor()


@dataclass
class Row:
    id: str
    corners: Corners | None
    sfen: str | None

    def to_dict(self):
        return {
            "id": self.id,
            "corners": self.corners,
            "sfen": self.sfen,
        }


def get_row(row_id: str) -> Row:
    cursor.execute("SELECT * FROM images WHERE id=%s", (row_id,))
    result = cursor.fetchone()
    
    corners = None
    if result[1] is not None:
        corners = json.loads(result[1])

    sfen = result[2]
    
    return Row(
        id=result[0],
        corners=corners,
        sfen=sfen
    )


def insert_row(row_id: str) -> None:
    cursor.execute("INSERT INTO images(id) VALUES (%s)", (row_id,))
    conn.commit()

def update_row(row_id: str, corners: Corners = None, sfen: str = None):
    args = []
    args_str = []
    if corners is not None:
        args.append(json.dumps(corners))
        args_str.append("corners=%s")
    if sfen is not None:
        args.append(sfen)
        args_str.append("sfen=%s")
    args_str = ",".join(args_str)
    args.append(row_id)

    logger.info("Updating row " + row_id)
    cursor.execute(f"UPDATE images SET {args_str} WHERE id=%s", args)
    conn.commit()