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

    // Open the memory card file
    FILE *card = fopen(argv[1], "rb");

    if (card == NULL)
    {
        printf("Could not open %s.\n", argv[1]);
        return 1;
    }

    // Store one 512-byte block
    uint8_t buffer[BLOCK_SIZE];

    // Store the currently open JPEG file
    FILE *image = NULL;

    // Count recovered JPEG files
    int image_count = 0;

    // Store filenames such as 000.jpg
    char filename[8];

    // Read the memory card one block at a time
    while (fread(buffer, 1, BLOCK_SIZE, card) == BLOCK_SIZE)
    {
        // Check whether the block begins with a JPEG header
        bool is_jpeg_header = buffer[0] == 0xff && buffer[1] == 0xd8 && buffer[2] == 0xff &&　
                          　   (buffer[3] & 0xf0) == 0xe0;

        if (is_jpeg_header)
        {
            // Close the previous JPEG before starting a new one
            if (image != NULL)
            {
                fclose(image);
            }

            // Create a filename such as 000.jpg or 001.jpg
            sprintf(filename, "%03i.jpg", image_count);

            // Open a new JPEG file
            image = fopen(filename, "wb");

            if (image == NULL)
            {
                fclose(card);
                return 1;
            }

            image_count++;
        }

        // Write blocks only after the first JPEG has been found
        if (image != NULL)
        {
            fwrite(buffer, 1, BLOCK_SIZE, image);
        }
    }

    // Close the last JPEG file
    if (image != NULL)
    {
        fclose(image);
    }

    // Close the memory card file
    fclose(card);

    return 0;
}
