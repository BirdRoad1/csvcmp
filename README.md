# csvcmp

A simple Python utility to find mismatches between bank statements and budgeting reports. This script helps find transactions that are present in either of two .csv files, but not the other.

## How to use
If you use [Actual Budget](https://github.com/actualbudget/actual) and your bank allows you to download .csv files, this CLI tool attempts to match transactions between exported .csv files based on date and exact amount. The program outputs a list of transactions that are present only in each .csv, and writes suspected transaction matches to the matches.txt file.