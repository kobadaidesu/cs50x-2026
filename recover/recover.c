cat > recover.c <<'EOF'
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define BLOCK_SIZE 512

int main(int argc, char *argv[])
{
    // Check command-line arguments
    if (argc != 2)
    {
        printf("Usage: ./recover card.raw\n");
        return 1;
    }

    // Open the memory card
    FILE *card = fopen(argv[1], "rb");
    if (card == NULL)
    {
        printf("Could not open %s.\n", argv[1]);
        return 1;
    }

    uint8_t buffer[BLOCK_SIZE];
    FILE *image = NULL;
    int image_count = 0;
    char filename[8];

    // Read one 512-byte block at a time
    while (fread(buffer, sizeof(uint8_t), BLOCK_SIZE, card) == BLOCK_SIZE)
    {
        bool first_three_bytes =
            buffer[0] == 0xff && buffer[1] == 0xd8 && buffer[2] == 0xff;
        bool fourth_byte = (buffer[3] & 0xf0) == 0xe0;

        // Start a new JPEG
        if (first_three_bytes && fourth_byte)
        {
            if (image != NULL)
            {
                fclose(image);
            }

            sprintf(filename, "%03i.jpg", image_count);
            image = fopen(filename, "wb");

            if (image == NULL)
            {
                fclose(card);
                return 1;
            }

            image_count++;
        }

        // Write the current block after finding the first JPEG
        if (image != NULL)
        {
            fwrite(buffer, sizeof(uint8_t), BLOCK_SIZE, image);
        }
    }

    if (image != NULL)
    {
        fclose(image);
    }

    fclose(card);
    return 0;
}
EOF
