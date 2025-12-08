import pygame
import sys
import random
import os

pygame.init()
pygame.mixer.init()

# CONFIGURACIÓN PRINCIPAL
ANCHO = 800
ALTO = 600
TILE = 19

ventana = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Guardianes de la Bahía")

clock = pygame.time.Clock()

# Estados del juego
ESTADO_MENU = 0
ESTADO_JUGANDO = 1
ESTADO_PAUSA = 2
ESTADO_FIN = 3 
ESTADO_GANADO = 4 

estado_juego = ESTADO_MENU 

#Colores

font = pygame.font.Font(None, 36)
font_menu = pygame.font.SysFont(None, 48)
font_title = pygame.font.SysFont(None, 72)

COLOR_BTN_NORMAL = (255, 255, 255, 0)
COLOR_BTN_HOVER_MENU = (255, 220, 120) 
COLOR_BTN_HOVER_SALIR = (255, 150, 150) 
COLOR_BTN_HOVER_CONTINUAR = (120, 255, 120)
COLOR_BTN_HOVER_GANADO = (100, 200, 255)

# Colores del mapa 
COLOR_AGUA_PROFUNDA = (30, 90, 190)   
COLOR_AGUA_BAJA = (70, 160, 230)       
COLOR_ARENA_MOJADA = (200, 180, 130)   
COLOR_ARENA_SECA = (230, 210, 150)     

#TODA LA CONFIGURACION DE LOS BOTONES

# Menu
btn_jugar_menu = pygame.Rect(300, 420, 200, 60)
btn_salir_menu = pygame.Rect(300, 500, 200, 60)
#ventana de pausa
btn_continuar_pausa = pygame.Rect(300, 400, 200, 60)
btn_salir_pausa = pygame.Rect(300, 480, 200, 60)
# Pantalla de victoria
btn_reintentar_ganado = pygame.Rect(300, 400, 200, 60) 
btn_salir_ganado = pygame.Rect(300, 480, 200, 60) 

# Game over boton
btn_reintentar = pygame.Rect(300, 400, 200, 60)


#Configuracion de las imagenes cargadas
# Función de carga segura
def load_img(path, scale=None):
    """Carga una imagen de forma segura y aplica escalado."""
    try:
        img = pygame.image.load(path).convert_alpha()
        if scale:
            img = pygame.transform.scale(img, scale)
        return img
    except Exception as e:
        print(f"⚠ No se pudo cargar {path}: {e}. Se usará un placeholder.")
        if scale:
            return pygame.Surface(scale, pygame.SRCALPHA)
        else:
            return pygame.Surface((32, 32), pygame.SRCALPHA)


ataque_enemigo_img = load_img("carpeta_imagenes/ataque enemigo/ataque_enemigo.png", (30, 30))
ataque_img = load_img("carpeta_imagenes/ataque/ataque.png", (30, 30))
delfin_img = load_img("carpeta_imagenes/Delfi/delfin.png", (48, 48))
botella_img = load_img("carpeta_imagenes/Desechos/desechos.png", (50, 50))
Fondo_img = load_img("carpeta_imagenes/Fondo/fondo.png", (ANCHO, ALTO)) 
if Fondo_img and Fondo_img.get_size() == (ANCHO, ALTO): Fondo_img = Fondo_img.convert()
else: Fondo_img = None
enemigo_img = load_img("carpeta_imagenes/enemigo/enemigo.png", (80, 80))
corazon_img = load_img("carpeta_imagenes/corazon/corazon.png", (30, 30))
menu_fondo = load_img("carpeta_imagenes/menu/menu.png", (ANCHO, ALTO))
if menu_fondo and menu_fondo.get_size() == (ANCHO, ALTO): menu_fondo = menu_fondo.convert()
else: menu_fondo = None
pausa_img = load_img("carpeta_imagenes/menu/pausa.png", (ANCHO, ALTO)) # Nueva imagen de pausa
if pausa_img and pausa_img.get_size() == (ANCHO, ALTO): pausa_img = pausa_img.convert_alpha() # Convertir con alpha para transparencia
else: pausa_img = None

# Sonido (opcional)
click_sound = None
try:
    # Asegurarse de que el mixer está inicializado antes de cargar sonidos
    pygame.mixer.init()
    click_sound = pygame.mixer.Sound("carpeta_imagenes/sonidos/click.wav")
except Exception:
    click_sound = None


# Avriables generales de juego
jugador = pygame.Rect(0, 0, 48, 48)
velocidad = 6
basura_recogida = 0
ataques_jugador = [] 
desechos = []
corazones = []
vidas_max = 3
vidas = vidas_max
ENEMIGO_VIDA_MAX = 100
enemigo_vida = ENEMIGO_VIDA_MAX
ATAQUE_JUGADOR_DAÑO = 20
BASURA_PARA_DISPARO = 3
ATAQUE_JUGADOR_VEL = 20

enemigo = pygame.Rect(400, 200, 80, 80)
enemigo_vel = 4
proyectiles_enemigo = []
PROYECTIL_VEL = 6
COOLDOWN_MAX = 60
cooldown = 0
MAX_DESECHOS = 1 
SPAWN_INTERVAL = 3000
ultimo_spawn_tiempo = pygame.time.get_ticks()
MAX_CORAZONES = 1

enemigo_derrotado_por_primera_vez = False 


#Patron Del Mapa
# A=Agua Profunda, S=Agua Baja/Orilla, W=Arena Mojada, ~=Arena Seca
patron = [
    "AAAAAAAAASSSSSSSWWWWWWW~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAASSSSSWWW~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAAAAASSWW~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAASSWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAASSWWW~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAASSSSWW~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAASSW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAASSSWW~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAASSSSWW~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAASSSWW~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAASSSSSWWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAASSSSSSSWW~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAASSSWW~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAASSWWWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAASSSWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAASSSSWW~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAASWWS~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAAAAASW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAAAASWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAAASSSW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAASSSSWWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAASWWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAAAASSSWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAASSSSSSW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "AAAAAAASSSSWWWW~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
]

#Las dimensiones son 50x50
PATRON_FILAS = len(patron)
PATRON_COLS = len(patron[0])

MAPA_ANCHO = PATRON_COLS 
MAPA_ALTO = PATRON_FILAS
MUNDO_ANCHO = MAPA_ANCHO * TILE 
MUNDO_ALTO = MAPA_ALTO * TILE    

mapa = []
for y in range(MAPA_ALTO):
    fila = []
    for x in range(MAPA_ANCHO):
        tile = patron[y % len(patron)][x % len(patron[0])]
        fila.append(tile)
    mapa.append(fila)

#Funciones para dibujar 

def obtener_tile_jugador(x, y):
    """Devuelve el tipo de tile en la posición (x, y) del mundo. (Mantenido solo si es necesario para otros objetos)"""
    # Restringe la posición dentro de los límites del mundo
    x = max(0, min(x, MUNDO_ANCHO - 1))
    y = max(0, min(y, MUNDO_ALTO - 1))
    
    # Convierte coordenadas de mundo a coordenadas de mapa/tile
    map_x = x // TILE
    map_y = y // TILE
    
    # Asegura que las coordenadas del mapa están dentro de los límites
    if 0 <= map_y < MAPA_ALTO and 0 <= map_x < MAPA_ANCHO:
        return mapa[map_y][map_x]
    return None 

def dibujar_vidas(surface, vidas_count):
    """Dibuja los corazones en la esquina superior izquierda."""
    img_to_use = corazon_img if corazon_img else pygame.Surface((28, 28))
    for i in range(vidas_count):
        if corazon_img:
            surface.blit(corazon_img, (10 + i * 36, 10))
        else:
            pygame.draw.rect(surface, (255, 0, 0), (10 + i * 36, 10, 28, 28))

def dibujar_barra_vida_enemigo(surface, rect_enemigo, vida_actual, vida_max, cam_x, cam_y):
    """Dibuja la barra de vida del enemigo sobre su posición en la ventana."""
    BAR_HEIGHT = 8
    BAR_WIDTH = rect_enemigo.width
    
    bar_x_win = rect_enemigo.x - cam_x
    bar_y_win = rect_enemigo.y - cam_y - BAR_HEIGHT - 5 
    
    fondo_rect = pygame.Rect(bar_x_win, bar_y_win, BAR_WIDTH, BAR_HEIGHT)
    pygame.draw.rect(surface, (150, 0, 0), fondo_rect)
    
    fill_width = int((vida_actual / vida_max) * BAR_WIDTH)
    vida_rect = pygame.Rect(bar_x_win, bar_y_win, fill_width, BAR_HEIGHT)
    pygame.draw.rect(surface, (0, 200, 0), vida_rect)
    
    pygame.draw.rect(surface, (255, 255, 255), fondo_rect, 1)

def disparar_plastico(origen, objetivo):
    """Calcula el vector de disparo del enemigo hacia el jugador."""
    dx = objetivo.centerx - origen.centerx
    dy = objetivo.centery - origen.centery
    distancia = max(1, (dx**2 + dy**2)**0.5)
    velx = (dx / distancia) * PROYECTIL_VEL
    vely = (dy / distancia) * PROYECTIL_VEL
    
    rect_width = ataque_enemigo_img.get_width() if ataque_enemigo_img else 20
    rect_height = ataque_enemigo_img.get_height() if ataque_enemigo_img else 20
    rect = pygame.Rect(0, 0, rect_width, rect_height)
    rect.center = (origen.centerx, origen.centery)
    return [float(origen.centerx), float(origen.centery), velx, vely, rect]

def disparar_ataque_jugador():
    """Permite al jugador disparar si ha recolectado suficiente basura."""
    global basura_recogida 
    
    if basura_recogida >= BASURA_PARA_DISPARO:
        if click_sound: click_sound.play()

        dx = enemigo.centerx - jugador.centerx
        dy = enemigo.centery - jugador.centery
        distancia = max(1, (dx**2 + dy**2)**0.5)
        velx = (dx / distancia) * ATAQUE_JUGADOR_VEL
        vely = (dy / distancia) * ATAQUE_JUGADOR_VEL

        rect_width = ataque_img.get_width() if ataque_img else 20
        rect_height = ataque_img.get_height() if ataque_img else 20
        rect = pygame.Rect(0, 0, rect_width, rect_height)
        rect.center = jugador.center

        ataques_jugador.append([float(rect.x), float(rect.y), velx, vely, rect])

        basura_recogida = 0
        return True
    return False

def spawn_in_water(obj_list, max_objs, img):
    """Genera un objeto aleatoriamente en una zona de agua ('A' o 'S')."""
    if len(obj_list) < max_objs:
        for _ in range(50):
            map_x = random.randint(0, MAPA_ANCHO - 1)
            map_y = random.randint(0, MAPA_ALTO - 1)

            tile = mapa[map_y][map_x]
            if tile == 'A' or tile == 'S':
                tile_x_world = map_x * TILE
                tile_y_world = map_y * TILE
                
                rand_x_world = random.randint(tile_x_world + 1, tile_x_world + TILE - 1)
                rand_y_world = random.randint(tile_y_world + 1, tile_y_world + TILE - 1)

                rect_width = img.get_width() if img else 32
                rect_height = img.get_height() if img else 32
                rect = pygame.Rect(0, 0, rect_width, rect_height)
                rect.center = (rand_x_world, rand_y_world)
                obj_list.append(rect)
                return

def spawn_desecho():
    spawn_in_water(desechos, MAX_DESECHOS, botella_img)

def spawn_corazon():
    spawn_in_water(corazones, MAX_CORAZONES, corazon_img)


# FUNCIÓN DE RESETEO DEL MENU
def reset_game():
    """Reinicia todas las variables del juego a su estado inicial, incluyendo la bandera de victoria."""
    global jugador, velocidad, basura_recogida, ataques_jugador, desechos, corazones, vidas, enemigo_vida, enemigo_vel, cooldown, ultimo_spawn_tiempo, enemigo, enemigo_derrotado_por_primera_vez
    
# Pocision del jugador y mecanicas
    jugador.center = (200, ALTO // 2) 
    velocidad = 6
    basura_recogida = 0
    ataques_jugador = []
    desechos = []
    corazones = []
    vidas = vidas_max

#enemigo 

    enemigo.center = (random.randint(500, MUNDO_ANCHO - 100), random.randint(100, MUNDO_ALTO - 100))
    enemigo_vida = ENEMIGO_VIDA_MAX
    enemigo_vel = 4
    proyectiles_enemigo.clear() 
    cooldown = 0
    
    # Reset Tiempo
    ultimo_spawn_tiempo = pygame.time.get_ticks()

  # Funciona para que el enemigo al ser derrotado entienda que debe mostrar la condicion de victoria 
    enemigo_derrotado_por_primera_vez = False

reset_game()

pygame.mixer.music.load("sonidos\musica_principal.mp3")
pygame.mixer.music.play(-1)

# ciclo principal
while True:
    
    mx, my = pygame.mouse.get_pos()
    
    #Maneejo de los eventos del juego 
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if estado_juego == ESTADO_JUGANDO:
            # Pausa con la tecla P
            if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                estado_juego = ESTADO_PAUSA
                pygame.time.delay(100) 
        
        elif estado_juego == ESTADO_PAUSA:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_continuar_pausa.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    estado_juego = ESTADO_JUGANDO 
                elif btn_salir_pausa.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    reset_game()
                    estado_juego = ESTADO_MENU #te devuelve al menu principal
        
        elif estado_juego == ESTADO_MENU:
            # Manejo de botones del menú principal (INVISIBLES)
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_jugar_menu.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    reset_game()
                    estado_juego = ESTADO_JUGANDO
                elif btn_salir_menu.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    pygame.quit()
                    sys.exit()
        
        elif estado_juego == ESTADO_GANADO:
            # Manejo de botones del menú de victoria
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_reintentar_ganado.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    reset_game()
                    estado_juego = ESTADO_JUGANDO # Volver a jugar
                elif btn_salir_ganado.collidepoint(event.pos):
                    if click_sound: click_sound.play()
                    pygame.quit()
                    sys.exit()
        
        elif estado_juego == ESTADO_FIN:
            #Manejo de botones de Game Over
            if event.type == pygame.MOUSEBUTTONDOWN and btn_reintentar.collidepoint(event.pos):
                if click_sound: click_sound.play()
                reset_game()
                estado_juego = ESTADO_MENU 

    #logica del juego
    if estado_juego == ESTADO_JUGANDO:
        teclas = pygame.key.get_pressed()

       # todo el movimiemto del jugador 
        dx, dy = 0, 0
        if teclas[pygame.K_LEFT]:  jugador.x -= velocidad
        if teclas[pygame.K_RIGHT]: jugador.x += velocidad
        if teclas[pygame.K_UP]:    jugador.y -= velocidad
        if teclas[pygame.K_DOWN]:  jugador.y += velocidad
        # --------------------------------------------------------------------------

        #restriccion de movimiento
        jugador.x = max(0, min(jugador.x, MUNDO_ANCHO - jugador.width))
        jugador.y = max(0, min(jugador.y, MUNDO_ALTO - jugador.height))



        # Lógica de disparo del jugador
        if (teclas[pygame.K_SPACE] or teclas[pygame.K_RETURN]) and basura_recogida >= BASURA_PARA_DISPARO:
            if disparar_ataque_jugador():
                pygame.time.delay(200)

        #Spawn de desechos
        now = pygame.time.get_ticks()
        if now - ultimo_spawn_tiempo > SPAWN_INTERVAL:
            spawn_desecho()
            ultimo_spawn_tiempo = now

        #Colisión jugador del con desechos
        for b in desechos[:]:
            if b.colliderect(jugador):
                desechos.remove(b)
                if basura_recogida < BASURA_PARA_DISPARO:
                    basura_recogida += 1
                break

        # 2b. Colisión jugador con corazones
        for c in corazones[:]:
            if c.colliderect(jugador):
                corazones.remove(c)
                if vidas < vidas_max:
                    vidas += 1
                break

        # 3. Movimiento enemigo
        enemigo.y += enemigo_vel
        if enemigo.top <= 0 or enemigo.bottom >= MUNDO_ALTO:
            enemigo_vel *= -1
        
        # 4. Disparo enemigo
        if cooldown <= 0:
            proyectiles_enemigo.append(disparar_plastico(enemigo, jugador))
            cooldown = COOLDOWN_MAX
        else:
            cooldown -= 1

        # 5. Mover proyectiles del enemigo y chequear colisión con jugador
        for p in proyectiles_enemigo[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[4].x = int(p[0])
            p[4].y = int(p[1])

            if p[4].colliderect(jugador):
                proyectiles_enemigo.remove(p)
                
                # Lógica de Corazón de Recompensa 
                if vidas > 0 and vidas < vidas_max: 
                    if random.random() < 0.8: 
                        spawn_corazon()
                
                vidas -= 1
                pygame.time.delay(120)
                
                if vidas <= 0:
                    estado_juego = ESTADO_FIN
                
                continue

            if p[0] < -50 or p[0] > MUNDO_ANCHO + 50 or p[1] < -50 or p[1] > MUNDO_ALTO + 50:
                if p in proyectiles_enemigo:
                    proyectiles_enemigo.remove(p)
        
        # 6. Mover proyectiles del jugador y chequear colisión con enemigo
        for p in ataques_jugador[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[4].x = int(p[0])
            p[4].y = int(p[1])

            if p[4].colliderect(enemigo):
                ataques_jugador.remove(p)
                enemigo_vida -= ATAQUE_JUGADOR_DAÑO
                
                # --- NUEVA LÓGICA DE VICTORIA (GLOBAL ELIMINADO) ---
                if enemigo_vida <= 0 and not enemigo_derrotado_por_primera_vez:
                    enemigo_derrotado_por_primera_vez = True
                    estado_juego = ESTADO_GANADO 
                    break 
                
                # Lógica original
                if enemigo_vida <= 0:
                    enemigo_vida = ENEMIGO_VIDA_MAX
                    # Posicionar el enemigo en un área de agua
                    for _ in range(50):
                        new_x = random.randint(500, MUNDO_ANCHO - 100)
                        new_y = random.randint(100, MUNDO_ALTO - 100)
                        # Reutiliza obtener_tile_jugador para asegurar que el enemigo spawnea en agua
                        if obtener_tile_jugador(new_x, new_y) in ('A', 'S'):
                            enemigo.center = (new_x, new_y)
                            break
                    enemigo_vel = abs(enemigo_vel) * 1.1 # Aumenta la dificultad
                # --- FIN NUEVA LÓGICA DE VICTORIA ---

                break

            if p[0] < -50 or p[0] > MUNDO_ANCHO + 50 or p[1] < -50 or p[1] > MUNDO_ALTO + 50:
                if p in ataques_jugador:
                    ataques_jugador.remove(p)

    # --- CÁMARA (Aplicada solo si está en ESTADO_JUGANDO o ESTADO_PAUSA) ---
    if estado_juego == ESTADO_JUGANDO or estado_juego == ESTADO_PAUSA:
        cam_x = jugador.x - ANCHO // 2
        cam_y = jugador.y - ALTO // 2
        
        cam_x = max(0, min(cam_x, MUNDO_ANCHO - ANCHO))
        cam_y = max(0, min(cam_y, MUNDO_ALTO - ALTO))
    else:
        cam_x = 0
        cam_y = 0

# Dibujado

    if estado_juego == ESTADO_MENU:
        # Dibujar fondo del menú
        if menu_fondo:
            ventana.blit(menu_fondo, (0, 0))
            
            sutil_hover_jugar = pygame.Surface(btn_jugar_menu.size, pygame.SRCALPHA)
            sutil_hover_salir = pygame.Surface(btn_salir_menu.size, pygame.SRCALPHA)
            
            # Botón JUGAR (Área de colisión: btn_jugar_menu)
            if btn_jugar_menu.collidepoint((mx, my)):

                sutil_hover_jugar.fill(COLOR_BTN_HOVER_MENU + (50,)) 
                ventana.blit(sutil_hover_jugar, btn_jugar_menu.topleft)
            
            # Botón SALIR (Área de colisión: btn_salir_menu)
            if btn_salir_menu.collidepoint((mx, my)):
                # Relleno semi-transparente para indicar la zona de click
                sutil_hover_salir.fill(COLOR_BTN_HOVER_SALIR + (50,)) 
                ventana.blit(sutil_hover_salir, btn_salir_menu.topleft)
                
        else:
            # Fallback para cuando no hay imagen de menú (Mantiene botones visibles para usabilidad)
            ventana.fill((0, 60, 120))
            title_surf = font_title.render("GUARDIANES DE LA BAHÍA", True, (255, 220, 0))
            ventana.blit(title_surf, (ANCHO//2 - title_surf.get_width()//2, 80))

            # Botón JUGAR
            color_jugar = COLOR_BTN_HOVER_MENU if btn_jugar_menu.collidepoint((mx, my)) else (255, 255, 255)
            pygame.draw.rect(ventana, color_jugar, btn_jugar_menu, border_radius=12)
            pygame.draw.rect(ventana, (255, 255, 255), btn_jugar_menu, width=2, border_radius=12) # Contorno
            
            # Botón SALIR
            color_salir = COLOR_BTN_HOVER_SALIR if btn_salir_menu.collidepoint((mx, my)) else (255, 255, 255)
            pygame.draw.rect(ventana, color_salir, btn_salir_menu, border_radius=12)
            pygame.draw.rect(ventana, (255, 255, 255), btn_salir_menu, width=2, border_radius=12) # Contorno

            texto_j = font_menu.render("JUGAR", True, (0, 0, 0))
            texto_s = font_menu.render("SALIR", True, (0, 0, 0))
            ventana.blit(texto_j, (btn_jugar_menu.x + (btn_jugar_menu.w - texto_j.get_width())//2, btn_jugar_menu.y + (btn_jugar_menu.h - texto_j.get_height())//2))
            ventana.blit(texto_s, (btn_salir_menu.x + (btn_salir_menu.w - texto_s.get_width())//2, btn_salir_menu.y + (btn_salir_menu.h - texto_s.get_height())//2))

    elif estado_juego == ESTADO_JUGANDO or estado_juego == ESTADO_PAUSA:
        # DIBUJAR MAPA Y ELEMENTOS DEL JUEGO
        ventana.fill((0, 0, 0))

        primera_col = cam_x // TILE
        primera_fila = cam_y // TILE
        cols_visibles = ANCHO // TILE + 2
        filas_visibles = ALTO // TILE + 2

        # Dibujar el mapa
        for fila in range(filas_visibles):
            for col in range(cols_visibles):
                mx_tile = primera_col + col
                my_tile = primera_fila + fila

                if 0 <= mx_tile < MAPA_ANCHO and 0 <= my_tile < MAPA_ALTO:
                    tile = mapa[my_tile][mx_tile]
                    if tile == "A":
                        color = COLOR_AGUA_PROFUNDA
                    elif tile == "S":
                        color = COLOR_AGUA_BAJA
                    elif tile == "W":
                        color = COLOR_ARENA_MOJADA
                    elif tile == "~":
                        color = COLOR_ARENA_SECA
                    else:
                        color = (0, 0, 0) 

                    pygame.draw.rect(
                        ventana, color,
                        (mx_tile * TILE - cam_x, my_tile * TILE - cam_y, TILE, TILE)
                    )

        # Dibujar desechos
        img_size = (botella_img.get_width() if botella_img else 40)
        for b in desechos:
            pos_x, pos_y = b.x - cam_x, b.y - cam_y
            if botella_img:
                ventana.blit(botella_img, (pos_x, pos_y))
            else:
                pygame.draw.rect(ventana, (100, 100, 100), (pos_x, pos_y, img_size, img_size))

        # Dibujar corazones
        img_size = (corazon_img.get_width() if corazon_img else 32)
        for c in corazones:
            pos_x, pos_y = c.x - cam_x, c.y - cam_y
            if corazon_img:
                ventana.blit(corazon_img, (pos_x, pos_y))
            else:
                pygame.draw.circle(ventana, (0, 255, 150), (c.centerx - cam_x, c.centery - cam_y), img_size//2) 

        # Sombra del jugador
        sombra_rect = pygame.Rect(jugador.x - cam_x + 6, jugador.y - cam_y + 34, 36, 10)
        pygame.draw.ellipse(ventana, (0, 0, 0, 80), sombra_rect)

        # Dibujar jugador
        if delfin_img:
            ventana.blit(delfin_img, (jugador.x - cam_x, jugador.y - cam_y))
        else:
            pygame.draw.rect(ventana, (255, 0, 0), (jugador.x - cam_x, jugador.y - cam_y, jugador.w, jugador.h))

        # Dibujar enemigo
        if enemigo_img:
            ventana.blit(enemigo_img, (enemigo.x - cam_x, enemigo.y - cam_y))
        else:
            pygame.draw.rect(ventana, (200, 30, 30), (enemigo.x - cam_x, enemigo.y - cam_y, enemigo.w, enemigo.h))
        
        # DIBUJAR BARRA DE VIDA DEL ENEMIGO
        dibujar_barra_vida_enemigo(ventana, enemigo, enemigo_vida, ENEMIGO_VIDA_MAX, cam_x, cam_y)

        # Dibujar proyectiles 
        for p in proyectiles_enemigo + ataques_jugador:
            # Determinar si es un proyectil enemigo
            is_enemy_projectile = p in proyectiles_enemigo
            
            img_to_use = ataque_enemigo_img if is_enemy_projectile else ataque_img
            
            if img_to_use:
                ventana.blit(img_to_use, (p[4].x - cam_x, p[4].y - cam_y))
            else:
                color = (255, 0, 0) if is_enemy_projectile else (255, 200, 0)
                pygame.draw.rect(ventana, color, (p[4].x - cam_x, p[4].y - cam_y, 20, 20))

        # HUD
        dibujar_vidas(ventana, vidas)
        
        # BARRA DE CARGA DE ATAQUE
        BAR_X, BAR_Y = 10, 50
        BAR_WIDTH, BAR_HEIGHT = 150, 20
        pygame.draw.rect(ventana, (255, 255, 255), (BAR_X, BAR_Y, BAR_WIDTH, BAR_HEIGHT), 2)
        clamped_basura = min(basura_recogida, BASURA_PARA_DISPARO)
        fill_ratio = clamped_basura / BASURA_PARA_DISPARO
        current_fill_width = int(BAR_WIDTH * fill_ratio)
        
        if basura_recogida >= BASURA_PARA_DISPARO:
            fill_color = (0, 200, 0)
            charge_text = "¡DISPARAA! (SPACE)"
        else:
            fill_color = (255, 200, 0)
            charge_text = f"Cargando ({basura_recogida}/{BASURA_PARA_DISPARO})"
            
        fill_rect = pygame.Rect(BAR_X, BAR_Y, current_fill_width, BAR_HEIGHT)
        pygame.draw.rect(ventana, fill_color, fill_rect)
        
        texto_carga = font.render(charge_text, True, (255, 255, 255))
        ventana.blit(texto_carga, (BAR_X + BAR_WIDTH + 10, BAR_Y - 2))
        
        
        # Logica de pausa
        if estado_juego == ESTADO_PAUSA:
            
            # Dibujar la imagen de pausa (o fallback)
            if pausa_img:
                ventana.blit(pausa_img, (0, 0))
            else:
                overlay = pygame.Surface((ANCHO, ALTO))
                overlay.set_alpha(180) 
                overlay.fill((0, 0, 0))
                ventana.blit(overlay, (0, 0))
                texto_pausa = font_title.render("PAUSA", True, (255, 255, 255))
                ventana.blit(texto_pausa, (ANCHO//2 - texto_pausa.get_width()//2, ALTO//2 - 100))
            

            # Dibujar botones de pausa
            
            # Botón CONTINUAR
            if btn_continuar_pausa.collidepoint((mx, my)):
                pygame.draw.rect(ventana, COLOR_BTN_HOVER_CONTINUAR, btn_continuar_pausa, border_radius=12)
            else:
                pygame.draw.rect(ventana, (255, 255, 255), btn_continuar_pausa, width=2, border_radius=12)

            # Botón SALIR (al menú principal)
            if btn_salir_pausa.collidepoint((mx, my)):
                pygame.draw.rect(ventana, COLOR_BTN_HOVER_SALIR, btn_salir_pausa, border_radius=12)
            else:
                pygame.draw.rect(ventana, (255, 255, 255), btn_salir_pausa, width=2, border_radius=12)

            # Texto de los botones
            texto_cont = font_menu.render("CONTINUAR", True, (0, 0, 0))
            texto_sal = font_menu.render("SALIR (Menú)", True, (0, 0, 0))

            ventana.blit(texto_cont, (btn_continuar_pausa.x + (btn_continuar_pausa.w - texto_cont.get_width())//2, 
                                      btn_continuar_pausa.y + (btn_continuar_pausa.h - texto_cont.get_height())//2))
            
            ventana.blit(texto_sal, (btn_salir_pausa.x + (btn_salir_pausa.w - texto_sal.get_width())//2, 
                                     btn_salir_pausa.y + (btn_salir_pausa.h - texto_sal.get_height())//2))
            
            instru_p = font.render("Presiona P o haz click en CONTINUAR", True, (200, 200, 200))
            ventana.blit(instru_p, (ANCHO//2 - instru_p.get_width()//2, ALTO - 50))


    elif estado_juego == ESTADO_GANADO:
        ventana.fill((0, 80, 0))
        big = pygame.font.SysFont(None, 80)
        texto_victoria = big.render("¡GANASTE!", True, (255, 255, 0))
        
        # Mensaje de descripción
        texto_desc = font_menu.render("¡Has salvado la bahia", True, (200, 200, 200))
        
        ventana.blit(texto_victoria, (ANCHO//2 - texto_victoria.get_width()//2, ALTO//2 - 100))
        ventana.blit(texto_desc, (ANCHO//2 - texto_desc.get_width()//2, ALTO//2 + 10))

        # Botón VOLVER A JUGAR 
        if btn_reintentar_ganado.collidepoint((mx, my)):
            pygame.draw.rect(ventana, COLOR_BTN_HOVER_GANADO, btn_reintentar_ganado, border_radius=12)
        else:
            pygame.draw.rect(ventana, (255, 255, 255), btn_reintentar_ganado, width=2, border_radius=12)

        # Botón SALIR 
        if btn_salir_ganado.collidepoint((mx, my)):
            pygame.draw.rect(ventana, COLOR_BTN_HOVER_SALIR, btn_salir_ganado, border_radius=12)
        else:
            pygame.draw.rect(ventana, (255, 255, 255), btn_salir_ganado, width=2, border_radius=12)

        # Texto de los botones
        texto_reint_g = font_menu.render("VOLVER A JUGAR", True, (0, 0, 0))
        texto_sal_g = font_menu.render("SALIR", True, (0, 0, 0))

        ventana.blit(texto_reint_g, (btn_reintentar_ganado.x + (btn_reintentar_ganado.w - texto_reint_g.get_width())//2, 
                                     btn_reintentar_ganado.y + (btn_reintentar_ganado.h - texto_reint_g.get_height())//2))
        
        ventana.blit(texto_sal_g, (btn_salir_ganado.x + (btn_salir_ganado.w - texto_sal_g.get_width())//2, 
                                  btn_salir_ganado.y + (btn_salir_ganado.h - texto_sal_g.get_height())//2))


    elif estado_juego == ESTADO_FIN:
        # Lógica de Game Over (Derrota)
        ventana.fill((0, 0, 0))
        big = pygame.font.SysFont(None, 80)
        texto = big.render("GAME OVER", True, (255, 0, 0))
        ventana.blit(texto, (ANCHO//2 - texto.get_width()//2, ALTO//2 - texto.get_height()//2))
        
        # Botón de Game Over

        if btn_reintentar.collidepoint((mx, my)):
            pygame.draw.rect(ventana, COLOR_BTN_HOVER_SALIR, btn_reintentar, border_radius=12)
        else:
            pygame.draw.rect(ventana, (255, 0, 255), btn_reintentar, width=2, border_radius=12)

        texto_reintentar = font_menu.render("VOLVER AL MENÚ", True, (0, 0, 0))
        ventana.blit(texto_reintentar, (btn_reintentar.x + (btn_reintentar.w - texto_reintentar.get_width())//2, 
                                         btn_reintentar.y + (btn_reintentar.h - texto_reintentar.get_height())//2))
        
    pygame.display.update()
    clock.tick(60)