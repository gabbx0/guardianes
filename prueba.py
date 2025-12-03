import pygame
import sys
import os
import random 

pygame.init()

# CONFIGURACIÓN PRINCIPAL
ANCHO = 800
ALTO = 600
TILE = 19

ventana = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Guardianes de la Bahía")

clock = pygame.time.Clock()
# Definición de fuentes necesarias para textos
# CORRECCIÓN CRÍTICA: Cambiado SysFonts a SysFont (sin la 's')
FONT = pygame.font.SysFont(None, 80)
FONT_MEDIANA = pygame.font.SysFont(None, 40)

# Carga de recursos
def cargar_img(ruta, tamano):
    """
    Carga una imagen y la escala. Maneja errores si el archivo no se encuentra 
    (FileNotFoundError) o si Pygame no puede cargarla.
    Devuelve una superficie magenta como reemplazo si falla.
    """
    try:
        # Intenta cargar la imagen local
        img = pygame.image.load(ruta).convert_alpha()
        return pygame.transform.scale(img, tamano)
    except Exception as e:
        # Captura FileNotFoundError, pygame.error, u otros.
        # print(f"Error cargando imagen en {ruta}: {e}") # Descomentar para debug
        # Fallback: crea una superficie simple si falla la carga
        fallback = pygame.Surface(tamano)
        fallback.fill((255, 0, 255)) # Magenta para indicar error
        return fallback

# ----------------------------------------------------------------------------------
# IMAGEN DE PAUSA: Usamos un color sólido como fallback para el fondo si no hay imagen
# ----------------------------------------------------------------------------------
pausa_img_temp = cargar_img("carpeta_imagenes/pausa/pausa.png", (ANCHO, ALTO))
# Si la imagen es magenta (fallback), la reemplazamos por un fondo semitransparente
if pausa_img_temp.get_at((0, 0)) == (255, 0, 255, 255): 
    pausa_img = pygame.Surface((ANCHO, ALTO))
    pausa_img.fill((0, 0, 0)) # Fondo negro
    pausa_img.set_alpha(200) # Semi-transparente
else:
    pausa_img = pausa_img_temp

# botones del menu principal
BTN_ANCHO_MENU = 200
BTN_ALTO_MENU = 50
BTN_X_CENTER = ANCHO // 2 - BTN_ANCHO_MENU // 2

btn_jugar = pygame.Rect(BTN_X_CENTER, 450, BTN_ANCHO_MENU, BTN_ALTO_MENU)
btn_salir = pygame.Rect(BTN_X_CENTER, 520, BTN_ANCHO_MENU, BTN_ALTO_MENU) 

# ----------------------------------------------------
# BOTONES PARA LA PANTALLA DE PAUSA 
# ----------------------------------------------------
BTN_ANCHO = 200
BTN_ALTO = 50
BTN_Y_CONTINUAR = ALTO // 2 + 50 # Posición Y debajo del centro
BTN_Y_SALIR = ALTO // 2 + 120

# Los Rects controlan la zona de clic
btn_continuar = pygame.Rect(ANCHO // 2 - BTN_ANCHO // 2, BTN_Y_CONTINUAR, BTN_ANCHO, BTN_ALTO)
btn_salir_pausa = pygame.Rect(ANCHO // 2 - BTN_ANCHO // 2, BTN_Y_SALIR, BTN_ANCHO, BTN_ALTO)

menu_fondo = None
try:
    # Intenta cargar el fondo del menú
    menu_fondo = pygame.image.load("carpeta_imagenes/menu/menu.png").convert()
    menu_fondo = pygame.transform.scale(menu_fondo, (ANCHO, ALTO))
except Exception:
    # Fallback si no se encuentra el archivo
    menu_fondo = None 

# Jugador delfi - se verá magenta si no se encuentra la imagen
delfin_img = cargar_img("carpeta_imagenes/Delfi/delfin.png", (48, 48)) 

jugador = pygame.Rect(0, 0, 48, 48)
jugador.center = (ANCHO//2, ALTO//2)

velocidad = 6

# Sistema de vidas (salud del jugador)
vidas_max = 3
vidas = vidas_max

corazon_img = cargar_img("carpeta_imagenes/corazon/corazon.png", (32, 32))

def dibujar_vidas(surface, vidas):
    """Dibuja los iconos de corazón en la esquina superior izquierda (HUD del jugador)."""
    for i in range(vidas):
        # Si la imagen del corazón falla, el fallback magenta aún se dibuja
        surface.blit(corazon_img, (10 + i*35, 10))


# PATRÓN DEL MAPA (A=Agua, ~=Arena/Tierra)
patron = [
    "AAAAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAA~~~~~~~~~~~~~~~~~~~~~~~~~~~~~"
]

PATRON_FILAS = len(patron)
PATRON_COLS = len(patron[0])

MAPA_ANCHO = 44
MAPA_ALTO = 60

# Inicialización del mapa con el patrón
mapa = []
for y in range(MAPA_ALTO):
    fila = []
    for x in range(MAPA_ANCHO):
        fila.append(patron[y % PATRON_FILAS][x % PATRON_COLS])
    mapa.append(fila)
    
# Límites del mapa en píxeles
MAPA_PIX_ANCHO = MAPA_ANCHO * TILE
MAPA_PIX_ALTO = MAPA_ALTO * TILE

# COLORES
COLOR_AGUA = (40, 120, 255)
COLOR_ARENA = (230, 210, 150)
COLOR_PLASTICO = (60, 50, 40) # Proyectiles del enemigo
COLOR_DESECHO = (150, 150, 150) # Desecho recolectable / proyectiles del jugador

# --- LÓGICA DE ENEMIGO Y ATAQUE ---
VIDA_MAX_ENEMIGO = 5
vida_enemigo = VIDA_MAX_ENEMIGO 
enemigo_img = cargar_img("carpeta_imagenes/enemigo/enemigo.png", (80, 80))
enemigo = pygame.Rect(400, 200, 80, 80)

# Jugador: Recolección y Ataque
desechos_recolectados = 0 # 0 o 1 (inventario)
desechos_disparados = [] # Proyectiles del jugador (desechos)
PROYECTIL_VEL_JUGADOR = 8
cooldown_disparo_jugador = 0
COOLDOWN_DISPARO_JUGADOR = 20 # 20 frames de cooldown

# Proyectiles del enemigo (plástico)
proyectiles_enemigo = []
PROYECTIL_VEL_ENEMIGO = 5
cooldown_enemigo = 0
COOLDOWN_MAX_ENEMIGO = 60

def disparar_plastico(origen, objetivo):
    """Calcula el vector de velocidad para el proyectil (enemigo)."""
    dx = objetivo.centerx - origen.centerx
    dy = objetivo.centery - origen.centery
    distancia = max(1, (dx**2 + dy**2)**0.5)
    velx = (dx / distancia) * PROYECTIL_VEL_ENEMIGO
    vely = (dy / distancia) * PROYECTIL_VEL_ENEMIGO
    # [pos_x, pos_y, vel_x, vel_y, rect_proyectil]
    return [float(origen.centerx), float(origen.centery), velx, vely, pygame.Rect(origen.centerx, origen.centery, 12, 12)]

def disparar_desecho(origen, objetivo):
    """Calcula el vector de velocidad para el desecho que dispara el jugador."""
    dx = objetivo.centerx - origen.centerx
    dy = objetivo.centery - origen.centery
    distancia = max(1, (dx**2 + dy**2)**0.5)
    velx = (dx / distancia) * PROYECTIL_VEL_JUGADOR
    vely = (dy / distancia) * PROYECTIL_VEL_JUGADOR
    # [pos_x, pos_y, vel_x, vel_y, rect_proyectil]
    return [float(origen.centerx), float(origen.centery), velx, vely, pygame.Rect(origen.centerx, origen.centery, 12, 12)]

# LÓGICA DE UN SOLO DESECHO
desecho_activo = None # Será un pygame.Rect o None

def generar_nuevo_desecho():
    """Genera un solo desecho en una posición aleatoria de arena (~) y lo retorna."""
    
    posiciones_arena = []
    # Buscar todas las coordenadas de Arena (~) en el mapa
    for y in range(MAPA_ALTO):
        for x in range(MAPA_ANCHO):
            if mapa[y][x] == '~': 
                # Guardar la posición en píxeles del centro del tile
                posiciones_arena.append((x * TILE + TILE//2, y * TILE + TILE//2))
    
    if posiciones_arena:
        # Elegir una posición aleatoria
        pos_x, pos_y = random.choice(posiciones_arena)
        # Crear un Rect de 19x19 (tamaño de un tile) centrado en la posición
        desecho_rect = pygame.Rect(0, 0, TILE, TILE)
        desecho_rect.center = (pos_x, pos_y)
        return desecho_rect
    else:
        return None # No hay espacio de arena

# Generar el primer desecho al inicio del juego
desecho_activo = generar_nuevo_desecho()


# BUCLE PRINCIPAL DEL JUEGO
menu_activo = True

# --- Bucle del Menú Principal (sin cambios) ---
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
        # Fallback de color sólido si la imagen no carga
        ventana.fill((0, 60, 120)) # Azul oscuro
        
        # Título
        texto_titulo = FONT.render("GUARDIANES", True, (255, 255, 255))
        ventana.blit(texto_titulo, (ANCHO//2 - texto_titulo.get_width()//2, 100))
        texto_titulo2 = FONT.render("DE LA BAHÍA", True, (255, 255, 255))
        ventana.blit(texto_titulo2, (ANCHO//2 - texto_titulo2.get_width()//2, 180))

    # Dibujar botones y texto
    pygame.draw.rect(ventana, (50, 200, 50), btn_jugar, border_radius=10) 
    pygame.draw.rect(ventana, (200, 50, 50), btn_salir, border_radius=10) 
    
    texto_jugar = FONT_MEDIANA.render("JUGAR", True, (255, 255, 255))
    texto_salir = FONT_MEDIANA.render("SALIR", True, (255, 255, 255))
    
    ventana.blit(texto_jugar, (btn_jugar.centerx - texto_jugar.get_width()//2, btn_jugar.centery - texto_jugar.get_height()//2))
    ventana.blit(texto_salir, (btn_salir.centerx - texto_salir.get_width()//2, btn_salir.centery - texto_salir.get_height()//2))


    pygame.display.update()
    clock.tick(60)

# --- Bucle principal del juego ---

pausa = False
cooldown_pausa = 0  # evita activaciones dobles al presionar P

while True:
    clock.tick(60)

    # -------------------------
    # MANEJO GLOBAL DE EVENTOS
    # -------------------------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    teclas = pygame.key.get_pressed()

    # -------------------------
    # LÓGICA DE PAUSA
    # -------------------------
    if cooldown_pausa > 0:
        cooldown_pausa -= 1

    if teclas[pygame.K_p] and cooldown_pausa <= 0:
        pausa = not pausa
        cooldown_pausa = 15

    # Lógica de Pausa 
    if pausa:
        
        # 1. DIBUJAR PANTALLA DE PAUSA COMPLETA
        ventana.blit(pausa_img, (0, 0))
        
        # Título de Pausa
        texto_pausa_titulo = FONT.render("PAUSA", True, (255, 255, 255))
        ventana.blit(texto_pausa_titulo, (ANCHO // 2 - texto_pausa_titulo.get_width() // 2, ALTO // 2 - 100))
        
        # Dibujar y etiquetar el botón CONTINUAR
        pygame.draw.rect(ventana, (50, 150, 50), btn_continuar, border_radius=10) 
        texto_continuar = FONT_MEDIANA.render("CONTINUAR (C/P)", True, (255, 255, 255))
        ventana.blit(texto_continuar, (btn_continuar.centerx - texto_continuar.get_width()//2, btn_continuar.centery - texto_continuar.get_height()//2))

        # Dibujar y etiquetar el botón SALIR
        pygame.draw.rect(ventana, (150, 50, 50), btn_salir_pausa, border_radius=10) 
        texto_salir_pausa = FONT_MEDIANA.render("SALIR (ESC)", True, (255, 255, 255))
        ventana.blit(texto_salir_pausa, (btn_salir_pausa.centerx - texto_salir_pausa.get_width()//2, btn_salir_pausa.centery - texto_salir_pausa.get_height()//2))

        # 2. Procesar solo eventos de PAUSA (para permitir clics en los botones)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Teclas de reanudación/salida
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c or event.key == pygame.K_p:
                    pausa = False
                    cooldown_pausa = 15
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            # Click del mouse en los botones
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_continuar.collidepoint(event.pos):
                    pausa = False
                    cooldown_pausa = 15
                if btn_salir_pausa.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()
        
        pygame.display.update()
        continue # Salta el resto del código del juego

    # -------------------------
    # LÓGICA DEL JUEGO (Solo se ejecuta si NO está en pausa)
    # -------------------------

    # MOVIMIENTO DEL JUGADOR
    moviendo = False
    if teclas[pygame.K_LEFT]:
        jugador.x -= velocidad
        moviendo = True
    if teclas[pygame.K_RIGHT]:
        jugador.x += velocidad
        moviendo = True
    if teclas[pygame.K_UP]:
        jugador.y -= velocidad
        moviendo = True
    if teclas[pygame.K_DOWN]:
        jugador.y += velocidad
        moviendo = True

    # Limitar al jugador a los límites del mapa
    jugador.x = max(0, min(jugador.x, MAPA_PIX_ANCHO - jugador.width))
    jugador.y = max(0, min(jugador.y, MAPA_PIX_ALTO - jugador.height))

    # LÓGICA: Recolección de Desecho Único
    if desecho_activo and jugador.colliderect(desecho_activo):
        if desechos_recolectados == 0:
            desechos_recolectados = 1
            desecho_activo = None # Eliminar el desecho del mapa

    # LÓGICA: Disparo del Jugador (Desecho)
    if cooldown_disparo_jugador > 0:
        cooldown_disparo_jugador -= 1

    # Solo dispara si tiene un desecho Y el cooldown ha pasado Y el enemigo está vivo
    if teclas[pygame.K_SPACE] and cooldown_disparo_jugador <= 0 and desechos_recolectados == 1 and vida_enemigo > 0:
        desechos_recolectados = 0 # Gasta el desecho
        # El jugador dispara un desecho apuntando al enemigo
        desechos_disparados.append(disparar_desecho(jugador, enemigo))
        cooldown_disparo_jugador = COOLDOWN_DISPARO_JUGADOR
        # Generar inmediatamente el siguiente desecho para que el ciclo continúe
        desecho_activo = generar_nuevo_desecho()


    # Mover Proyectiles del Jugador y Colisión con Enemigo
    for d in desechos_disparados[:]:
        d[0] += d[2]
        d[1] += d[3]
        d[4].x = int(d[0])
        d[4].y = int(d[1])

        # Colisión con el enemigo
        if d[4].colliderect(enemigo):
            desechos_disparados.remove(d)
            if vida_enemigo > 0:
                vida_enemigo -= 1 # Reducir vida del enemigo
        
        # Eliminación por salir del mapa
        elif d[0] < -50 or d[0] > MAPA_PIX_ANCHO + 50 or d[1] < -50 or d[1] > MAPA_PIX_ALTO + 50:
            desechos_disparados.remove(d)


    # Movimiento enemigo (solo si está vivo)
    if vida_enemigo > 0:
        enemigo.x += 2
        if enemigo.x > MAPA_PIX_ANCHO:
            enemigo.x = -enemigo.width 

        # Disparo enemigo (plástico)
        if cooldown_enemigo <= 0:
            proyectiles_enemigo.append(disparar_plastico(enemigo, jugador))
            cooldown_enemigo = COOLDOWN_MAX_ENEMIGO
        else:
            cooldown_enemigo -= 1

    # Mover proyectiles del enemigo y comprobar colisiones
    for p in proyectiles_enemigo[:]:
        p[0] += p[2]
        p[1] += p[3]
        
        p[4].x = int(p[0])
        p[4].y = int(p[1])

        # Colisión con el jugador
        if p[4].colliderect(jugador):
            proyectiles_enemigo.remove(p)
            vidas -= 1
        # Eliminar si sale del mapa
        elif p[0] < -50 or p[0] > MAPA_PIX_ANCHO + 50 or p[1] < -50 or p[1] > MAPA_PIX_ALTO + 50:
            proyectiles_enemigo.remove(p)

    # -------------------------
    # CÁMARA
    # -------------------------
    cam_x = jugador.x - ANCHO // 2 + jugador.width // 2 
    cam_y = jugador.y - ALTO // 2 + jugador.height // 2 

    cam_x = max(0, min(cam_x, MAPA_PIX_ANCHO - ANCHO))
    cam_y = max(0, min(cam_y, MAPA_PIX_ALTO - ALTO))

    # -------------------------
    # DIBUJADO DEL JUEGO
    # -------------------------
    ventana.fill((0, 0, 0)) # Limpiar pantalla

    primera_col = cam_x // TILE
    primera_fila = cam_y // TILE

    cols_visibles = ANCHO // TILE + 2
    filas_visibles = ALTO // TILE + 2

    # Dibujar mapa visible
    for fila in range(filas_visibles):
        for col in range(cols_visibles):

            mx = primera_col + col
            my = primera_fila + fila

            if 0 <= mx < MAPA_ANCHO and 0 <= my < MAPA_ALTO:

                tile = mapa[my][mx]

                if tile == "A":
                    color = COLOR_AGUA
                else:
                    color = COLOR_ARENA

                pygame.draw.rect(
                    ventana, color,
                    (mx * TILE - cam_x, my * TILE - cam_y, TILE, TILE)
                )

    # Dibujar Desecho Activo (si existe)
    if desecho_activo:
        pygame.draw.circle(
            ventana, COLOR_DESECHO, 
            (desecho_activo.centerx - cam_x, desecho_activo.centery - cam_y), 
            TILE // 3
        )

    # Dibujar Sprites (ajustados por la cámara)
    ventana.blit(delfin_img, (jugador.x - cam_x, jugador.y - cam_y))
    
    # Dibujar Enemigo y su barra de vida (solo si está vivo)
    if vida_enemigo > 0:
        ventana.blit(enemigo_img, (enemigo.x - cam_x, enemigo.y - cam_y))

        # Dibujar barra de vida del enemigo (sobre el enemigo)
        barra_ancho = enemigo.width
        barra_alto = 10
        vida_actual_ancho = int((vida_enemigo / VIDA_MAX_ENEMIGO) * barra_ancho)
        
        # Posición de la barra (ajustada por cámara)
        barra_rect = pygame.Rect(enemigo.x - cam_x, enemigo.y - cam_y - 15, barra_ancho, barra_alto)
        
        # Fondo (rojo oscuro)
        pygame.draw.rect(ventana, (50, 0, 0), barra_rect)
        # Vida actual (verde)
        pygame.draw.rect(ventana, (0, 200, 0), (barra_rect.x, barra_rect.y, vida_actual_ancho, barra_alto))
        # Borde
        pygame.draw.rect(ventana, (255, 255, 255), barra_rect, 1)

    # Dibujar Proyectiles del Jugador (Desechos)
    for d in desechos_disparados:
        # Pequeño círculo para representar el desecho arrojado
        pygame.draw.circle(
            ventana, COLOR_DESECHO, 
            (d[4].centerx - cam_x, d[4].centery - cam_y), 
            5
        )

    # Dibujar Proyectiles del Enemigo (ajustados por la cámara)
    for p in proyectiles_enemigo:
        # Usamos el color de plástico definido
        pygame.draw.rect(ventana, COLOR_PLASTICO,
                         (p[4].x - cam_x, p[4].y - cam_y, p[4].width, p[4].height))

    # Dibujar HUD (Vidas y Contador de Desechos)
    dibujar_vidas(ventana, vidas)
    
    # Mensaje de inventario de desecho
    if desechos_recolectados == 1:
        msg = "Desecho: LISTO (ESPACIO)"
        color_msg = (50, 255, 50) # Verde brillante
    else:
        msg = "Desecho: BUSCANDO"
        color_msg = (255, 255, 50) # Amarillo
        
    texto_desechos = FONT_MEDIANA.render(msg, True, color_msg)
    ventana.blit(texto_desechos, (ANCHO - texto_desechos.get_width() - 10, 10))

    # VICTORIA (Enemigo Derrotado)
    if vida_enemigo <= 0:
        ventana.fill((0, 0, 0))
        texto = FONT.render("¡VICTORIA!", True, (0, 255, 0))
        ventana.blit(texto, (ANCHO//2 - texto.get_width()//2, ALTO//2 - 40))
        pygame.display.update()
        
        pygame.time.delay(3000) 
        pygame.quit()
        sys.exit()

    # GAME OVER
    if vidas <= 0:
        ventana.fill((0, 0, 0))
        texto = FONT.render("GAME OVER", True, (255, 0, 0))
        ventana.blit(texto, (ANCHO//2 - texto.get_width()//2, ALTO//2 - 40))
        pygame.display.update()
        
        # Damos tiempo para ver el mensaje antes de salir
        pygame.time.delay(3000) 
        pygame.quit()
        sys.exit()

    pygame.display.update() 