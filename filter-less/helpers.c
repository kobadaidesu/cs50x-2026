#include "helpers.h"

#include <math.h>

// Convert image to grayscale
void grayscale(int height, int width, RGBTRIPLE image[height][width])
{
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            int average = round(
                (image[row][column].rgbtRed +
                 image[row][column].rgbtGreen +
                 image[row][column].rgbtBlue) /
                3.0);

            image[row][column].rgbtRed = average;
            image[row][column].rgbtGreen = average;
            image[row][column].rgbtBlue = average;
        }
    }
}

// Convert image to sepia
void sepia(int height, int width, RGBTRIPLE image[height][width])
{
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            int original_red = image[row][column].rgbtRed;
            int original_green = image[row][column].rgbtGreen;
            int original_blue = image[row][column].rgbtBlue;

            int sepia_red = round(
                0.393 * original_red +
                0.769 * original_green +
                0.189 * original_blue);

            int sepia_green = round(
                0.349 * original_red +
                0.686 * original_green +
                0.168 * original_blue);

            int sepia_blue = round(
                0.272 * original_red +
                0.534 * original_green +
                0.131 * original_blue);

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

            image[row][column].rgbtRed = sepia_red;
            image[row][column].rgbtGreen = sepia_green;
            image[row][column].rgbtBlue = sepia_blue;
        }
    }
}

// Reflect image horizontally
void reflect(int height, int width, RGBTRIPLE image[height][width])
{
    for (int row = 0; row < height; row++)
    {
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

    // 元画像をコピーする
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            copy[row][column] = image[row][column];
        }
    }

    // 各ピクセルを周囲のピクセルの平均値にする
    for (int row = 0; row < height; row++)
    {
        for (int column = 0; column < width; column++)
        {
            int red_total = 0;
            int green_total = 0;
            int blue_total = 0;
            int count = 0;

            for (int row_offset = -1; row_offset <= 1; row_offset++)
            {
                for (int column_offset = -1; column_offset <= 1; column_offset++)
                {
                    int neighbor_row = row + row_offset;
                    int neighbor_column = column + column_offset;

                    if (neighbor_row >= 0 &&
                        neighbor_row < height &&
                        neighbor_column >= 0 &&
                        neighbor_column < width)
                    {
                        red_total += copy[neighbor_row][neighbor_column].rgbtRed;
                        green_total += copy[neighbor_row][neighbor_column].rgbtGreen;
                        blue_total += copy[neighbor_row][neighbor_column].rgbtBlue;
                        count++;
                    }
                }
            }

            image[row][column].rgbtRed =
                round((double) red_total / count);

            image[row][column].rgbtGreen =
                round((double) green_total / count);

            image[row][column].rgbtBlue =
                round((double) blue_total / count);
        }
    }
}tisi
