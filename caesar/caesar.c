#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

bool only_digits(string text);

int main(int argc, string argv[])
{
    // 引数は「プログラム名＋鍵」の2個でなければならない
    if (argc != 2)
    {
        printf("Usage: ./caesar key\n");
        return 1;
    }

    // 鍵に数字以外が含まれていたら終了
    if (!only_digits(argv[1]))
    {
        printf("Usage: ./caesar key\n");
        return 1;
    }

    // 文字列の鍵を整数へ変換
    int key = atoi(argv[1]);

    // 暗号化する文章を入力
    string plaintext = get_string("plaintext:  ");

    printf("ciphertext: ");

    for (int i = 0; plaintext[i] != '\0'; i++)
    {
        char character = plaintext[i];

        if (isupper(character))
        {
            // 大文字を0〜25へ変換
            int position = character - 'A';

            // keyだけ移動し、26を超えたら先頭へ戻す
            int encrypted_position = (position + key) % 26;

            // 0〜25を大文字へ戻して表示
            printf("%c", encrypted_position + 'A');
        }
        else if (islower(character))
        {
            // 小文字を0〜25へ変換
            int position = character - 'a';

            // keyだけ移動し、26を超えたら先頭へ戻す
            int encrypted_position = (position + key) % 26;

            // 0〜25を小文字へ戻して表示
            printf("%c", encrypted_position + 'a');
        }
        else
        {
            // 記号・数字・空白は変更しない
            printf("%c", character);
        }
    }

    printf("\n");
    return 0;
}

bool only_digits(string text)
{
    for (int i = 0; text[i] != '\0'; i++)
    {
        if (!isdigit(text[i]))
        {
            return false;
        }
    }

    return true;
}
