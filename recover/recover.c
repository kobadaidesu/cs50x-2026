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

    // Store one block from the memory card
    uint8_t buffer[BLOCK_SIZE];

    // Currently open JPEG file
    FILE *image = NULL;

    // Number of recovered images
    int image_count = 0;

    // Filename such as 000.jpg
    char filename[8];

    // Read the memory card one block at a time
    while (fread(buffer, sizeof(uint8_t), BLOCK_SIZE, card) == BLOCK_SIZE)
    {
        // Check whether this block starts a JPEG
        bool is_jpeg_header = buffer[0] == 0xff && buffer[1] == 0xd8 && buffer[2] == 0xff &&
+                               (buffer[3] & 0xf0) == 0xe0;
        if (is_jpeg_header)
        {
            // Close the previous JPEG
            if (image != NULL)
            {
                fclose(image);
            }

            // Create the next filename
            sprintf(filename, "%03i.jpg", image_count);

            // Open a new JPEG
            image = fopen(filename, "wb");
            if (image == NULL)
            {
                fclose(card);
                return 1;
            }

            image_count++;
        }

        // Write the block after the first JPEG is found
        if (image != NULL)
        {
            fwrite(buffer, sizeof(uint8_t), BLOCK_SIZE, image);
        }
    }

    // Close the final JPEG
    if (image != NULL)
    {
        fclose(image);
    }

    // Close the memory card
    fclose(card);

    return 0;
}
