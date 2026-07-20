#include <cs50.h>
#include <stdio.h>
//luhn algorithm, checke sum 
void decision_card(long number, int sum);

void decision_card(long number, int sum)
{
    long temp = number;
    int length = 0;

    // 桁数を数える
    while (temp > 0)
    {
        temp /= 10;
        length++;
    }

    // 先頭2桁を取得する
    temp = number;

    while (temp >= 100)
    {
        temp /= 10;
    }

    int first_two = temp;
    int first_digit = first_two / 10;

    if (sum % 10 != 0)
    {
        printf("INVALID\n");
    }
    else if (length == 15 && (first_two == 34 || first_two == 37))
    {
        printf("AMEX\n");
    }
    else if (length == 16 && first_two >= 51 && first_two <= 55)
    {
        printf("MASTERCARD\n");
    }
    else if ((length == 13 || length == 16) && first_digit == 4)
    {
        printf("VISA\n");
    }
    else
    {
        printf("INVALID\n");
    }
}

int main(void)
{
    long number = get_long("Number: ");
    long temp = number;
    int sum = 0;
    int position = 1;

    while (temp > 0)
    {
        int digit = temp % 10;
        temp /= 10;

        // 右から偶数番目の数字を2倍する
        if (position % 2 == 0)
        {
            int product = digit * 2;

            // 12なら1 + 2として加算
            sum += product / 10;
            sum += product % 10;
        }
        else
        {
            // 右端、右から3番目などはそのまま加算
            sum += digit;
        }

        position++;
    }

    decision_card(number, sum);

    return 0;
}
