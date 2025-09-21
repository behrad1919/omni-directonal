import pygame
import socket
import threading
import math

# ---------------- ESP32 Receiver (UDP) ----------------
HOST = "0.0.0.0"
PORT = 5053
commands = set()

def server():
    global commands
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))
    print(f"[ESP32 SIM] Listening on {HOST}:{PORT}")
    while True:
        data, addr = sock.recvfrom(1024)
        cmd = data.decode().strip().upper()
        if cmd.startswith("PRESS_"):
            commands.add(cmd.replace("PRESS_", ""))
        elif cmd.startswith("RELEASE_"):
            commands.discard(cmd.replace("RELEASE_", ""))

threading.Thread(target=server, daemon=True).start()

# ---------------- Pygame Robot ----------------
pygame.init()
WIDTH, HEIGHT = 800, 600
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Omnidirectional Robot Simulation")

clock = pygame.time.Clock()
x, y = WIDTH // 2, HEIGHT // 2
robot_width, robot_height = 60, 40
speed = 5
angle = 0  # جهت اولیه به سمت شمال (بالای صفحه)

running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP: commands.add("FORWARD")
            if event.key == pygame.K_DOWN: commands.add("BACKWARD")
            if event.key == pygame.K_LEFT: commands.add("LEFT")
            if event.key == pygame.K_RIGHT: commands.add("RIGHT")
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_UP: commands.discard("FORWARD")
            if event.key == pygame.K_DOWN: commands.discard("BACKWARD")
            if event.key == pygame.K_LEFT: commands.discard("LEFT")
            if event.key == pygame.K_RIGHT: commands.discard("RIGHT")
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: commands.add("ROTATE_LEFT")
            if event.button == 3: commands.add("ROTATE_RIGHT")
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1: commands.discard("ROTATE_LEFT")
            if event.button == 3: commands.discard("ROTATE_RIGHT")

    # محاسبه جهت حرکت
    dx, dy = 0, 0
    if "FORWARD" in commands: dy -= speed
    if "BACKWARD" in commands: dy += speed
    if "LEFT" in commands: dx -= speed
    if "RIGHT" in commands: dx += speed

    # برای حرکت مورب
    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071

    # حرکت با توجه به زاویه ربات
    rad = math.radians(angle)
    x += dx * math.cos(rad) - dy * math.sin(rad)
    y += dx * math.sin(rad) + dy * math.cos(rad)

    if "ROTATE_LEFT" in commands: angle += 5
    if "ROTATE_RIGHT" in commands: angle -= 5

    # رسم
    win.fill((30, 30, 30))
    robot_surface = pygame.Surface((robot_width, robot_height), pygame.SRCALPHA)
    # مستطیل ساده بدون نوک مثلثی
    pygame.draw.rect(robot_surface, (0, 200, 255), (0, 0, robot_width, robot_height), border_radius=8)

    rotated_robot = pygame.transform.rotate(robot_surface, angle)
    rotated_rect = rotated_robot.get_rect(center=(x, y))
    win.blit(rotated_robot, rotated_rect.topleft)

    # نمایش دستورات فعال
    font = pygame.font.SysFont("Arial", 24)
    txt = font.render(f"Commands: {list(commands)}", True, (255, 255, 255))
    win.blit(txt, (10, 10))

    pygame.display.flip()

pygame.quit()
