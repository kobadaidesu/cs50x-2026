#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define BLOCK_SIZE 512

int main(int argc, char *argv[])
{
    // コマンドライン引数を確認する
    if (argc != 2)
    {
        printf("Usage: ./recover card.raw\n");
        return 1;
    }

    // メモリーカードのデータを開く
    FILE *card = fopen(argv[1], "r");

    if (card == NULL)
    {
        printf("Could not open %s.\n", argv[1]);
        return 1;
    }

    // 512バイト分のデータを保存する配列
    uint8_t buffer[BLOCK_SIZE];

    // 現在書き込んでいるJPEGファイル
    FILE *image = NULL;

    // JPEGファイルの番号
    int image_count = 0;

    // 000.jpg のようなファイル名を保存する
    char filename[8];

    // card.rawを512バイトずつ読み込む
    while (fread(buffer, 1, BLOCK_SIZE, card) == BLOCK_SIZE)
    {
        // JPEGの開始を表すバイト列か確認する
        bool is_jpeg_header =
            buffer[0] == 0xff &&
            buffer[1] == 0xd8 &&
            buffer[2] == 0xff &&
            (buffer[3] & 0xf0) == 0xe0;

        if (is_jpeg_header)
        {
            // すでにJPEGを書き込んでいる場合は閉じる
            if (image != NULL)
            {
                fclose(image);
            }

            // 000.jpg、001.jpgのような名前を作る
            sprintf(filename, "%03i.jpg", image_count);

            // 新しいJPEGファイルを開く
            image = fopen(filename, "w");

            if (image == NULL)
            {
                fclose(card);
                return 1;
            }

            image_count++;
        }

        // JPEGが見つかった後なら、現在のブロックを書き込む
        if (image != NULL)
        {
            fwrite(buffer, 1, BLOCK_SIZE, image);
        }
    }

    // 最後に開いていたJPEGを閉じる
    if (image != NULL)
    {
        fclose(image);
    }

    // メモリーカードのデータを閉じる
    fclose(card);

    return 0;
}
