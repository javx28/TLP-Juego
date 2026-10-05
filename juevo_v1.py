import cv2
import numpy as np
import random

def hay_colision(xA, yA, anchoA, xB, yB, anchoB):
    solapan_en_x = (xA < xB + anchoB) and (xB < xA + anchoA)
    solapan_en_y = (yA < yB + anchoB) and (yB < yA + anchoA)
    return solapan_en_x and solapan_en_y

W = 1000
H = 500



personaje = cv2.imread("personaje.png")
personaje = cv2.resize(personaje, (100,100))

# Inicio personaje
x,y = 50,350
speed = 25

tesoro = cv2.imread("tesoro.png")
tesoro = cv2.resize(tesoro, (100,100))

# Inicio balas
tx, ty = 600, 250
balas = 0

malo = cv2.imread("malo.png")
malo = cv2.resize(malo, (100,100))
mx, my = 800, 300   
vida_malo = random.randint(1, 5)

while True:
    img = np.full((H, W, 3), 255, dtype=np.uint8)
    print("teoria")
    cv2.putText(img, f"Balas: {balas}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(img, f"HP: {vida_malo}", (mx, my - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2)

    # Personaje a la imagen
    img[y:y+personaje.shape[0], x:x+personaje.shape[1]] = personaje
    img[my:my+malo.shape[0], mx:mx+malo.shape[1]] = malo
    img[ty:ty+tesoro.shape[0], tx:tx+tesoro.shape[1]] = tesoro
    cv2.circle(img, (x+personaje.shape[1], y), 2, (0,0,255), 2)
    cv2.imshow("Juevo v1", img)

    if (cv2.waitKey(500) & 0xFF) == ord("q"):
        break
    elif (cv2.waitKey(500) & 0xFF) == ord("d"):
        x = x + speed
    elif (cv2.waitKey(500) & 0xFF) == ord("a"):
        x = x - speed
    elif (cv2.waitKey(500) & 0xFF) == ord("w"):
        y = y - speed
    elif (cv2.waitKey(500) & 0xFF) == ord("s"):
        y = y + speed

    if hay_colision(x, y, personaje.shape[1], tx, ty, tesoro.shape[1]):
        balas += 1 
        print(f"mas municion: {balas}")
        tx = random.randint(0, W - tesoro.shape[1])
        ty = random.randint(0, H - tesoro.shape[0])

    if hay_colision(x, y, personaje.shape[1], mx, my, malo.shape[1]):
        if vida_malo > balas:
            print(f" perdiste")
            break 
        else:
            print(f" enemigo muelto gastaste{vida_malo} balas")
            balas = balas - vida_malo
            mx = random.randint(0, W - malo.shape[1])
            my = random.randint(0, H - malo.shape[0])
            vida_malo = random.randint(1, 5)