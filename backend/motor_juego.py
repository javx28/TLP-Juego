import random
import cv2
import numpy as np

W, H = 1000, 500
FPS = 16


def cargar_icono(ruta, color_respaldo):
    img = cv2.imread(ruta)
    if img is not None:
        return cv2.resize(img, (30, 30))
    cuadro = np.zeros((30, 30, 3), dtype=np.uint8)
    cuadro[:] = color_respaldo
    return cuadro


def crear_barrera_e_item(x):
    hueco_alto = random.randint(130, 190)
    hueco_y = random.randint(50, H - hueco_alto - 50)
    barrera = [float(x), 60, hueco_y, hueco_alto, False]

    item = None
    if random.random() < 0.7:  # 70% probabilidad poder
        tipo = random.choice(["x2", "bomba", "semilla"])
        ix = float(x + 15)
        iy = float(hueco_y + hueco_alto // 2 - 15)
        item = [ix, iy, tipo]

    return barrera, item


def crear_estado_inicial():
    b1, i1 = crear_barrera_e_item(600)
    b2, i2 = crear_barrera_e_item(950)
    b3, i3 = crear_barrera_e_item(1300)
    items = [i for i in [i1, i2, i3] if i is not None]
    return {
        "y": 220.0,
        "vy": 0.0,
        "puntos": 0,
        "velocidad": 6.0,
        "frame": 0,
        "game_over": False,
        "barreras": [b1, b2, b3],
        "items": items,
        "particulas": [],
        "tiempo_x2": 0,
        "tiempo_bomba": 0,
        "tiempo_semilla": 0,
    }


def crear_explosion(estado, cx, cy):
    colores = [(0, 140, 255), (0, 220, 255), (0, 0, 255)]
    for _ in range(14):
        vx = random.uniform(-8, 8)
        vy = random.uniform(-8, 8)
        color = random.choice(colores)
        estado["particulas"].append([float(cx), float(cy), vx, vy, 12, color])


def actualizar_particulas(estado):
    nuevas = []
    for px, py, vx, vy, vida, color in estado["particulas"]:
        if vida > 1:
            nuevas.append([px + vx, py + vy, vx, vy, vida - 1, color])
    estado["particulas"] = nuevas


def mover_jugador(estado, saltar):
    if saltar:
        estado["vy"] = -12.0
    estado["vy"] += 1.2
    estado["y"] += estado["vy"]

    if estado["y"] < 0:
        estado["y"] = 0.0
        estado["vy"] = 0.0
    if estado["y"] > H - 40:
        estado["y"] = float(H - 40)
        estado["vy"] = 0.0


def actualizar_poderes(estado, jugador):
    px, py = 120, int(estado["y"])

    if estado["tiempo_x2"] > 0:
        estado["tiempo_x2"] -= 1
    if estado["tiempo_semilla"] > 0:
        estado["tiempo_semilla"] -= 1
    if estado["tiempo_bomba"] > 0:
        estado["tiempo_bomba"] -= 1
        if estado["tiempo_bomba"] % FPS == 0:  # punto cada segundo bomba
            estado["puntos"] += 1

    restantes = []
    for ix, iy, tipo in estado["items"]:
        ix -= estado["velocidad"]
        if ix + 30 <= 0:
            continue
        if jugador.hay_colision(px, py, 40, 40, ix, iy, 30, 30):
            if tipo == "x2":
                estado["tiempo_x2"] = 8 * FPS
            elif tipo == "bomba":
                estado["tiempo_bomba"] = 5 * FPS
            elif tipo == "semilla":
                estado["tiempo_semilla"] = 5 * FPS
        else:
            restantes.append([ix, iy, tipo])
    estado["items"] = restantes


def actualizar_barreras(estado, jugador):
    px, py, pw, ph = 120, int(estado["y"]), 40, 40
    estado["velocidad"] = min(20.0, estado["velocidad"] + 0.015)

    nuevas_barreras = []
    for b in estado["barreras"]:
        b[0] -= estado["velocidad"]
        bx, bw, hueco_y, hueco_alto, contada = b

        if estado["tiempo_bomba"] > 0 and bx < W - 40:  # detona barreras bomba activa
            crear_explosion(estado, bx + bw // 2, hueco_y)
            crear_explosion(estado, bx + bw // 2, hueco_y + hueco_alto)
            continue

        if not contada and bx + bw < px:
            estado["puntos"] += 2 if estado["tiempo_x2"] > 0 else 1
            b[4] = True

        if estado["tiempo_semilla"] == 0:
            choca_arriba = jugador.hay_colision(px, py, pw, ph, bx, 0, bw, hueco_y)
            choca_abajo = jugador.hay_colision(px, py, pw, ph, bx, hueco_y + hueco_alto, bw, H - (hueco_y + hueco_alto))
            if choca_arriba or choca_abajo:
                estado["game_over"] = True

        if bx + bw > 0:
            nuevas_barreras.append(b)

    estado["barreras"] = nuevas_barreras

    while len(estado["barreras"]) < 3:
        ultima_x = estado["barreras"][-1][0] if estado["barreras"] else 900
        nueva_b, nuevo_i = crear_barrera_e_item(ultima_x + 350)
        estado["barreras"].append(nueva_b)
        if nuevo_i is not None:
            estado["items"].append(nuevo_i)


def dibujar_escena(estado, img_personaje, iconos):
    img = np.full((H, W, 3), 255, dtype=np.uint8)
    estado["frame"] += 1

    for bx, bw, hueco_y, hueco_alto, _ in estado["barreras"]:
        x1, x2 = int(bx), int(bx + bw)
        cv2.rectangle(img, (x1, 0), (x2, hueco_y), (60, 170, 60), -1)
        cv2.rectangle(img, (x1, hueco_y + hueco_alto), (x2, H), (60, 170, 60), -1)

    for ix, iy, tipo in estado["items"]:
        x1, y1 = int(ix), int(iy)
        if 0 <= x1 <= W - 30 and 0 <= y1 <= H - 30:
            img[y1:y1 + 30, x1:x1 + 30] = iconos[tipo]

    for px_p, py_p, _, _, _, color in estado["particulas"]:
        cv2.circle(img, (int(px_p), int(py_p)), 5, color, -1)

    py = int(estado["y"])
    if estado["tiempo_semilla"] > 0:  # aura colores semilla
        paleta = [(255, 0, 0), (0, 255, 0), (0, 255, 255), (255, 0, 255), (255, 255, 0)]
        for r, idx in [(28, 0), (34, 2), (40, 4)]:
            color = paleta[(estado["frame"] + idx) % len(paleta)]
            cv2.circle(img, (140, py + 20), r, color, 2)

    img[py:py + 40, 120:160] = img_personaje

    cv2.putText(img, f"Puntos: {estado['puntos']}", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 1, (30, 30, 30), 2)
    if estado["tiempo_x2"] > 0:
        cv2.putText(img, "x2 ACTIVO", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 100, 0), 2)
    if estado["tiempo_bomba"] > 0:
        cv2.putText(img, "BOMBA ACTIVA", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 220), 2)
    if estado["tiempo_semilla"] > 0:
        cv2.putText(img, "INMUNE", (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (180, 0, 180), 2)

    if estado["game_over"]:
        cv2.putText(img, "GAME OVER - Reinicia el juego", (230, 250),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 220), 3)

    return img