from time import sleep
dice_faces = {
    1: [
        "┌───────┐",
        "│       │",
        "│   ●   │",
        "│       │",
        "└───────┘",
    ],
    2: [
        "┌───────┐",
        "│ ●     │",
        "│       │",
        "│     ● │",
        "└───────┘",
    ],
    3: [
        "┌───────┐",
        "│ ●     │",
        "│   ●   │",
        "│     ● │",
        "└───────┘",
    ],
    4: [
        "┌───────┐",
        "│ ●   ● │",
        "│       │",
        "│ ●   ● │",
        "└───────┘",
    ],
    5: [
        "┌───────┐",
        "│ ●   ● │",
        "│   ●   │",
        "│ ●   ● │",
        "└───────┘",
    ],
    6: [
        "┌───────┐",
        "│ ●   ● │",
        "│ ●   ● │",
        "│ ●   ● │",
        "└───────┘",
    ],
}

dice_faces_2 = {
        1: ["┌───────┐", "│       │", "│   ●   │", "│       │", "└───────┘"],
        2: ["┌───────┐", "│ ●     │", "│       │", "│     ● │", "└───────┘"],
        3: ["┌───────┐", "│ ●     │", "│   ●   │", "│     ● │", "└───────┘"],
        4: ["┌───────┐", "│ ●   ● │", "│       │", "│ ●   ● │", "└───────┘"],
        5: ["┌───────┐", "│ ●   ● │", "│   ●   │", "│ ●   ● │", "└───────┘"],
        6: ["┌───────┐", "│ ●   ● │", "│ ●   ● │", "│ ●   ● │", "└───────┘"],
    }

def print_dice(numbers: list[int]):
    rows = len(next(iter(dice_faces_2.values())))
    for r in range(rows):
        line = ""
        for num in numbers:
            line += dice_faces_2[num][r] + "  "
        print(line)
print_dice([1, 2, 3, 4, 5, 6])

def print_dice_with_delay(numbers: list[int], delay: float = 0.5):
    rows = len(next(iter(dice_faces.values())))
    result = [""] * rows  

    for num in numbers:
        for r in range(rows):
            result[r] += dice_faces[num][r] + "  "
        for line in result:
            print(line)
        sleep(delay)

print_dice_with_delay([1, 2, 3, 4, 5, 6], delay=0.5)

