#include <cs50.h>
#include <stdio.h>

void decision_card(int sum)
{

    if (sum % 10 != 0)
        printf("INVALID\n");
    else if (length == 15 && (first_two == 34 || first_two == 37))
        printf("AMEX\n");
    else if (length == 16 && first_two >= 51 && first_two <= 55)
        printf("MASTERCARD\n");
    else if ((length == 13 || length == 16) && first_digit == 4)
        printf("VISA\n");
    else
        printf("INVALID\n");
}
int main(void)
{
    long number = get_long("Number: ");
    long temp = number;
    int length = 0;
    int sum = 0;

    while (temp > 0)
    {
        temp = temp / 10;
        length++;
    }
    while (number > 0)
    {
        mod = number % 10
        number = number / 10
        sum += mod * 2
    }
    void decision_card(sum);
    return 0;
}


