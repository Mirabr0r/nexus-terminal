def draw_graph(history, width=50, height=6, maximum=None):
    if width <= 0 or height <= 0:
        return []

    pixel_width = width * 2
    pixel_height = height * 4

    values = list(history)[-width:]

    if maximum is None:
        maximum = max(values, default=1)

    maximum = max(maximum, 1)

    # Create an empty pixel canvas
    canvas = [[0] * pixel_width for _ in range(pixel_height)]

    def set_pixel(x, y):
        if 0 <= x < pixel_width and 0 <= y < pixel_height:
            canvas[y][x] = 1

    previous = None

    # Align the latest measurements to the right
    start_x = (width - len(values)) * 2

    for index, value in enumerate(values):
        ratio = max(0, min(1, value / maximum))

        x = start_x + index * 2 + 1

        y = pixel_height - 1 - round(ratio * (pixel_height - 1))

        set_pixel(x, y)

        # Connect neighbouring measurements
        if previous is not None:
            px, py = previous

            steps = max(abs(x - px), abs(y - py), 1)

            for step in range(steps + 1):
                nx = round(px + (x - px) * step / steps)
                ny = round(py + (y - py) * step / steps)

                set_pixel(nx, ny)

        previous = (x, y)

    # Braille dot positions
    dot_map = [
        (0, 0, 1),
        (0, 1, 2),
        (0, 2, 4),
        (0, 3, 64),
        (1, 0, 8),
        (1, 1, 16),
        (1, 2, 32),
        (1, 3, 128),
    ]

    graph = []

    for row in range(height):
        line = ""

        for col in range(width):
            code = 0

            for dx, dy, bit in dot_map:
                px = col * 2 + dx
                py = row * 4 + dy

                if canvas[py][px]:
                    code |= bit

            if code:
                line += chr(0x2800 + code)
            else:
                line += " "

        graph.append(line)

    return graph


def graph_panel(title, history, current, width, height, formatter, maximum=None):

    values = list(history)

    peak = max(values, default=0)

    scale = peak if maximum is None else maximum
    scale = max(scale, 1)

    label_width = 13
    graph_width = width - label_width - 5

    graph = draw_graph(values, width=graph_width, height=height, maximum=scale)

    header = f" {title} | {formatter(current)} "

    header = header[: width - 2]

    lines = ["╭" + header + "─" * (width - len(header) - 2) + "╮"]

    for index, line in enumerate(graph):

        if index == 0:
            label = formatter(scale)

        elif index == height // 2 and height >= 3:
            fraction = 1 - index / (height - 1)
            label = formatter(scale * fraction)

        elif index == height - 1:
            label = formatter(0)

        else:
            label = ""

        label = label[:label_width]

        lines.append(f"│ {label:>{label_width}} {line} │")

    footer = f" Peak: {formatter(peak)} "
    footer = footer[: width - 2]

    lines.append("╰" + footer + "─" * (width - len(footer) - 2) + "╯")

    return lines
