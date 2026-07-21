from cs50 import get_string


text = get_string("Text: ")

letters = 0
words = 1
sentences = 0

for character in text:
    if character.isalpha():
        letters += 1
    elif character == " ":
        words += 1
    elif character in [".", "!", "?"]:
        sentences += 1

letters_per_100_words = letters / words * 100
sentences_per_100_words = sentences / words * 100

index = round(
    0.0588 * letters_per_100_words
    - 0.296 * sentences_per_100_words
    - 15.8
)

if index < 1:
    print("Before Grade 1")
elif index >= 16:
    print("Grade 16+")
else:
    print(f"Grade {index}")
