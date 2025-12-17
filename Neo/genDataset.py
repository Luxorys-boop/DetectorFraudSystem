import pandas as pa
from random import choice, randint

def genTransactions(names, n, fileName):
    transactions = []
    for i in range(n):
        a = choice(names)
        b = choice(names)
        while a == b:
            a = choice(names)
            b = choice(names)
        nbCompte = randint(1,3)
        transactions.append({"idSrcMerchant" : a, "idSrcAccount" : f"Compte{a}{nbCompte}", "idSrcCard" : f"Carte{a}{nbCompte}-{randint(1,3)}", "idDestMerchant" : b, "idDestAccount" : f"Compte{b}{randint(1,3)}"})
    df = pa.DataFrame(transactions)
    df.to_csv(fileName)


prenoms_politiques = [
    "Emmanuel",
    "Marine",
    "Jean-Luc",
    "Nicolas",
    "François",
    "Édith",
    "Charles",
    "Simone",
    "Winston",
    "Margaret",
    "Ronald",
    "John",
    "Barack",
    "Donald",
    "Vladimir",
    "Xi",
    "Narendra",
    "Angela",
    "Justin",
    "Jacinda"
]

genTransactions(prenoms_politiques, 500, "corruption.csv")