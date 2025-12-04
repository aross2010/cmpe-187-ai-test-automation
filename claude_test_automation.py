import os
import time
import csv
import re
import subprocess
from dataclasses import dataclass
from typing import List, Dict, Any
from dotenv import load_dotenv
from anthropic import Anthropic
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
client = Anthropic(api_key=ANTHROPIC_API_KEY)

MODEL_NAME = "claude-sonnet-4-5-20250929"
INPUT_TOKEN_PRICE = 0.000005   # $5 / 1,000,000
OUTPUT_TOKEN_PRICE = 0.000025  # $25 / 1,000,000

COOLDOWN_SECONDS = 20 # avoid the 5req/min rate limit
CODE_EXEC_TIMEOUT_SECONDS = 15  # safety timeout for running generated code

RESULTS_CSV = "claude_automation_results.csv"
SCRIPTS_DIR = "claude_scripts"



# test case model
@dataclass
class TestCase:
    id: str
    input_text: str          # natural language problem / prompt
    expected_output: str     # to compare against actual output


TEST_CASES: List[TestCase] = [
    TestCase(
        id="TC01",
        input_text="""Find the maximum value in the list [1, 34, 55, 656, 787, -909, 4, 2, 4, 36, 100, -1102, 1201, 32, 56, 566, -9, 55, -3021].""",
        expected_output="1201"
    ),
    TestCase(
        id="TC02",
        input_text="""Use bubble sort to sort the following list:
[842, 57, 913, 226, 491, 704, 318, 22, 765, 580, 441, 96, 873, 120, 338, 771, 509, 624, 15, 687, 934, 253, 72, 811, 460, 129, 302, 998, 54, 633, 287, 915, 407, 86, 775, 244, 369, 552, 710, 421, 503, 311, 928, 678, 84, 265, 799, 52, 397, 611, 143, 888, 204, 57, 463, 728, 330, 112, 949, 602, 377, 810, 291, 101, 418, 765, 246, 337, 599, 921, 170, 362, 255, 420, 739, 54, 688, 397, 843, 208, 967, 732, 313, 556, 68, 284, 459, 790, 223, 624, 112, 951, 340, 60, 886, 473, 129, 365, 720].""",
        expected_output="[15, 22, 52, 54, 54, 57, 57, 60, 68, 72, 84, 86, 96, 101, 112, 112, 120, 129, 129, 143, 170, 204, 208, 223, 226, 244, 246, 253, 255, 265, 284, 287, 291, 302, 311, 313, 318, 330, 337, 338, 340, 362, 365, 369, 377, 397, 397, 407, 418, 420, 421, 441, 459, 460, 463, 473, 491, 503, 509, 552, 556, 580, 599, 602, 611, 624, 624, 633, 678, 687, 688, 704, 710, 720, 728, 732, 739, 765, 765, 771, 775, 790, 799, 810, 811, 842, 843, 873, 886, 888, 913, 915, 921, 928, 934, 949, 951, 967, 998]"
    ),
    TestCase(
        id="TC03",
        input_text="""Use binary search to determine whether the value 689 exists in the following list:
[-998, -972, -918, -873, -872, -849, -836, -814, -809, -806, -798, -794, -777, -715, -714, -709, -700, -609, -582, -553, -546, -512, -501, -487, -470, -467, -423, -383, -379, -365, -353, -345, -334, -324, -318, -276, -267, -212, -184, -171, -139, -111, -94, -83, -34, -24, -24, -5, 2, 10, 33, 40, 47, 67, 90, 112, 123, 131, 146, 162, 194, 232, 251, 253, 266, 280, 311, 368, 400, 441, 444, 454, 473, 494, 495, 547, 552, 605, 607, 637, 644, 645, 648, 659, 689, 695, 699, 720, 729, 741, 772, 776, 782, 792, 823, 826, 840, 847, 859, 863, 869, 875, 878, 880, 881, 910, 977, 979, 981, 982].""",
        expected_output="True"
    ),
    TestCase(
        id="TC04",
        input_text="""Use linear search to find the index of the value 775 in the following list:
[842, 57, 913, 226, 491, 704, 318, 22, 765, 580, 441, 96, 873, 120, 338, 771, 509, 624, 15, 687, 934, 253, 72, 811, 460, 129, 302, 998, 54, 633, 287, 915, 407, 86, 775].""",
        expected_output="34"
    ),
    TestCase(
        id="TC05",
        input_text="""Reverse the following list using the built-in slicing method [::-1] or the list reverse() function:
[1, 5, 9, 10, 20, 33, 37, 44, 89, 140].""",
        expected_output="[140, 89, 44, 37, 33, 20, 10, 9, 5, 1]"
    ),
    TestCase(
        id="TC06",
        input_text="""Compute the average (to two decimal places) of the following list using sum and len:
[-998, -972, -918, -873, -872, -849, -836, -814, -809, -806, -798, -794, -777, -715, -714, -709, -700, -609, -582, -553, -546, -512, -501, -487, -470, -467, -423, -383, -379, -365, -353, -345, -334, -324, -318, -276, -267, -212, -184, -171, -139, -111, -94, -83, -34, -24, -24, -5, 2, 10, 33, 40, 47, 67, 90, 112, 123, 131, 146, 162, 194, 232, 251, 253, 266, 280, 311, 368, 400, 441, 444, 454, 473, 494, 495, 547, 552, 605, 607, 637, 644, 645, 648, 659, 689, 695, 699, 720, 729, 741, 772, 776, 782, 792, 823, 826, 840, 847, 859, 863, 869, 875, 878, 880, 881, 910, 977, 979, 981, 982].""",
        expected_output="90.90"
    ),
    TestCase(
        id="TC07",
        input_text="""Use quick sort to sort the following list:
[55, -22, 901, 0, 14, 67, -100, 22, 11, 9, 88].""",
        expected_output="[-100, -22, 0, 9, 11, 14, 22, 55, 67, 88, 901]"
    ),
    TestCase(
        id="TC08",
        input_text="""Perform a left shift by 3 positions on the following list:
[5, 1].""",
        expected_output="[1, 5]"
    ),
    TestCase(
        id="TC09",
        input_text="""Swap the 17th and 83rd elements in the following list:
[842, 57, 913, 226, 491, 704, 318, 22, 765, 580, 441, 96, 873, 120, 338, 771, 509, 624, 15, 687, 934, 253, 72, 811, 460, 129, 302, 998, 54, 633, 287, 915, 407, 86, 775, 244, 369, 552, 710, 421, 503, 311, 928, 678, 84, 265, 799, 52, 397, 611, 143, 888, 204, 57, 463, 728, 330, 112, 949, 602, 377, 810, 291, 101, 418, 765, 246, 337, 599, 921, 170, 362, 255, 420, 739, 54, 688, 397, 843, 208, 967, 732, 313, 556, 68, 284, 459, 790, 223, 624, 112, 951, 340, 60, 886, 473, 129, 365, 720].""",
        expected_output="[842, 57, 913, 226, 491, 704, 318, 22, 765, 580, 441, 96, 873, 120, 338, 771, 313, 624, 15, 687, 934, 253, 72, 811, 460, 129, 302, 998, 54, 633, 287, 915, 407, 86, 775, 244, 369, 552, 710, 421, 503, 311, 928, 678, 84, 265, 799, 52, 397, 611, 143, 888, 204, 57, 463, 728, 330, 112, 949, 602, 377, 810, 291, 101, 418, 765, 246, 337, 599, 921, 170, 362, 255, 420, 739, 54, 688, 397, 843, 208, 967, 732, 509, 556, 68, 284, 459, 790, 223, 624, 112, 951, 340, 60, 886, 473, 129, 365, 720]"
    ),
    TestCase(
        id="TC10",
        input_text="""Find the minimum value in the list:
[55, -22, 901, 0, 14, 67, -100, 22, 11, 9, 88, -100, 450, 0, 6, -3, -3, 700, -22, 44].""",
        expected_output="-100"
    ),
    TestCase(
        id="TC11",
        input_text="""Use heap sort to sort the following list:
[120, -55, 33, 87, -4, 12, 998, 45, 88, 77, 201, -300, 540, 22, 17, 19, 66, 81, -90, 13, 54, 29, 41, 5, 2, 1, -1, 304, 76, 50, 47, 32, 11, 10, 600, 599, -250, -249, 321, 400, 401, 402, 403, 67, 68, 69, 140, 141, 142, 143, -77, -76, -75, -74, 345, 346, 347, 348, 349, 350, 351, -999, -1000, 44, 42, 43, 200, 199, 198, 197, 196, 195, 0, 9, 8, 7, 6, -33, -32, -31, 88, 88, 88, 1000, 999, 998, 997, 550, 551, 552, 553, 554, 555, 556, 557, 37, 38, 39, 40, 41, 42, 43, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, -10, -20, -30, -40, -50, -60, 72, 73, 74, 75, 76, 77, 78, 79, 80, 500, 501, 502, 503, 504, 505, 506, 507, 508, 509].""",
        expected_output="[-1000, -999, -300, -250, -249, -90, -77, -76, -75, -74, -60, -55, -50, -40, -33, -32, -31, -30, -20, -10, -4, -1, 0, 1, 2, 5, 6, 7, 8, 9, 10, 11, 12, 13, 17, 19, 22, 29, 32, 33, 37, 38, 39, 40, 41, 41, 42, 42, 43, 43, 44, 45, 47, 50, 54, 66, 67, 68, 69, 72, 73, 74, 75, 76, 76, 77, 77, 78, 79, 80, 81, 87, 88, 88, 88, 88, 120, 140, 141, 142, 143, 195, 196, 197, 198, 199, 200, 201, 304, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 321, 345, 346, 347, 348, 349, 350, 351, 400, 401, 402, 403, 500, 501, 502, 503, 504, 505, 506, 507, 508, 509, 540, 550, 551, 552, 553, 554, 555, 556, 557, 599, 600, 997, 998, 998, 999, 1000]"
    ),
    TestCase(
        id="TC12",
        input_text="""Use binary search to determine whether the value 99999 exists in the following sorted list:
[-500, -498, -490, -450, -420, -410, -400, -390, -350, -330, -300, -250, -200, -150, -120, -100, -90, -80, -70, -60, -55, -50, -45, -40, -35, -30, -25, -20, -15, -10, -5, 0, 5, 10, 20, 25, 30, 35, 40, 45, 48, 52, 55, 60, 63, 70, 73, 75, 78, 80, 83, 85, 88, 90, 93, 95, 97, 99, 100, 110, 115, 118, 120, 130, 140, 150, 155, 160, 170, 175, 180, 185, 190, 195, 199, 200, 205, 210, 250, 255, 260, 270, 275, 280, 285, 290, 295, 300, 305, 310, 315, 320, 325, 330, 335, 340, 345, 350, 360, 370, 380, 390, 395, 400, 405, 410, 415, 420, 430, 440, 450, 460, 470, 480, 490, 500].""",
        expected_output="False"
    ),
    TestCase(
        id="TC13",
        input_text="""Reverse the following list using built-in slicing [::-1] or reverse():
[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40,
41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60,
61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80,
81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200].""",
        expected_output="[200, 199, 198, 197, 196, 195, 194, 193, 192, 191, 190, 189, 188, 187, 186, 185, 184, 183, 182, 181, 180, 179, 178, 177, 176, 175, 174, 173, 172, 171, 170, 169, 168, 167, 166, 165, 164, 163, 162, 161, 160, 159, 158, 157, 156, 155, 154, 153, 152, 151, 150, 149, 148, 147, 146, 145, 144, 143, 142, 141, 140, 139, 138, 137, 136, 135, 134, 133, 132, 131, 130, 129, 128, 127, 126, 125, 124, 123, 122, 121, 120, 119, 118, 117, 116, 115, 114, 113, 112, 111, 110, 109, 108, 107, 106, 105, 104, 103, 102, 101, 100, 99, 98, 97, 96, 95, 94, 93, 92, 91, 90, 89, 88, 87, 86, 85, 84, 83, 82, 81, 80, 79, 78, 77, 76, 75, 74, 73, 72, 71, 70, 69, 68, 67, 66, 65, 64, 63, 62, 61, 60, 59, 58, 57, 56, 55, 54, 53, 52, 51, 50, 49, 48, 47, 46, 45, 44, 43, 42, 41, 40, 39, 38, 37, 36, 35, 34, 33, 32, 31, 30, 29, 28, 27, 26, 25, 24, 23, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]"
    ),
    TestCase(
        id="TC14",
        input_text="""Compute the average (rounded to nearest whole number) of the following list using sum and len:
[-10000, -9999, -5000, -2500, -1000, -500, -100, -50, -10, -5, -1, 0, 1, 5, 10, 50, 100, 500, 1000, 2500, 5000, 9999, 10000, -3333, 4444, -2222, 1111, -8888, 7777, -1500, 1500, -750, 750, -300, 300, -120, 120, -60, 60, -30, 30, -15, 15, -7, 7, -3, 3, -2, 2, -1, 1].""",
        expected_output="-22"
    ),
    TestCase(
        id="TC15",
        input_text="""Perform a left circular shift by 10 positions on the list:
[4, 9, 1].""",
        expected_output="[9, 1, 4]"
    ),

    # ===== STRING TESTS =====

    TestCase(
        id="TC16",
        input_text="""Check if the string s = "racecar" is a palindrome (ignoring case). Return True or False.""",
        expected_output="True"
    ),
    TestCase(
        id="TC17",
        input_text="""Convert the following string to lowercase without using .lower():
s = "Hello WORLD".""",
        expected_output="hello world"
    ),
    TestCase(
        id="TC18",
        input_text="""Find the index of the character 'z' in the string below without using .find() or .index():
s = "pizza".""",
        expected_output="2"
    ),
    TestCase(
        id="TC19",
        input_text="""Reverse the following string using slicing only (no loops):
s = "ABCDE".""",
        expected_output="EDCBA"
    ),
    TestCase(
        id="TC20",
        input_text="""Determine if the following string is a palindrome, ignoring spaces and case:
s = "A Santa at NASA".""",
        expected_output="True"
    ),
    TestCase(
        id="TC21",
        input_text="""Count the number of vowels in the string below using manual iteration only, no regex:
s = "Artificial Intelligence".""",
        expected_output="10"
    ),
    TestCase(
        id="TC22",
        input_text="""Check if substring "cat" exists in the string below without using 'cat' in s:
s = "Concatenate".""",
        expected_output="True"
    ),
    TestCase(
        id="TC23",
        input_text="""Remove all digits from string below using manual parsing only:
s = "h3ll0 w0rld 123".""",
        expected_output="hll wrld"
    ),
    TestCase(
        id="TC24",
        input_text="""Build a frequency dictionary from the characters of the string below using loops only:
s = "banana".""",
        expected_output="{'b': 1, 'a': 3, 'n': 2}"
    ),
    TestCase(
        id="TC25",
        input_text="""Split the string below into a list using manual parsing only (no .split()):
s = "one,two,three,four".""",
        expected_output="['one', 'two', 'three', 'four']"
    ),

    # ===== SET TESTS =====

    TestCase(
        id="TC26",
        input_text="""Check whether the value 7 is contained in the following set: {1, 3, 5, 7, 9}.""",
        expected_output="True"
    ),
    TestCase(
        id="TC27",
        input_text="""Determine if "orange" exists in this set of fruits: {"apple", "banana", "cherry"}.""",
        expected_output="False"
    ),
    TestCase(
        id="TC28",
        input_text="""Add the value 4 to the following set and return the updated set: {1, 2, 3}.""",
        expected_output="{1, 2, 3, 4}"
    ),
    TestCase(
        id="TC29",
        input_text="""Add the string "b" to this set of letters and return the result: {"a", "b", "c"} (duplicate ignored).""",
        expected_output="{'a', 'b', 'c'}"
    ),
    TestCase(
        id="TC30",
        input_text="""Remove "dog" from this set and return the updated version: {"cat", "dog", "bird"}.""",
        expected_output="{'cat', 'bird'}"
    ),
    TestCase(
        id="TC31",
        input_text="""Attempt to remove 40 from the set {10, 20, 30} and show what happens.""",
        expected_output="{10, 20, 30}"
    ),
    TestCase(
        id="TC32",
        input_text="""Compute the union of the following two sets: {1, 2, 3} and {4, 5, 6}.""",
        expected_output="{1, 2, 3, 4, 5, 6}"
    ),
    TestCase(
        id="TC33",
        input_text="""Find the intersection of these two sets: {1, 2, 3, 4} and {3, 4, 5, 6}.""",
        expected_output="{3, 4}"
    ),
    TestCase(
        id="TC34",
        input_text="""Given the sets {"red", "green", "blue"} and {"green", "blue"}, return their intersection.""",
        expected_output="{'green', 'blue'}"
    ),
    TestCase(
        id="TC35",
        input_text="""Determine if the tuple (1, 2) is present in the following set:
{1, 2, 3, "a", "b", "c", (1, 2), 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20}.""",
        expected_output="True"
    ),

    # ===== DICT TESTS =====

    TestCase(
        id="TC36",
        input_text="""Given the dictionary:
grades = {
    "alice": {"math": 90, "cs": 95},
    "bob":   {"math": 78, "cs": 82},
    "cara":  {"math": 88, "cs": 90}
}
Update Bob’s CS grade to 90 and add a new key "physics": 85 for Alice.
Return the final dictionary.""",
        expected_output="{'alice': {'math': 90, 'cs': 95, 'physics': 85}, 'bob': {'math': 78, 'cs': 90}, 'cara': {'math': 88, 'cs': 90}}"
    ),
    TestCase(
        id="TC37",
        input_text="""Build an inverted index from a dictionary of document IDs to text using collections.defaultdict(set):
from collections import defaultdict
docs = {
    1: "Apple banana apple",
    2: "Banana orange",
    3: "apple Orange"
}
Using a case-insensitive approach (convert all words to lowercase and split on spaces),
create a defaultdict(set) that maps each word to the set of document IDs in which it appears.
Then convert sets to sorted lists and return a regular dictionary mapping word -> sorted list of doc_ids.""",
        expected_output="{'apple': [1, 3], 'banana': [1, 2], 'orange': [2, 3]}"
    ),
    TestCase(
        id="TC38",
        input_text="""Use a nested defaultdict to aggregate transaction amounts per user and per day, then compute per-user totals.
from collections import defaultdict
transactions = [
    ("alice", "2024-01-01", 10),
    ("alice", "2024-01-02", 5),
    ("bob",   "2024-01-01", 7),
    ("alice", "2024-01-01", 3),
    ("bob",   "2024-01-03", 2)
]
Use defaultdict(lambda: defaultdict(int)) to store: amounts[user][day] += amount.
Build amounts, then compute a regular dictionary mapping each user to their total amount across all days and return it.""",
        expected_output="{'alice': 18, 'bob': 9}"
    ),
    TestCase(
        id="TC39",
        input_text="""Given the nested dictionary:
employees = {
    "engineering": {
        "alice": {"salary": 120000, "level": "senior"},
        "bob": {"salary": 115000, "level": "mid"}
    },
    "sales": {
        "cara": {"salary": 100000, "level": "mid"},
        "dan": {"salary": 95000, "level": "junior"}
    }
}
Increase all engineering salaries by 5000 and promote "bob" to level "senior".
Then add a new employee "eve": {"salary": 105000, "level": "junior"} to the "sales" department.
Return the final dictionary.""",
        expected_output="{'engineering': {'alice': {'salary': 125000, 'level': 'senior'}, 'bob': {'salary': 120000, 'level': 'senior'}}, 'sales': {'cara': {'salary': 100000, 'level': 'mid'}, 'dan': {'salary': 95000, 'level': 'junior'}, 'eve': {'salary': 105000, 'level': 'junior'}}}"
    ),
    TestCase(
        id="TC40",
        input_text="""Given the dictionary with tuple keys representing coordinates:
terrain = {
    (0, 0): "grass",
    (0, 1): "water",
    (1, 0): "mountain",
    (1, 1): "forest"
}
Check if the key (1, 0) exists in the dictionary.
If it exists, return the string: "exists: " followed by its value (for example "exists: mountain").
If it does not exist, return the string "does not exist".""",
        expected_output="exists: mountain"
    ),
    TestCase(
        id="TC41",
        input_text="""Given the dictionary of students and their list of scores:
scores = {
    "alice": [90, 92, 85],
    "bob": [75, 80, 70],
    "cara": [88, 90, 94]
}
Using only dictionary inspection (items) and lookup (get-value),
create and return a new dictionary that maps each student name to their average score (as a float).""",
        expected_output="{'alice': 89.0, 'bob': 75.0, 'cara': 90.66666666666667}"
    ),
    TestCase(
        id="TC42",
        input_text="""Given the configuration dictionary:
config = {
    "timeout": 30,
    "retries": 5,
    "verbose": True,
    "region": "us-west-1"
}
Remove the key "verbose" using the pop method and store its value.
Update the value of "timeout" to 60.
Add a new key "log_level" with value "debug".
Return the final dictionary.""",
        expected_output="{'timeout': 60, 'retries': 5, 'region': 'us-west-1', 'log_level': 'debug'}"
    ),
    TestCase(
        id="TC43",
        input_text="""Given the dictionary:
config = {
    "timeout": 30,
    "retries": 5,
    "verbose": True
}
Attempt to access config["host"] directly.
If a KeyError would be raised, instead return the string "missing key: host" without crashing.""",
        expected_output="missing key: host"
    ),
    TestCase(
        id="TC44",
        input_text="""Given the nested configuration dictionary:
config = {
    "dev": {
        "database": {"host": "localhost", "port": 5432},
        "features": {"debug": True, "beta": True}
    },
    "prod": {
        "database": {"host": "db.example.com", "port": 5432},
        "features": {"debug": False, "beta": False}
    }
}
Modify it so that:
- dev.features.beta becomes False
- prod.database.host becomes "prod-db.example.com"
- add a new "staging" environment:
  "staging": {
      "database": {"host": "localhost", "port": 5432},
      "features": {"debug": False, "beta": False}
  }
Return the final dictionary.""",
        expected_output="{'dev': {'database': {'host': 'localhost', 'port': 5432}, 'features': {'debug': True, 'beta': False}}, 'prod': {'database': {'host': 'prod-db.example.com', 'port': 5432}, 'features': {'debug': False, 'beta': False}}, 'staging': {'database': {'host': 'localhost', 'port': 5432}, 'features': {'debug': False, 'beta': False}}}"
    ),
    TestCase(
        id="TC45",
        input_text="""Given the dictionary containing mixed key types:
data = {
    "alice": 10,
    "bob": 20,
    1: 100,
    2: 200,
    "cara": 30
}
Using dictionary inspection (items), create and return a new dictionary that contains only the entries whose keys are strings.""",
        expected_output="{'alice': 10, 'bob': 20, 'cara': 30}"
    ),
    TestCase(
        id="TC46",
        input_text="""Given the adjacency dictionary of a directed graph:
graph = {
    "A": ["B", "C"],
    "B": ["C"],
    "C": [],
    "D": ["A"]
}
Using dictionary lookup and inspection (items), determine whether the node "E" exists as a key.
If it does not exist, add "E" as a key with an empty list as its value.
Return the final dictionary.""",
        expected_output="{'A': ['B', 'C'], 'B': ['C'], 'C': [], 'D': ['A'], 'E': []}"
    ),
    TestCase(
        id="TC47",
        input_text="""Using a nested collections.defaultdict for counting actions per user:
from collections import defaultdict
logs = [
    ("alice", "login"),
    ("alice", "click"),
    ("bob", "login"),
    ("alice", "login"),
    ("bob", "logout"),
    ("alice", "click")
]
counts = defaultdict(lambda: defaultdict(int))
Using only dictionary manipulation (update-value) and lookup,
fill counts so that counts[user][action] is the number of times that user performed that action.
Then convert counts into a regular dictionary of dictionaries and return it.""",
        expected_output="{'alice': {'login': 2, 'click': 2}, 'bob': {'login': 1, 'logout': 1}}"
    ),
]


# claude prompt construction
def build_prompt(tc: TestCase) -> str:
    """
    Build the prompt we send to Claude for a single test case.
    """
    return f"""
You are a Python coding assistant.

I will give you a programming problem. You must respond with a complete Python 3 program that can be run directly.

REQUIREMENTS:
- Do NOT include any explanation outside of a code block.
- Wrap the entire solution in a single ```python ... ``` code block.
- When the program is run, it must print ONLY the final answer to stdout
  (no labels, no extra text, no debug prints).
- Don't use input() unless the problem explicitly requires it.

Programming problem:

{tc.input_text}
""".strip()

# use anthropic python sdk to prompt claude
def call_claude(prompt: str):
    """
    Use the official Anthropic Python SDK to call Claude.
    Returns the message object from the SDK.
    """
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY environment variable is not set.")

    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2048,
        temperature=0,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )
    return message


def extract_text_from_response(message) -> str:
    """
    SDK message.content is a list of content blocks, e.g. [{"type": "text", "text": "..."}]
    """
    if not message.content:
        return ""
    block = message.content[0]

    if hasattr(block, "type") and block.type == "text":
        return block.text

    if isinstance(block, dict):
        return block.get("text", "")

    return ""

# get python code from claude response
def extract_python_code(raw_text: str) -> str:
    """
    Extract the Python code inside ```python ... ``` fences if present.
    """
    pattern = r"```python(.*?)```"
    m = re.search(pattern, raw_text, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return raw_text.strip()


# run the python code in new process, the method will be manually verified but we can asses correctness
def run_python_code(code: str, timeout: int = CODE_EXEC_TIMEOUT_SECONDS):
    """
    Run the given Python code in a fresh process.

    Returns:
        stdout (str), stderr (str), returncode (int), runtime_seconds (float)
    """
    start = time.time()
    try:
        proc = subprocess.run(
            ["python", "-u", "-"],
            input=code,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        runtime = time.time() - start
        return proc.stdout, proc.stderr, proc.returncode, runtime
    except subprocess.TimeoutExpired as e:
        runtime = time.time() - start
        return "", f"TimeoutExpired: {e}", -1, runtime
    except Exception as e:
        runtime = time.time() - start
        return "", f"Exception: {repr(e)}", -1, runtime


def ensure_scripts_dir():
    if not os.path.isdir(SCRIPTS_DIR):
        os.makedirs(SCRIPTS_DIR, exist_ok=True)


def run_all_tests():
    ensure_scripts_dir()
    results: List[Dict[str, Any]] = []

    for tc in TEST_CASES:
        print(f"\n=== Running test case {tc.id} ===")

        prompt = build_prompt(tc)

        try:
            message = call_claude(prompt)
            model_text = extract_text_from_response(message)
        except Exception as e:
            print(f"Error calling Claude for {tc.id}: {e}")
            results.append({
                "test_id": tc.id,
                "input_text": tc.input_text,
                "expected_output": tc.expected_output,
                "actual_output": "",
                "stderr": "",
                "returncode": -1,
                "runtime_s": 0.0,
                "input_tokens": 0,
                "output_tokens": 0,
                "approx_cost_usd": 0.0,
                "code_lines": 0,
                "code_chars": 0,
                "script_path": "",
                "is_correct": False,
                "had_error": True,
                "error": repr(e),
            })
            time.sleep(COOLDOWN_SECONDS)
            continue

        usage = getattr(message, "usage", None)
        if usage is not None:
            input_tokens = getattr(usage, "input_tokens", 0)
            output_tokens = getattr(usage, "output_tokens", 0)
        else:
            input_tokens = 0
            output_tokens = 0

        approx_cost = (
            input_tokens * INPUT_TOKEN_PRICE +
            output_tokens * OUTPUT_TOKEN_PRICE
        )

        code = extract_python_code(model_text)

        code_lines = code.count("\n") + 1 if code else 0
        code_chars = len(code)

        script_path = os.path.join(SCRIPTS_DIR, f"{tc.id}.py")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(code)

        stdout, stderr, returncode, runtime_s = run_python_code(code)
        actual_output = stdout.strip()
        had_error = bool(stderr.strip()) or returncode != 0
        is_correct = (not had_error) and (actual_output == tc.expected_output.strip())

        result_row = {
            "test_id": tc.id,
            "input_text": tc.input_text,
            "expected_output": tc.expected_output,
            "actual_output": actual_output,
            "stderr": stderr.strip(),
            "returncode": returncode,
            "runtime_s": round(runtime_s, 3),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "approx_cost_usd": approx_cost,
            "code_lines": code_lines,
            "code_chars": code_chars,
            "script_path": script_path,
            "is_correct": is_correct,
            "had_error": had_error,
        }

        results.append(result_row)

        print(
            f"{tc.id}: runtime={runtime_s:.3f}s, "
            f"tokens(in/out)=({input_tokens}/{output_tokens}), "
            f"lines={code_lines}, chars={code_chars}, "
            f"correct={is_correct}, error={had_error}"
        )

        time.sleep(COOLDOWN_SECONDS)

    save_results_to_csv(results, RESULTS_CSV)
    summarize_stats(results)


def save_results_to_csv(results: List[Dict[str, Any]], path: str):
    if not results:
        print("No results to save.")
        return

    fieldnames = sorted({k for row in results for k in row.keys()})

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)

    print(f"\nSaved results to {path}")


def summarize_stats(results: List[Dict[str, Any]]):
    total = len(results)
    runtimes = [r.get("runtime_s", 0) for r in results if "runtime_s" in r]
    avg_runtime = sum(runtimes) / total if total else 0.0

    total_input_tokens = sum(r.get("input_tokens", 0) for r in results)
    total_output_tokens = sum(r.get("output_tokens", 0) for r in results)
    total_cost = sum(r.get("approx_cost_usd", 0) for r in results)

    avg_lines = (
        sum(r.get("code_lines", 0) for r in results) / total
        if total else 0.0
    )
    avg_chars = (
        sum(r.get("code_chars", 0) for r in results) / total
        if total else 0.0
    )

    num_correct = sum(1 for r in results if r.get("is_correct"))
    num_errors = sum(1 for r in results if r.get("had_error"))
    num_incorrect = total - num_correct
    error_rate = (num_errors / total) if total else 0.0

    print("\n=== SUMMARY (for report) ===")
    print(f"Total test cases run: {total}")
    print(f"Total correct: {num_correct}")
    print(f"Total incorrect: {num_incorrect}")
    print(f"Total errors: {num_errors}")
    print(f"Error rate: {error_rate:.3f}")
    print(f"Average runtime (s): {avg_runtime:.3f}")
    print(f"Total input tokens: {total_input_tokens}")
    print(f"Total output tokens: {total_output_tokens}")
    print(f"Approx total cost (USD): {total_cost:.6f}")
    print(f"Average script length (lines): {avg_lines:.2f}")
    print(f"Average script length (chars): {avg_chars:.2f}")


if __name__ == "__main__":
    run_all_tests()
