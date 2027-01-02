"""English requests for separately supplied, ordered pairs of arguments."""

TRAIN: dict[int, list[str]] = {
    0: [
        "Add the two numbers.",
        "What is their sum?",
    ],
    1: [
        "Multiply the numbers together.",
        "Find the product of these values.",
    ],
    2: [
        "Add the numbers and double the result.",
        "Find the perimeter of a rectangle with these side lengths.",
    ],
    3: [
        "Convert these hours and minutes to minutes.",
        "Multiply the first number by sixty and add the second.",
    ],
    4: [
        "Square the first number, then add the second.",
        "Multiply the first value by itself and increase the result by the other value.",
    ],
    5: [
        "Triple the first number and add twice the second.",
        "Find the total cost of three items at the first price and two at the second.",
    ],
    6: [
        "Multiply the two numbers and add the first number to the product.",
        "Increase the second value by one, then multiply it by the first.",
    ],
    7: [
        "Choose the larger number.",
        "Find the maximum of these values.",
    ],
    8: [
        "Join the words in the given order without a space.",
        "Attach the second word directly to the end of the first.",
    ],
    9: [
        "Join the words in reverse order without a space.",
        "Put the second word immediately before the first with no gap.",
    ],
    10: [
        "Join the first letter of each word in order, keeping the letters lowercase.",
        "Write the two initials together in lowercase, first word first.",
    ],
    11: [
        "Join the first two letters of the first word to the last two of the second.",
        "Start with the opening pair of letters from the first word and append the final pair from the second.",
    ],
    12: [
        "Spell the first word backwards.",
        "Reverse the letters of the first word only and return that word.",
    ],
    13: [
        "Pick the longer word.",
        "Which word contains more letters?",
    ],
}

TEST: dict[int, list[str]] = {
    0: [
        "How much do these amounts come to altogether?",
        "Give me the total of both values.",
    ],
    1: [
        "What is the first number times the second?",
        "Calculate the area of a rectangle with these dimensions.",
    ],
    2: [
        "What is twice the sum of these numbers?",
        "Double each amount and tell me the combined total.",
    ],
    3: [
        "The first amount is in hours and the second in minutes. How many minutes is that altogether?",
        "Give the total in seconds for a duration expressed in minutes followed by seconds.",
    ],
    4: [
        "Add the second value to the square of the first.",
        "Take the first number to the second power, then increase it by the other number.",
    ],
    5: [
        "What is three times the first value plus double the second?",
        "Count the first amount three times and the second twice. What is the total?",
    ],
    6: [
        "Add the first value to the product of both values.",
        "How much is the first number times the quantity one greater than the second?",
    ],
    7: [
        "Which of the two numbers is greater?",
        "Return the higher value.",
    ],
    8: [
        "Write the first word followed by the second as a single string.",
        "Place the words side by side as given, leaving no gap between them.",
    ],
    9: [
        "Swap the two words and write them together without spaces.",
        "Append the first word directly to the second.",
    ],
    10: [
        "Take the opening letter of the first word and append the opening letter of the second, both in lowercase.",
        "Read off each word's first letter from left to right as one lowercase string.",
    ],
    11: [
        "Combine the first word's two-letter prefix with the second word's two-letter suffix, in that order.",
        "Write the first two letters of the first word immediately followed by the closing two letters of the second.",
    ],
    12: [
        "Read the first word from right to left and give just that spelling.",
        "Return only the first word with its letters in reverse order.",
    ],
    13: [
        "Give me the word with the greater character count.",
        "Compare the lengths and return whichever word is longest.",
    ],
}
