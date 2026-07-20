#include <cs50.h>
#include <stdio.h>

int main(void)
{
    long number = get_long("Number: ");
    long temp = number;
    int length = 0;

    while (temp > 0)
    {
        temp = temp / 10;
        length++;
    }
    while (number > 0)
    {
        
    }
    printf("Length: %i\n", length);
}
