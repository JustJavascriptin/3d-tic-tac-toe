import math
import pyray as pr

# --- Game state ---
# 0 = Empty, 1 = Player X (Blue), 2 = Player O (Red)
FACE_NAMES = ["FRONT", "BACK", "LEFT", "RIGHT", "TOP", "BOTTOM"]

board = {face: [[0, 0, 0] for _ in range(3)] for face in FACE_NAMES}

current_player = 1
winner = 0
game_over = False
CUBE_SIZE = 3.0


def reset_game():
    global board, current_player, winner, game_over
    board = {face: [[0, 0, 0] for _ in range(3)] for face in FACE_NAMES}
    current_player = 1
    winner = 0
    game_over = False


def get_3d_position(face, row, col):
    """Convert a face position into a point on the cube surface."""
    offset_x = (col - 1) * 1.0
    offset_y = (1 - row) * 1.0
    offset_z = (col - 1) * 1.0

    if face == "FRONT":
        return pr.Vector3(offset_x, offset_y, 1.55)
    if face == "BACK":
        return pr.Vector3(-offset_x, offset_y, -1.55)
    if face == "LEFT":
        return pr.Vector3(-1.55, offset_y, -offset_z)
    if face == "RIGHT":
        return pr.Vector3(1.55, offset_y, offset_z)
    if face == "TOP":
        return pr.Vector3(offset_x, 1.55, -offset_y)
    if face == "BOTTOM":
        return pr.Vector3(offset_x, -1.55, offset_y)
    return pr.Vector3(0, 0, 0)


def check_face_click(ray):
    """Use the cube bounding box to identify the clicked face and its row/col position."""
    cube_box = pr.BoundingBox(pr.Vector3(-1.5, -1.5, -1.5), pr.Vector3(1.5, 1.5, 1.5))
    collision = pr.get_ray_collision_box(ray, cube_box)
    if not collision.hit:
        return None

    hit_point = collision.point
    normal = collision.normal

    if abs(normal.z) > 0.9:
        face_name = "FRONT" if normal.z > 0 else "BACK"
    elif abs(normal.x) > 0.9:
        face_name = "RIGHT" if normal.x > 0 else "LEFT"
    else:
        face_name = "TOP" if normal.y > 0 else "BOTTOM"

    if face_name in ["FRONT", "BACK"]:
        if face_name == "FRONT":
            col = int(math.floor((hit_point.x + 1.5) / 1.0))
        else:
            col = int(math.floor((-hit_point.x + 1.5) / 1.0))
        row = int(math.floor((1.5 - hit_point.y) / 1.0))
    elif face_name in ["LEFT", "RIGHT"]:
        col = int(math.floor((hit_point.z + 1.5) / 1.0))
        row = int(math.floor((1.5 - hit_point.y) / 1.0))
    elif face_name == "TOP":
        col = int(math.floor((hit_point.x + 1.5) / 1.0))
        row = int(math.floor((hit_point.z + 1.5) / 1.0))
    else:
        col = int(math.floor((hit_point.x + 1.5) / 1.0))
        row = int(math.floor((1.5 - hit_point.z) / 1.0))

    row = max(0, min(2, row))
    col = max(0, min(2, col))
    return face_name, row, col


def get_cell_point(face, row, col):
    """Convert a face cell into a point on the cube surface."""
    x = col - 1
    y = 1 - row

    if face == "FRONT":
        return (x, y, 1)
    if face == "BACK":
        return (x, y, -1)
    if face == "RIGHT":
        return (1, y, -x)
    if face == "LEFT":
        return (-1, y, x)
    if face == "TOP":
        return (x, 1, y)
    if face == "BOTTOM":
        return (x, -1, y)
    return (0, 0, 0)


def get_neighbors(face, row, col):
    """Return cells that are touching this cell on the cube surface."""
    point = get_cell_point(face, row, col)
    neighbors = []

    for other_face in FACE_NAMES:
        for other_row in range(3):
            for other_col in range(3):
                other_point = get_cell_point(other_face, other_row, other_col)
                if (other_face, other_row, other_col) == (face, row, col):
                    continue

                distance = sum(abs(a - b) for a, b in zip(point, other_point))
                if distance == 0 or distance == 1:
                    neighbors.append((other_face, other_row, other_col))

    return neighbors


def check_winner(player):
    """Check for a connected chain of 6 or more pieces touching on the cube."""
    visited = set()

    for face in FACE_NAMES:
        for row in range(3):
            for col in range(3):
                cell = (face, row, col)
                if board[face][row][col] != player or cell in visited:
                    continue

                stack = [cell]
                visited.add(cell)
                count = 0

                while stack:
                    current = stack.pop()
                    count += 1

                    for neighbor in get_neighbors(*current):
                        if board[neighbor[0]][neighbor[1]][neighbor[2]] == player and neighbor not in visited:
                            visited.add(neighbor)
                            stack.append(neighbor)

                if count >= 6:
                    return True

    return False


def make_move(face, row, col):
    global current_player, winner, game_over
    if game_over or board[face][row][col] != 0:
        return

    board[face][row][col] = current_player

    if check_winner(current_player):
        winner = current_player
        game_over = True
    else:
        current_player = 2 if current_player == 1 else 1


def main():
    global current_player, winner, game_over
    pr.init_window(1000, 700, "3D Tic-Tac-Toe")

    camera = pr.Camera3D()
    camera.target = pr.Vector3(0.0, 0.0, 0.0)
    camera.up = pr.Vector3(0.0, 1.0, 0.0)
    camera.fovy = 45.0
    camera.projection = pr.CAMERA_PERSPECTIVE

    angle_horizontal, angle_vertical, radius = 0.5, 0.4, 9.0
    pr.set_target_fps(60)

    while not pr.window_should_close():
        if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
            delta = pr.get_mouse_delta()
            angle_horizontal -= delta.x * 0.007
            angle_vertical += delta.y * 0.007
            angle_vertical = max(-math.pi / 2.2, min(math.pi / 2.2, angle_vertical))

        camera.position.x = radius * math.cos(angle_vertical) * math.sin(angle_horizontal)
        camera.position.y = radius * math.sin(angle_vertical)
        camera.position.z = radius * math.cos(angle_vertical) * math.cos(angle_horizontal)

        if pr.is_key_pressed(pr.KEY_R):
            reset_game()

        if not game_over and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT):
            ray = pr.get_screen_to_world_ray(pr.get_mouse_position(), camera)
            clicked_slot = check_face_click(ray)
            if clicked_slot:
                face, row, col = clicked_slot
                make_move(face, row, col)

        pr.begin_drawing()
        pr.clear_background(pr.DARKGRAY)

        pr.begin_mode_3d(camera)

        pr.draw_cube(pr.Vector3(0, 0, 0), CUBE_SIZE, CUBE_SIZE, CUBE_SIZE, pr.BLACK)

        for x_offset in [-0.5, 0.5]:
            pr.draw_cube(pr.Vector3(x_offset, 0, 1.51), 0.04, 3.0, 0.01, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(x_offset, 0, -1.51), 0.04, 3.0, 0.01, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(1.51, 0, x_offset), 0.01, 3.0, 0.04, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(-1.51, 0, x_offset), 0.01, 3.0, 0.04, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(x_offset, 1.51, 0), 0.04, 0.01, 3.0, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(x_offset, -1.51, 0), 0.04, 0.01, 3.0, pr.RAYWHITE)

        for y_offset in [-0.5, 0.5]:
            pr.draw_cube(pr.Vector3(0, y_offset, 1.51), 3.0, 0.04, 0.01, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(0, y_offset, -1.51), 3.0, 0.04, 0.01, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(1.51, y_offset, 0), 0.01, 0.04, 3.0, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(-1.51, y_offset, 0), 0.01, 0.04, 3.0, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(0, 1.51, y_offset), 3.0, 0.01, 0.04, pr.RAYWHITE)
            pr.draw_cube(pr.Vector3(0, -1.51, y_offset), 3.0, 0.01, 0.04, pr.RAYWHITE)

        for face, matrix in board.items():
            for row in range(3):
                for col in range(3):
                    token = matrix[row][col]
                    if token == 0:
                        continue

                    pos = get_3d_position(face, row, col)
                    if token == 1:
                        pr.draw_sphere(pos, 0.3, pr.BLUE)
                    elif token == 2:
                        up_vec = pr.Vector3(pos.x * 1.1, pos.y * 1.1, pos.z * 1.1)
                        if face in ["TOP", "BOTTOM"]:
                            up_vec = pr.Vector3(pos.x, pos.y * 1.25, pos.z)
                        if face in ["FRONT", "BACK"]:
                            up_vec = pr.Vector3(pos.x, pos.y, pos.z * 1.25)
                        if face in ["LEFT", "RIGHT"]:
                            up_vec = pr.Vector3(pos.x * 1.25, pos.y, pos.z)
                        pr.draw_cylinder_ex(pos, up_vec, 0.25, 0.25, 12, pr.RED)

        pr.end_mode_3d()

        pr.draw_rectangle(10, 10, 420, 140, pr.fade(pr.BLACK, 0.5))
        pr.draw_text("CONTROLS:", 20, 20, 16, pr.GOLD)
        pr.draw_text("- Hold Left Click & Drag: Rotate Camera", 20, 45, 16, pr.LIGHTGRAY)
        pr.draw_text("- Right Click a face square: Place Piece", 20, 70, 16, pr.LIGHTGRAY)
        pr.draw_text("- Press R: Restart Game", 20, 95, 16, pr.LIGHTGRAY)

        if winner != 0:
            winner_text = f"PLAYER {winner} WINS!"
            pr.draw_text(winner_text, 20, 120, 20, pr.GOLD)
        else:
            turn_text = "PLAYER X Turn (Blue)" if current_player == 1 else "PLAYER O Turn (Red)"
            turn_color = pr.BLUE if current_player == 1 else pr.RED
            pr.draw_text(turn_text, 20, 120, 18, turn_color)

        pr.end_drawing()

    pr.close_window()


if __name__ == "__main__":
    main()
