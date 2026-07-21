from cs50 import get_string


number = get_string("Number: ")

total = 0

# 右端から順番に数字を調べる
for index, character in enumerate(reversed(number)):
    digit = int(character)

    # 右から2番目、4番目、6番目…を2倍する
    if index % 2 == 1:
        digit *= 2

        # 2桁になった場合は各桁を足す
        total += digit // 10
        total += digit % 10
    else:
        total += digit

# Luhnのアルゴリズムを通らなければ無効
if total % 10 != 0:
    print("INVALID")

# American Express
elif len(number) == 15 and number[:2] in ["34", "37"]:
    print("AMEX")

# MasterCard
elif len(number) == 16 and 51 <= int(number[:2]) <= 55:
    print("MASTERCARD")

# Visa
elif len(number) in [13, 16] and number[0] == "4":
    print("VISA")

else:
    print("INVALID")
