def get_all_balls(connexion):
    cursor = connexion.cursor()
    cursor.execute("SELECT * FROM balls ORDER BY id")
    rows = cursor.fetchall()
    balls = []
    for row in rows:
        balls.append(dict(row))
    return balls


def save_ball(connexion, ball):
    cursor = connexion.cursor()
    cursor.execute(
        """
        INSERT OR IGNORE INTO balls (id, name, name_fr, purchase_price, sell_price)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            ball["id"],
            ball["name"],
            ball["name_fr"],
            ball["purchase_price"],
            ball["sell_price"],
        ),
    )
