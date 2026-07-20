#include <cs50.h>
#include <stdio.h>

int main(void)
{
    int height;

    // 1〜8が入力されるまで繰り返す
    do
    {
        height = get_int("Height: ");
    }
    while (height < 1 || height > 8);

    // 上から順番に各行を表示する
    for (int row = 1; row <= height; row++)
    {
        // // 左側の空白
        // for (int space = 0; space < row; space++)
        // {
        //     printf(" ");
        // }

        // 左側の#
        for (int hash = 0; hash < row; hash++)
        {
            printf("#");
        }

        // 中央の空白2個
        printf("  ");

        // 右側の#
        for (int hash = 0; hash < row; hash++)
        {
            printf("#");
        }

        // 次の行へ
        printf("\n");
    }
}
