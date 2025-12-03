# Codigo principal 

import pygame
import sys
import random
import os

pygame.init()

# la ventana 

ANCHO = 800
ALTO = 600
TILE = 19 

ventana = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Guardianes de la Bahía")

clock = pygame.time.Clock()

print("Directorio de trabajo:", os.getcwd())
if os.path.isdir("Imagenes"):
    print("Archivos en 'Imagenes/':", os.listdir("Imagenes"))
else:
    print("No existe la carpeta 'imagenes' en el directorio actual.")

# botones del menu principal 

btn_jugar = pygame.Rect(300, 450, 200, 60)   # botón jugar
btn_salir = pygame.Rect(300, 480, 200, 60) 

# Imagenes

# Imagen del ataque 

ataque_img = pygame.image.load("carpeta_imagenes/ataque/ataque.png").convert_alpha()
ataque_img = pygame.transform.scale(ataque_img, (20, 20))  

# Delfi (jugador)
delfin_img = pygame.image.load("carpeta_imagenes/Delfi/delfin.PNG").convert_alpha()
delfin_img = pygame.transform.scale(delfin_img, (48, 48))

# Botellas (desecho)
botella_img = pygame.image.load("carpeta_imagenes/Desechos/desechos.png").convert_alpha()
botella_img = pygame.transform.scale(botella_img, (40, 40))

# Fondo del nivel
Fondo_img = pygame.image.load("carpeta_imagenes/Fondo/fondo.png").convert()
Fondo_img = pygame.transform.scale(Fondo_img, (ANCHO, ALTO))

enemigo_img = None
try:
    enemigo_img = pygame.image.load("carpeta_imagenes/enemigo/enemigo.png").convert_alpha()
    enemigo_img = pygame.transform.scale(enemigo_img, (80, 80))
except Exception:
    enemigo_img = None

# Corazones (vidas)
corazon_img = None
try:
    corazon_img = pygame.image.load("carpeta_imagenes/corazon/corazon.png").convert_alpha()
    corazon_img = pygame.transform.scale(corazon_img, (32, 32))
except Exception:
    corazon_img = None  

# Menu 
menu_fondo = None 
try: 
    menu_fondo = pygame.image.load("carpeta_imagenes/menu/menu.png").convert() 
    menu_fondo = pygame.transform.scale(menu_fondo, (ANCHO, ALTO)) 
except Exception: 
    menu_fondo = None

# PERSONAJE: Delfi
jugador = pygame.Rect(0, 0, 48, 48)
jugador.center = (400, 300)
velocidad = 6

# Basura / recoleccion 

basuras = []
basura_recolectada = 0
META_BASURA = 6

def generar_basura():
    x = random.randint(0, ANCHO - 40)
    y = random.randint(0, ALTO - 40)
    if botella_img:
        return botella_img.get_rect(topleft=(x, y))
    else:
        return pygame.Rect(x, y, 40, 40)


basuras.append(generar_basura())

font = pygame.font.Font(None, 36)

# Sistema de vidas 

vidas_max = 3
vidas = vidas_max

def dibujar_vidas(surface, vidas_count):
    if corazon_img:
        for i in range(vidas_count):
            surface.blit(corazon_img, (10 + i*36, 10))
    else:
       
        for i in range(vidas_count):
            pygame.draw.rect(surface, (255, 0, 0), (10 + i*36, 10, 28, 28))


# Enemigo y proyectiles 

enemigo = pygame.Rect(730, 100, 50, 80)
enemigo_vel = 4

# Proyectiles
proyectiles = []         
PROYECTIL_VEL = 6
COOLDOWN_MAX = 60       
cooldown = 0

def disparar_plastico(origen, objetivo):
    dx = objetivo.centerx - origen.centerx
    dy = objetivo.centery - origen.centery
    distancia = max(1, (dx**2 + dy**2)**0.5)
    
    velx = (dx / distancia) * PROYECTIL_VEL
    vely = (dy / distancia) * PROYECTIL_VEL

    rect = ataque_img.get_rect(center=(origen.centerx, origen.centery))

    return [origen.centerx, origen.centery, velx, vely, rect]

# MENÚ 
menu_activo = True
while menu_activo:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        # --- Click del mouse ---
        if event.type == pygame.MOUSEBUTTONDOWN:
            if btn_jugar.collidepoint(event.pos):
                menu_activo = False  # entrar al juego
            if btn_salir.collidepoint(event.pos):
                pygame.quit()
                sys.exit()

        # --- Tecla Enter para jugar ---
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                menu_activo = False

    # Dibujar fondo del menú
    if menu_fondo:
        ventana.blit(menu_fondo, (0, 0))
    else:
        ventana.fill((0, 60, 120))

    pygame.display.update()
    clock.tick(30)

# BUCLE PRINCIPAL
while True:
    clock.tick(60)

    #eventos
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    #entrada y movimiento jugador
    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_LEFT]: jugador.x -= velocidad
    if teclas[pygame.K_RIGHT]: jugador.x += velocidad
    if teclas[pygame.K_UP]: jugador.y -= velocidad
    if teclas[pygame.K_DOWN]: jugador.y += velocidad

    # límites pantalla
    if jugador.left < 0: jugador.left = 0
    if jugador.right > ANCHO: jugador.right = ANCHO
    if jugador.top < 0: jugador.top = 0
    if jugador.bottom > ALTO: jugador.bottom = ALTO

    # ---- movimiento enemigo (solo arriba-abajo) ----
    enemigo.y += enemigo_vel
    if enemigo.top <= 0 or enemigo.bottom >= ALTO:
        enemigo_vel *= -1

    # ---- ataque enemigo (cooldown) ----
    if cooldown <= 0:
        proyectiles.append(disparar_plastico(enemigo, jugador))
        cooldown = COOLDOWN_MAX
    else:
        cooldown -= 1

    # ---- mover proyectiles ----
    for p in proyectiles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4].x = int(p[0])
        p[4].y = int(p[1])

        # fuera de pantalla
        if p[4].right < 0 or p[4].left > ANCHO or p[4].bottom < 0 or p[4].top > ALTO:
            proyectiles.remove(p)

    # ---- colisiones ----
    # jugador - enemigo (contacto cuerpo a cuerpo)
    if jugador.colliderect(enemigo):
        vidas -= 1
        # efecto breve y reposicionar jugador para evitar muerte instantánea repetida
        jugador.x, jugador.y = 100, 100
        pygame.time.delay(150)  # pequeña pausa visual

    # jugador - proyectil
    for p in proyectiles[:]:
        if jugador.colliderect(p[4]):
            proyectiles.remove(p)
            vidas -= 1
            # efecto de golpe: breve parpadeo (implementación simple)
            # puedes añadir invulnerabilidad temporal aquí

    # jugador - basura (sigue igual)
    for b in basuras[:]:
        if jugador.colliderect(b):
            basuras.remove(b)
            basura_recolectada += 1
            basuras.append(generar_basura())

    # ---- dibujado ----
    ventana.blit(Fondo_img, (0, 0))

    for b in basuras:
        ventana.blit(botella_img, b)

    ventana.blit(delfin_img, jugador)

    # dibujar enemigo (imagen si existe, si no rect rojo)
    if enemigo_img:
        ventana.blit(enemigo_img, (enemigo.x, enemigo.y))
    else:
       ventana.blit(ataque_img, p[4])


    # dibujar proyectiles
    for p in proyectiles:
        ventana.blit(ataque_img, p[4])


    # dibujar HUD: basura + vidas
    texto = font.render("Basura: " + str(basura_recolectada) + "/" + str(META_BASURA), True, (255, 255, 255))
    ventana.blit(texto, (10, 50))

    dibujar_vidas(ventana, vidas)

    # ---- chequear game over y victoria ----
    if vidas <= 0:
        ventana.fill((0, 0, 0))
        big = pygame.font.SysFont(None, 80)
        texto = big.render("GAME OVER", True, (255, 0, 0))
        ventana.blit(texto, (ANCHO//2 - 200, ALTO//2 - 40))
        pygame.display.update()
        pygame.time.delay(2000)
        pygame.quit()
        sys.exit()

    if basura_recolectada >= META_BASURA:
        ventana.fill((0, 100, 200))
        victoria = font.render("¡Has limpiado la bahia!", True, (255, 255, 0))
        ventana.blit(victoria, (200, 300))
        pygame.display.update()
        pygame.time.delay(3000)
        pygame.quit()
        sys.exit()

    pygame.display.update()
