-- Keep a log of any SQL queries you execute as you solve the mystery.

-- Find the crime scene report for the theft.
SELECT *
FROM crime_scene_reports
WHERE year = 2025
  AND month = 7
  AND day = 28
  AND street = 'Humphrey Street';

-- Read interviews that mention the bakery.
SELECT name, transcript
FROM interviews
WHERE year = 2025
  AND month = 7
  AND day = 28
  AND transcript LIKE '%bakery%';

-- Find people who left the bakery within ten minutes,
-- withdrew money from the Leggett Street ATM,
-- and made a phone call lasting less than one minute.
SELECT name, phone_number, passport_number, license_plate
FROM people
WHERE license_plate IN
(
    SELECT license_plate
    FROM bakery_security_logs
    WHERE year = 2025
      AND month = 7
      AND day = 28
      AND hour = 10
      AND minute BETWEEN 15 AND 25
      AND activity = 'exit'
)
AND phone_number IN
(
    SELECT caller
    FROM phone_calls
    WHERE year = 2025
      AND month = 7
      AND day = 28
      AND duration < 60
)
AND id IN
(
    SELECT person_id
    FROM bank_accounts
    WHERE account_number IN
    (
        SELECT account_number
        FROM atm_transactions
        WHERE year = 2025
          AND month = 7
          AND day = 28
          AND atm_location = 'Leggett Street'
          AND transaction_type = 'withdraw'
    )
);

-- Find the earliest flight leaving Fiftyville on July 29.
SELECT flights.id, flights.hour, flights.minute, airports.city AS destination
FROM flights
JOIN airports ON flights.destination_airport_id = airports.id
WHERE flights.origin_airport_id =
(
    SELECT id
    FROM airports
    WHERE city = 'Fiftyville'
)
AND flights.year = 2025
AND flights.month = 7
AND flights.day = 29
ORDER BY flights.hour, flights.minute
LIMIT 1;

-- Determine which suspect was on the earliest flight.
SELECT people.name, people.passport_number
FROM people
JOIN passengers ON people.passport_number = passengers.passport_number
WHERE passengers.flight_id =
(
    SELECT id
    FROM flights
    WHERE origin_airport_id =
    (
        SELECT id
        FROM airports
        WHERE city = 'Fiftyville'
    )
    AND year = 2025
    AND month = 7
    AND day = 29
    ORDER BY hour, minute
    LIMIT 1
)
AND people.name IN ('Diana', 'Bruce');

-- Find the person Bruce called for less than one minute.
SELECT name
FROM people
WHERE phone_number =
(
    SELECT receiver
    FROM phone_calls
    WHERE year = 2025
      AND month = 7
      AND day = 28
      AND caller =
      (
          SELECT phone_number
          FROM people
          WHERE name = 'Bruce'
      )
      AND duration < 60
);
