from dataclasses import dataclass

PointXY = tuple[int, int]
Corners = tuple[PointXY, PointXY, PointXY, PointXY] 


def corners_to_str(corners: Corners) -> str:
    coords = []
    for x, y in corners:
        coords.append(x)
        coords.append(y)
    return " ".join(map(str, coords))

def str_to_corners(s: str) -> Corners:
    corners = []
    coords = s.split()
    for i in range(0, len(coords), 2):
        corners.append((
            int(coords[i]),
            int(coords[i+1]),
        ))
    return corners


@dataclass
class Row:
    id: str
    corners: Corners | None
    sfen: str | None

    def to_dict(self):
        return {
            "id": self.id,
            # "corners": corners_to_str(self.corners) if self.corners is not None else None,
            "corners": self.corners,
            "sfen": self.sfen,
        }


def get_row(cursor, row_id: str) -> Row:
    cursor.execute("SELECT * FROM images WHERE id=%s", (row_id,))
    result = cursor.fetchone()
    
    corners = None
    if result[1] is not None:
        corners = str_to_corners(result[1])

    sfen = result[2]
    
    return Row(
        id=result[0],
        corners=corners,
        sfen=sfen
    )


def insert_row(cursor, row_id: str) -> None:
    cursor.execute("INSERT INTO images(id) VALUES (%s)", (row_id,))

def update_row(cursor, row_id: str, corners: Corners = None, sfen: str = None):
    print(corners)
    corners_str = corners_to_str(corners) if corners is not None else None
    cursor.execute("UPDATE images SET corners=%s, sfen=%s WHERE id=%s", (corners_str, sfen, row_id))