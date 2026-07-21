#include "helpers.h"

#include <math.h>

// Convert image to grayscale
void grayscale(int height, int width, RGBTRIPLE image[height][width])
{
    // Visit every pixel in the image
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            // Calculate the average of the red, green, and blue values
            int average = round((image[row][column].rgbtRed + image[row][column].rgbtGreen +
                                 image[row][column].rgbtBlue) /
                                3.0);

            // Set all three color values to the same average
            image[row][column].rgbtRed = average;
            image[row][column].rgbtGreen = average;
            image[row][column].rgbtBlue = average;
        }
    }
}

// Convert image to sepia
void sepia(int height, int width, RGBTRIPLE image[height][width])
{
    // Visit every pixel in the image
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            // Save the original color values before changing the pixel
            int original_red = image[row][column].rgbtRed;
            int original_green = image[row][column].rgbtGreen;
            int original_blue = image[row][column].rgbtBlue;

            // Calculate the new sepia color values
            int sepia_red =
                round(0.393 * original_red + 0.769 * original_green + 0.189 * original_blue);

            int sepia_green =
                round(0.349 * original_red + 0.686 * original_green + 0.168 * original_blue);

            int sepia_blue =
                round(0.272 * original_red + 0.534 * original_green + 0.131 * original_blue);

            // RGB values cannot be greater than 255
            if (sepia_red > 255)
            {
                sepia_red = 255;
            }

            if (sepia_green > 255)
            {
                sepia_green = 255;
            }

            if (sepia_blue > 255)
            {
                sepia_blue = 255;
            }

            // Store the new color values
            image[row][column].rgbtRed = sepia_red;
            image[row][column].rgbtGreen = sepia_green;
            image[row][column].rgbtBlue = sepia_blue;
        }
    }
}

// Reflect image horizontally
void reflect(int height, int width, RGBTRIPLE image[height][width])
{
    // Process every row
    for (int row = 0; row < height; row++)
    {
        // Swap pixels from the left and right sides
        for (int column = 0; column < width / 2; column++)
        {
            RGBTRIPLE temporary = image[row][column];

            image[row][column] = image[row][width - 1 - column];
            image[row][width - 1 - column] = temporary;
        }
    }
}

// Blur image
void blur(int height, int width, RGBTRIPLE image[height][width])
{
    RGBTRIPLE copy[height][width];

    // Copy the original image so calculations do not use edited pixels
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            copy[row][column] = image[row][column];
        }
    }

    // Calculate a blurred value for every pixel
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            int red_total = 0;
            int green_total = 0;
            int blue_total = 0;
            int count = 0;

            // Examine the current pixel and its surrounding pixels
            for (int row_offset = -1; row_offset <= 1; row_offset++)
            {
                for (int column_offset = -1; column_offset <= 1; column_offset++)
                {
                    int neighbor_row = row + row_offset;
                    int neighbor_column = column + column_offset;

                    // Ignore positions outside the image
                    if (neighbor_row >= 0 && neighbor_row < height && neighbor_column >= 0 &&
                        neighbor_column < width)
                    {
                        red_total += copy[neighbor_row][neighbor_column].rgbtRed;
                        green_total += copy[neighbor_row][neighbor_column].rgbtGreen;
                        blue_total += copy[neighbor_row][neighbor_column].rgbtBlue;
                        count++;
                    }
                }
            }

            // Set the pixel to the average color of its valid neighbors
            image[row][column].rgbtRed = round((double) red_total / count);
            image[row][column].rgbtGreen = round((double) green_total / count);
            image[row][column].rgbtBlue = round((double) blue_total / count);
        }
    }
}
