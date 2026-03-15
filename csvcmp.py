from __future__ import annotations
import csv
from datetime import datetime
from decimal import Decimal
from typing import List
from collections import Counter
import os

class Transaction:
    def __init__(self, date: datetime, subject: str, change: Decimal):
        self.date = date
        self.subject = subject
        self.change = change

    def __str__(self):
        return f'{self.date} | {self.subject} | {self.change}'

class TransactionLedger:
    def __init__(self):
        self.transactions: List[Transaction] = []

    def add_transaction(self, date: datetime, subject: str, change: Decimal):
        self.transactions.append(Transaction(date, subject, change))
        self.transactions.sort(key=lambda x: x.date)

    def dump(self):
        for transaction in self.transactions:
            print(f"{transaction.date.date()} | {transaction.subject} | {transaction.change}")

    # get transactions different between ledgers
    def compare(self, other: TransactionLedger):
        arr_a = self.transactions.copy()
        arr_b = other.transactions.copy()

        for trans in self.transactions:
            if not trans in arr_a: continue
            # start with transactions that are nearest, and zoom out
            for other_trans in sorted(other.transactions, key=lambda x: abs((trans.date - x.date).days)):
                if not other_trans in arr_b: continue

                # once we start looking at elems with date too far off, we stop
                if abs((other_trans.date - trans.date).days) > 7:
                    break

                if other_trans.change == trans.change:
                    # found match
                    if trans in arr_a and other_trans in arr_b:
                        arr_a.remove(trans)
                        arr_b.remove(other_trans)
                        with open('matches.txt', 'a') as matches:
                            matches.write(f'------ MATCH ------\n{str(trans)}\n{str(other_trans)}\n---------------------\n\n')
                    else:
                        print(f'trans in a: {trans in arr_a}, other_trans in b: {other_trans in arr_b}')
                    # print(f'------ MATCH ------')
                    # print(trans)
                    # print(other_trans)
                    # print(f'---------------------\n')
                    break
        return (arr_a, arr_b)


def main():
    if os.path.exists('matches.txt'):
        os.unlink('matches.txt')
    
    with open('actual.csv', 'r') as actual_file, open('capitalone.csv', 'r') as co_file: #, open('bofa.csv', 'r') as bofa_file:
        # bofa = csv.reader(bofa_file)
        # bofa_ledger = TransactionLedger()

        co = csv.reader(co_file)
        co_ledger = TransactionLedger()

        actual = csv.reader(actual_file)
        actual_ledger = TransactionLedger()
        
        for row in actual:
            try:
                _, date, _, subject, _, change, _, _ = row
                actual_ledger.add_transaction(datetime.strptime(date, "%Y-%m-%d"), subject, Decimal(change))
            except Exception as err:
                print("Skipped line: ", row, err)
        
        # for row in bofa:
        #     try:
        #         date, subject, change, _ = row
        #         bofa_ledger.add_transaction(datetime.strptime(date, "%m/%d/%Y"), subject, Decimal(change.replace(',', '')))
        #     except Exception as err:
        #         print("Skipped line: ", row, err)

        # actual_extra, bofa_extra = actual_ledger.compare(bofa_ledger)
        # print(f"Actual has {len(actual_extra)} extra transactions")
        # print(f"BofA has {len(bofa_extra)} extra transactions")
        # print(f"\n\n\nActual:")
        # for trans in actual_extra:
        #     print(trans)
        # print(f"\n\n\nBofA:")
        # for trans in bofa_extra:
        #     print(trans)

        for row in co:
            try:
                # date, _, _, subject, _, debit, credit = row # Credit 
                _, subject, date, ttype, change, _ = row # Checking
                change = '-' + change if ttype == 'Debit' else change
                # change = credit if debit == '' else '-' + debit
                # co_ledger.add_transaction(datetime.strptime(date, "%Y-%m-%d"), subject, Decimal(change.replace(',', '')))
                co_ledger.add_transaction(datetime.strptime(date, "%m/%d/%y"), subject, Decimal(change.replace(',', '')))
            except Exception as err:
                print("Skipped line: ", row, err)

        actual_extra, co_extra = actual_ledger.compare(co_ledger)
        print(f"Actual has {len(actual_extra)} extra transactions")
        print(f"Capital One has {len(co_extra)} extra transactions")
        print(f"\n\n\nActual:")
        for trans in actual_extra:
            print(trans)
        print(f"\n\n\nCapital One:")
        for trans in co_extra:
            print(trans)

if __name__ == '__main__':
    main()