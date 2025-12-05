import pygame
import math
import sys


class FdF:
    def __init__(self, filename):
        pygame.init()
        self.width = 1200
        self.height = 800
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption(f"FdF - {filename}")
        self.clock = pygame.time.Clock()

        self.map_data = self.load_map(filename)
        self.rows = len(self.map_data)
        self.cols = len(self.map_data[0])

        self.min_height = self.map_data[0][0]
        self.max_height = self.map_data[0][0]
        y = 0
        while y < self.rows:
            x = 0
            while x < self.cols:
                height = self.map_data[y][x]
                if height < self.min_height:
                    self.min_height = height
                if height > self.max_height:
                    self.max_height = height
                x += 1
            y += 1

        self.reset_view()

        self.mouse_pressed = False
        self.last_mouse_pos = None
        self.last_mouse_button = None

    def reset_view(self):
        self.scale = min(self.width / (self.cols + self.rows),
                         self.height / (self.cols + self.rows))
        self.scale = max(self.scale * 0.8, 10)
        self.offset_x = self.width // 2
        self.offset_y = self.height // 2
        self.rotation_x = 0.6
        self.rotation_y = 0.6

    def load_map(self, filename):
        try:
            with open(filename, 'r') as f:
                lines = []
                line = f.readline()
                while line:
                    stripped_line = line.strip()
                    if stripped_line:
                        lines.append(stripped_line)
                    line = f.readline()

            map_data = []
            i = 0
            while i < len(lines):
                line = lines[i]
                values = line.split()
                row = []
                j = 0
                while j < len(values):
                    val = values[j].split(',')[0]
                    row.append(int(val))
                    j += 1
                map_data.append(row)
                i += 1

            return map_data
        except Exception as e:
            print(f"Error loading file: {e}")
            sys.exit(1)

    def project(self, x, y, z):
        y1 = y * math.cos(self.rotation_x) - z * math.sin(self.rotation_x)
        z1 = y * math.sin(self.rotation_x) + z * math.cos(self.rotation_x)

        x1 = x * math.cos(self.rotation_y) + z1 * math.sin(self.rotation_y)

        screen_x = x1 * self.scale + self.offset_x
        screen_y = y1 * self.scale + self.offset_y

        return (int(screen_x), int(screen_y))

    def get_color_for_height(self, height):
        if self.max_height == self.min_height:
            return (255, 255, 255)

        ratio = ((height - self.min_height)
                 / (self.max_height - self.min_height))
        gray_value = int(100 + 155 * ratio)
        return (gray_value, gray_value, gray_value)

    def draw_smooth_line(self, x1, y1, z1, x2, y2, z2, segments=10):
        color1 = self.get_color_for_height(z1)
        color2 = self.get_color_for_height(z2)

        i = 0
        while i < segments:
            t1 = i / segments
            t2 = (i + 1) / segments

            xi1 = x1 + (x2 - x1) * t1
            yi1 = y1 + (y2 - y1) * t1
            zi1 = z1 + (z2 - z1) * t1

            xi2 = x1 + (x2 - x1) * t2
            yi2 = y1 + (y2 - y1) * t2
            zi2 = z1 + (z2 - z1) * t2

            r1 = color1[0] + (color2[0] - color1[0]) * t1
            g1 = color1[1] + (color2[1] - color1[1]) * t1
            b1 = color1[2] + (color2[2] - color1[2]) * t1

            r2 = color1[0] + (color2[0] - color1[0]) * t2
            g2 = color1[1] + (color2[1] - color1[1]) * t2
            b2 = color1[2] + (color2[2] - color1[2]) * t2

            color_mid = ((int(r1) + int(r2)) // 2,
                         (int(g1) + int(g2)) // 2,
                         (int(b1) + int(b2)) // 2)

            p1 = self.project(xi1, yi1, zi1)
            p2 = self.project(xi2, yi2, zi2)

            pygame.draw.line(self.screen, color_mid, p1, p2, 2)

            i += 1

    def draw_wireframe(self):
        y = 0
        while y < self.rows:
            x = 0
            while x < self.cols:
                z = self.map_data[y][x]

                x_centered = x - self.cols / 2
                y_centered = y - self.rows / 2

                if x < self.cols - 1:
                    z_right = self.map_data[y][x + 1]
                    self.draw_smooth_line(
                        x_centered, y_centered, z,
                        x_centered + 1, y_centered, z_right
                    )

                if y < self.rows - 1:
                    z_down = self.map_data[y + 1][x]
                    self.draw_smooth_line(
                        x_centered, y_centered, z,
                        x_centered, y_centered + 1, z_down
                    )

                x += 1
            y += 1

    def draw_info(self):
        font = pygame.font.Font(None, 24)
        controls = [
            "Controls:",
            "Left Drag - Rotate",
            "Right Drag - Move",
            "Wheel - Zoom",
            "R - Reset",
            "ESC - Exit"
        ]

        i = 0
        while i < len(controls):
            surface = font.render(controls[i], True, (255, 255, 255))
            self.screen.blit(surface, (10, 10 + i * 25))
            i += 1

    def render(self):
        self.screen.fill((0, 0, 0))
        self.draw_wireframe()
        self.draw_info()
        pygame.display.flip()

    def handle_events(self):
        events = pygame.event.get()
        i = 0
        while i < len(events):
            event = events[i]

            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r:
                    self.reset_view()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button in [1, 3]:
                    self.mouse_pressed = True
                    self.last_mouse_pos = pygame.mouse.get_pos()
                    self.last_mouse_button = event.button
                elif event.button == 4:
                    self.scale *= 1.1
                elif event.button == 5:
                    self.scale *= 0.9

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button in [1, 3]:
                    self.mouse_pressed = False
                    self.last_mouse_pos = None
                    self.last_mouse_button = None

            elif event.type == pygame.MOUSEMOTION and self.mouse_pressed:
                if self.last_mouse_pos:
                    dx = event.pos[0] - self.last_mouse_pos[0]
                    dy = event.pos[1] - self.last_mouse_pos[1]

                    if self.last_mouse_button == 1:
                        self.rotation_y += dx * 0.01
                        self.rotation_x += dy * 0.01
                    elif self.last_mouse_button == 3:
                        self.offset_x += dx
                        self.offset_y += dy

                    self.last_mouse_pos = event.pos

            i += 1

        return True

    def run(self):
        while True:
            if not self.handle_events():
                break
            self.render()
            self.clock.tick(60)

        pygame.quit()


def main():
    if len(sys.argv) < 2:
        print("Usage: python fdf.py <map_file.fdf>")
        print("Example: python fdf.py maps/42.fdf")
        sys.exit(1)

    fdf = FdF(sys.argv[1])
    fdf.run()


if __name__ == "__main__":
    main()
