import serial
import time
import pygame  # We'll use pygame for a simple game display

# ===== CONFIGURATION =====
COM_PORT = 'COM11'       # Replace with your HC-05 COM port
BAUD_RATE = 38400
READ_TIMEOUT = 1.8       # seconds
HEARTBEAT_TIMEOUT = 5    # seconds to wait for first PING

# ===== CONNECT TO BLUETOOTH =====
try:
    ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=READ_TIMEOUT)
    print(f"[INFO] Connected to {COM_PORT} at {BAUD_RATE} baud")
except Exception as e:
    print(f"[ERROR] Could not open {COM_PORT}: {e}")
    exit()

# Give the Bluetooth module some time to initialize
time.sleep(2)
ser.flushInput()

# ===== WAIT FOR HEARTBEAT =====
print("[INFO] Waiting for HC-05 heartbeat (PING)...")
heartbeat_received = False
start_time = time.time()

while not heartbeat_received and (time.time() - start_time) < HEARTBEAT_TIMEOUT:
    if ser.in_waiting:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line == "PING":
            heartbeat_received = True
            print("[HEARTBEAT] PING received! Starting the game...")
            break
    time.sleep(0.1)

if not heartbeat_received:
    print("[ERROR] No heartbeat received. Exiting.")
    ser.close()
    exit()

# ===== INITIALIZE PYGAME =====
pygame.init()
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bluetooth Joystick Game")
clock = pygame.time.Clock()

# ===== GAME VARIABLES =====
player_color = (0, 255, 0)
player_radius = 20
player_x, player_y = WIDTH // 2, HEIGHT // 2

# ===== HELPER FUNCTION =====
def parse_line(line):
    """
    Parse a line from Arduino: expected format X,Y,SW
    Returns tuple: (x_value, y_value, switch_state)
    """
    try:
        parts = line.split(',')
        if len(parts) == 3:
            x = int(parts[0])
            y = int(parts[1])
            sw = int(parts[2])
            return x, y, sw
    except ValueError:
        pass
    return None, None, None

# ===== MAIN GAME LOOP =====
running = True
buffer = b''

while running:
    # ==== HANDLE PYGAME EVENTS ====
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # ==== READ BLUETOOTH DATA ====
    data = ser.read(ser.in_waiting or 1)
    if data:
        buffer += data
        while b'\n' in buffer:
            line_bytes, buffer = buffer.split(b'\n', 1)
            line = line_bytes.decode('utf-8', errors='ignore').strip()
            if line:
                x_val, y_val, sw_val = parse_line(line)
                if x_val is not None:
                    # Map joystick values (0-1023) to screen coordinates
                    player_x = int((x_val / 1023) * WIDTH)
                    player_y = int((y_val / 1023) * HEIGHT)

    # ==== UPDATE GAME SCREEN ====
    screen.fill((0, 0, 0))  # clear screen
    pygame.draw.circle(screen, player_color, (player_x, player_y), player_radius)
    
    # Example: change color when switch pressed
    if sw_val == 0:  # button pressed (assuming INPUT_PULLUP)
        player_color = (255, 0, 0)
    else:
        player_color = (0, 255, 0)

    pygame.display.flip()
    clock.tick(30)  # 30 FPS

# ===== CLEANUP =====
ser.close()
pygame.quit()
print("[INFO] Game exited and serial connection closed.")
