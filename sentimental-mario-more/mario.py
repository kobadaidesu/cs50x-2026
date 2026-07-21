from cs50 import get_int


while True:
    height = get_int("Height: ")

    if 1 <= height <= 8:
        break


for row in range(height):
    spaces = height - row - 1
    blocks = row + 1

    print(" " * spaces, end="")
    print("#" * blocks, end="")
    print("  ", end="")
    print("#" * blocks)
