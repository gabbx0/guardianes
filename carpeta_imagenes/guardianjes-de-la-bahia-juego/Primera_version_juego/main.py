import pygame
import sys
import random

pygame.init()

# ------------------------------------------------------------
# CONFIGURACIÓN DE VENTANA
# ------------------------------------------------------------
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Aventura del Delfín")

clock = pygame.time.Clock()

# ------------------------------------------------------------
# ESTADOS DEL JUEGO
# ------------------------------------------------------------
estado_juego = "menu"
pausa = False

# ------------------------------------------------------------
# CARGA DE IMÁGENES
# ------------------------------------------------------------
menu_fondo = pygame.image.load("carpeta_imagenes/menu/menu.png")
menu_fondo = pygame.transform.scale(menu_fondo, (ANCHO, ALTO))

fondo_juego = pygame.image.load("carpeta_imagenes/fondo/fondo.png")
fondo_juego = pygame.transform.scale(fondo_juego, (ANCHO, ALTO))

jugador_img = pygame.image.load("carpeta_imagenes/jugador/delfin.png").convert_alpha()
enemigo_img = pygame.image.load("carpeta_imagenes/enemigos/enemigo.png").convert_alpha()
ataque_img = pygame.image.load("carpeta_imagenes/ataque/ataque.png").convert_alpha()

# ------------------------------------------------------------
# FUENTES
# ------------------------------------------------------------
fuente = pygame.font.Font(None, 48)
fuente_peque = pygame.font.Font(None, 32)

# ------------------------------------------------------------
# FUNCIONES PARA BOTONES
# ------------------------------------------------------------
def dibujar_boton(texto, x, y, ancho, alto, mouse_pos):
    rect = pygame.Rect(x, y, ancho, alto)

    if rect.collidepoint(mouse_pos):
        pygame.draw.rect(pantalla, (20, 20, 20), rect, border_radius=12)
    else:
        pygame.draw.rect(pantalla, (0, 0, 0), rect, border_radius=12)

    text_render = fuente.render(texto, True, (255, 255, 255))
    pantalla.blit(text_render, (x + (ancho - text_render.get_width()) // 2,
                                y + (alto - text_render.get_height()) // 2))

    return rect

# ------------------------------------------------------------
# MENÚ PRINCIPAL
# ------------------------------------------------------------
def dibujar_menu():
    mouse_pos = pygame.mouse.get_pos()
    pantalla.blit(menu_fondo, (0, 0))

    boton_continuar = dibujar_boton("Continuar", ANCHO//2 - 150, ALTO//2 - 20, 300, 60, mouse_pos)
    boton_salir = dibujar_boton("Salir", ANCHO//2 - 150, ALTO//2 + 60, 300, 60, mouse_pos)

    if pygame.mouse.get_pressed()[0]:
        if boton_continuar.collidepoint(mouse_pos):
            return "jugando"
        if boton_salir.collidepoint(mouse_pos):
            pygame.quit()
            sys.exit()

    return "menu"

# ------------------------------------------------------------
# JUGADOR
# ------------------------------------------------------------
jugador = pygame.Rect(100, ALTO//2, 60, 60)
vel_jugador = 5
vidas = 3

# ------------------------------------------------------------
# ENEMIGO
# ------------------------------------------------------------
enemigo = pygame.Rect(ANCHO - 120, random.randint(100, ALTO - 100), 60, 60)
vel_enemigo = 3

# ------------------------------------------------------------
# ATAQUE DEL ENEMIGO
# ------------------------------------------------------------
ataques = []
vel_ataque = 6
cooldown_ataque = 0

# ------------------------------------------------------------
# LOOP DEL JUEGO
# ------------------------------------------------------------
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    teclas = pygame.key.get_pressed()

    # SISTEMA DE PAUSA
    if teclas[pygame.K_p]:
        pausa = not pausa
        pygame.time.delay(200)

    # -------------------------
    # ESTADO: MENÚ
    # -------------------------
    if estado_juego == "menu":
        estado_juego = dibujar_menu()
        pygame.display.update()
        clock.tick(60)
        continue

    # -------------------------
    # ESTADO: JUGANDO
    # -------------------------
    if not pausa:

        # Fondo del juego
        pantalla.blit(fondo_juego, (0, 0))

        # Movimiento del jugador
        if teclas[pygame.K_UP] and jugador.top > 0:
            jugador.y -= vel_jugador
        if teclas[pygame.K_DOWN] and jugador.bottom < ALTO:
            jugador.y += vel_jugador

        pantalla.blit(jugador_img, jugador)

        # Movimiento enemigo
        enemigo.y += vel_enemigo
        if enemigo.top <= 0 or enemigo.bottom >= ALTO:
            vel_enemigo *= -1

        pantalla.blit(enemigo_img, enemigo)

        # ATAQUE DEL ENEMIGO
        if cooldown_ataque <= 0:
            ataque_rect = pygame.Rect(enemigo.x - 20, enemigo.y + 20, 40, 40)
            ataques.append(ataque_rect)
            cooldown_ataque = 50
        else:
            cooldown_ataque -= 1

        # Mover ataques
        for ataque in ataques[:]:
            ataque.x -= vel_ataque
            pantalla.blit(ataque_img, ataque)

            # Colisión con el jugador
            if ataque.colliderect(jugador):
                ataques.remove(ataque)
                vidas -= 1

            # Salir
            if ataque.x < -50:
                ataques.remove(ataque)

        # Mostrar vidas
        texto_vidas = fuente_peque.render(f"Vidas: {vidas}", True, (255, 255, 255))
        pantalla.blit(texto_vidas, (20, 20))

        # GAME OVER
        if vidas <= 0:
            texto_g = fuente.render("GAME OVER", True, (255, 0, 0))
            pantalla.blit(texto_g, (ANCHO//2 - texto_g.get_width()//2, ALTO//2 - 50))

    else:
        # Pantalla de pausa
        texto_pausa = fuente.render("PAUSA", True, (255, 255, 255))
        pantalla.blit(texto_pausa, (ANCHO//2 - texto_pausa.get_width()//2, ALTO//2 - 50))

    pygame.display.update()
    clock.tick(60)
