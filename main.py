import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

df=pd.read_csv('book.csv')

df.columns = df.columns.str.strip()
print(df)

print("=====================================================")
print(df.head())

print("=====================================================")
print(df.tail())

print("=====================================================")
print(df.describe())

print("=====================================================")
df.info()

print("=====================================================")
print(df.shape)

print("=====================================================")
print("Missing values")
print(df.isnull().sum())

print("=====================================================")
print("sort book by price")

sort_df=df.sort_values(
    by="price",
    ascending=False
)
print(sort_df)

print("=====================================================")
print("filter by category")

programming_book=df[df["category"]=="Programming"]
print(programming_book)

print("=====================================================")
print("search book by name")
search_result=df[df["book_name"].str.contains(
    "Python",
    case=False
)]

print(search_result)

print("=====================================================")
print("search book by author name")
search_author=df[df["author"].str.contains(
    "Sharma",
    case=False
)]

print(search_author)


print("=====================================================")
print("perform numpy")
prices=np.array(df["price"])
average_price=np.mean(prices)
print("Average price: ",average_price)

print("=====================================================")
print("calculate total copies")
copies=np.array(df["copies"])
total_copies=np.sum(copies)
print("Total copies: ",total_copies)

print("=====================================================")
print("total inventory")
inventory_value=np.sum(
    np.array(df["price"])*
    np.array(df["copies"])
)

print("Inventory Values: ",inventory_value)

print("=====================================================")
print("Chart")
category_counts=df["category"].value_counts()
plt.figure(figsize=[10,5])
plt.bar(category_counts.index,category_counts.values)
plt.title("Number of Books by category")
plt.xlabel("Book Category")
plt.ylabel("Number of Books")
plt.show()





