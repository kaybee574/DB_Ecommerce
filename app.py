import os
import random
from urllib.parse import quote_plus
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, ExecutionTimeout
from bson import ObjectId
import pprint
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# -------------------------
# Database connection
# -------------------------

# Load credentials from .env
MONGO_USER = os.getenv("MONGO_USER")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD")
MONGO_HOST = os.getenv("MONGO_HOST")

if not all([MONGO_USER, MONGO_PASSWORD, MONGO_HOST]):
    raise SystemExit(
        "\nERROR: Missing MongoDB credentials.\n"
        "Make sure your .env file contains exactly these three lines:\n"
        "  MONGO_HOST=cluster0.xxxxx.mongodb.net\n"
        "  MONGO_USER=yourDatabaseUsername\n"
        "  MONGO_PASSWORD=yourDatabasePassword\n"
    )

# Clean the host: strip any accidental scheme / trailing slash / query string
host_clean = MONGO_HOST.strip()
for prefix in ("mongodb+srv://", "mongodb://"):
    if host_clean.startswith(prefix):
        host_clean = host_clean[len(prefix):]
        break
host_clean = host_clean.rstrip("/").split("?")[0]

# Build the full URI ourselves with URL-encoded credentials.
MONGO_URI = (
    f"mongodb+srv://{quote_plus(MONGO_USER)}:{quote_plus(MONGO_PASSWORD)}"
    f"@{host_clean}/?authSource=admin&retryWrites=true&w=majority"
)

# APPLIED FIX: Added timeout parameters to prevent indefinite hanging
client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000,   # Fail after 5s if no server found
    connectTimeoutMS=5000,           # Fail after 5s if TCP connection fails
    socketTimeoutMS=10000            # Fail after 10s of socket inactivity
)

db = client["ecommerce_db"]      # chosen DB name
users = db["users"]              # example users

# Pretty Printer for formatted output of documents
pp = pprint.PrettyPrinter(indent=2)

# -------------------------
# ADVANCED QUERYING FUNCTIONS
# -------------------------

products = db['products']
orders = db['orders']


def logical_query_and():
    """
    Find products using the $and operator
    E.g: Find products that are both in "Electronics" category and has a price less than $200
    """
    try:
        qry = {"$and": [{"category": "Electronics"}, {"price": {"$lt": 200}}]}
        results = products.find(qry)
        print("\n\t\tElectronics under $200:")
        for product in results:
            print(f"Product: {product.get('name','N/A')}, Price: ${product.get('price','N/A')}")
    except Exception as e:
        print(f"Error in $and query: {e}")


def logical_query_or():
    """
    Find products using $or operator
    E.g: Find products in the "Beauty" or "Clothing" categories
    """
    try:
        qry = {"$or": [{"category": "Beauty"}, {"category": "Clothing"}]}
        results = products.find(qry)
        print("\n\t\tBeauty OR Clothing products:")
        for product in results:
            print(f"Product: {product.get('name', 'N/A')}, Category:{product.get('category','N/A')}")
    except Exception as e:
        print(f"Error in $or query: {e}")


def logical_query_not():
    """
    Find products that are not in "Electronics" and "Toys"
    """
    try:
        qry = {"category": {"$not": {"$in": ["Electronics", "Toys"]}}}
        results = products.find(qry)
        print("\n\t\tProducts that are not Electronics nor Toys:")
        for product in results:
            print(f"Product:{product.get('name','N/A')},Category: {product.get('category','N/A')}")
    except Exception as e:
        print(f"Error in $not query:{e}")


def comp_and_elem_queries():
    """
    Find products using comparison operators $gt and $lt
    E.g: Find products in Electronics between $200 and $1000
    """
    try:
        qry = {"category": "Electronics", "price": {"$gt": 200, "$lt": 1000}}
        results = products.find(qry)
        print("\n\t\tElectronics priced between $200 and $1000:")
        cnt = 0
        for product in results:
            print(f"Product: {product.get('name', 'N/A')}, Price: {product.get('price','N/A')}")
            cnt += 1
        if cnt == 0:
            print("No products found in the Electronics category that are prices between $200 and $1000 ")
    except Exception as e:
        print(f"Error in comparison and Element query ($gt and $lt): {e}")


def in_query():
    """
    Find products using $in operator
    E.g: Find products in specific categories
    """
    try:
        qry = {"category": {"$in": ["Electronics", "Clothing", "Books"]}}
        results = products.find(qry)
        print("\n\t\tProducts in Electronics, Clothing, or Books:")
        for product in results:
            print(f"Product: {product.get('name', 'N/A')}, Category: {product.get('category', 'N/A')}")
    except Exception as e:
        print(f"Error in IN query: {e}")


def exists_query():
    """
    Find products using $exists operator
    E.g Find products that have a 'variants' field
    """
    try:
        qry = {"variants": {"$exists": True}}
        results = products.find(qry)
        print("\n\t\tProducts with the variants field:")
        for product in results:
            print(f"Product:{product.get('name','N/A')}, Variants: {product.get('variants')}")
    except Exception as e:
        print(f"Error in Exists query: {e}")


# -------------------------
# Array Functions
# -------------------------

def review_product(doc, product_name, products):
    """
    Add a review document to the specified product.
    """
    try:
        prod = products.find_one({"name": product_name})

        if prod is None:
            print("Product not found.")
            return

        products.update_one(
            {"_id": prod["_id"]},
            {"$push": {"reviews": doc}}
        )
        print(f"Review added successfully for product: {product_name}")

    except Exception as e:
        print(f"Error adding review: {e}")


def get_orders_size(size, orders):
    if size < 0 or type(size) != int:
        return "invalid input"
    try:
        results = orders.find({"items": {"$size": size}})
        count = 0
        for order in results:
            pprint.pprint(order["items"])
            count += 1
        if count == 0:
            print("No orders found matching that size")
    except Exception as e:
        print(f"Error while retrieving orders by size: {e}")


def get_filtered_comments(rating):
    if not isinstance(rating, (int, float)) or rating < 0:
        return "invalid input"

    try:
        # Correct use of $all with $elemMatch and $gt
        results = products.find({
            "reviews": {"$all": [{"$elemMatch": {"rating": {"$gt": rating}}}]}})

        count = 0
        for product in results:
            pprint.pprint(product.get("reviews", []))
            count += 1

        if count == 0:
            print("No reviews found greater than that rating.")
    except Exception as e:
        print(f"Error while retrieving reviews: {e}")


def remove_review(product_name, rating, products):
    """
    Remove a review from the specified product based on rating.
    """
    try:
        # Step 1: Find the product
        prod = products.find_one({"name": product_name})

        # Step 2: Handle if not found
        if prod is None:
            print("Product not found.")
            return

        # Step 3: Pull (remove) the review matching a specific rating
        products.update_one(
            {"_id": prod["_id"]},
            {"$pull": {"reviews": {"rating": rating}}}
        )
        print(f"Review with rating {rating} removed successfully for product: {product_name}")

    except Exception as e:
        print(f"Error removing review: {e}")


# -------------------------
# Aggregation
# -------------------------

def type_of_products(category, products=products):
    if type(category) != str:
        print("Invalid input")
        return
    try:
        cursor = products.aggregate([
            {"$match": {"category": category}},
            {"$project": {"name": 1, "price": 1, "tags": 1, "features": 1}}
        ])
        for doc in cursor:
            print(doc)
        return
    except (ServerSelectionTimeoutError, ExecutionTimeout) as e:
        # Retry if server times out
        print("Failed to create, \nTrying again...")
    except Exception as e:
        # Catch all other exceptions
        print("Failed to create document.", e)


def all_proucts_cost():
    try:
        cursor = products.aggregate([
            {"$group": {
                "_id": "$category",
                "totalOfCategory": {"$sum": "$price"}
            }}
        ])
        for doc in cursor:
            print(doc)
        return
    except (ServerSelectionTimeoutError, ExecutionTimeout) as e:
        # Retry if server times out
        print("Failed to create, \nTrying again...")
    except Exception as e:
        # Catch all other exceptions
        print("Failed to create document.", e)


# ---------------------------------
# Aggregation Pipelines with lookup
# ---------------------------------

def pipeline1():
    """
    Aggregation pipeline to join orders with users to see who placed each order using "lookup" and "out"
    """
    try:
        result = db.orders.aggregate([
            {"$lookup": {
                "from": "users",
                "localField": "customer_id",
                "foreignField": "_id",
                "as": "customer_info"
            }},
            {"$project": {
                "order_id": "$_id",
                "order_date": 1,
                "customer_name": {"$arrayElemAt": ["$customer_info.name", 0]},
                "customer_email": {"$arrayElemAt": ["$customer_info.email", 0]},
                "total_items": {"$size": "$items"}
            }},
            {"$out": "simple_orders_report"}
        ])
        print("Pipeline successful")
        result = list(db.simple_orders_report.find())

        for order in result:
            print(f"Order {order['order_id']}: {order['customer_name']} - {order['total_items']} items")

    except Exception as e:
        print(f"Pipeline failed: {e}")


def pipeline2():
    """
    Aggregation pipeline to join products with their reviews and calculate average rating.
    Uses $lookup and $merge to update results.
    """
    try:
        result = db.products.aggregate([
            {
                "$addFields": {
                    "average_rating": {
                        "$cond": {
                            "if": {"$isArray": "$reviews"},
                            "then": {"$avg": "$reviews.rating"},
                            "else": "No reviews"
                        }
                    },
                    "review_count": {
                        "$cond": {
                            "if": {"$isArray": "$reviews"},
                            "then": {"$size": "$reviews"},
                            "else": 0
                        }
                    }
                }
            },
            {
                "$project": {
                    "product_name": "$name",
                    "category": 1,
                    "price": 1,
                    "average_rating": 1,
                    "review_count": 1
                }
            },
            {
                "$sort": {"average_rating": -1}
            },
            {
                "$merge": {
                    "into": "product_ratings",
                    "on": "_id",
                    "whenMatched": "replace",
                    "whenNotMatched": "insert"
                }
            }
        ])
        print("Pipeline2 is created")
        for product in db.product_ratings.find():
            rating = product.get("average_rating", "No reviews")
            if isinstance(rating, (int, float)):
                print(f"{product['product_name']} : {rating:.1f} stars ({product['review_count']} reviews)")
            else:
                print(f"{product['product_name']}: No reviews yet")
    except Exception as e:
        print(f"Pipeline2 has failed: {e}")


# -------------------------
# CRUD Function Templates
# -------------------------

# Print: prints out the output from create and delete operations
def print_users_table(docs):
    headers = ["ID", "Name", "Email", "Street", "City", "Zip", "Country"]
    rows = []
    for d in docs:
        a = d.get("address") or {}
        rows.append([str(d.get("_id", "")), d.get("name") or "", d.get("email") or "",
                     a.get("street") or "", a.get("city") or "",
                     a.get("zip") or "", a.get("country") or ""])
    widths = [max(len(h), *(len(r[i]) for r in rows)) for i, h in enumerate(headers)]
    line = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = lambda r: "| " + " | ".join(c.ljust(w) for c, w in zip(r, widths)) + " |"
    print(line); print(fmt(headers)); print(line)
    for r in rows:
        print(fmt(r))
    print(line)
    print(f"{len(rows)} document(s)")


# Create: insert a single document into collection
def create_document(doc, users, attempts=4):
    # Stop trying after max attempts
    if attempts == 0:
        print("Failed to create document.")
        return
    try:
        # Insert one document and print inserted _id
        print("Document successfully created with id:", (users.insert_one(doc)).inserted_id)
        return
    except (ServerSelectionTimeoutError, ExecutionTimeout) as e:
        # Retry if server times out
        print("Failed to create, \nTrying again...")
        create_document(doc, users, attempts - 1)
    except Exception as e:
        # Catch all other exceptions
        print("Failed to create document.", e)


# Create: insert Multiple documents
def create_documents(doc, users, attempts=4):
    if attempts == 0:
        print("Failed to create documents")
        return
    try:
        # Insert many documents and print the inserted IDs
        print("Multiple documents created with id's:", (users.insert_many(doc, ordered=False)).inserted_ids)
        return
    except (ServerSelectionTimeoutError, ExecutionTimeout) as e:
        print("Failed to create, \nTrying again...")
        create_documents(doc, users, attempts - 1)
    except Exception as e:
        print("Failed to create document.")


# Read: Fetch All documents or only those matching a search
# def read_all_documents(search=None):
#     if (search is None):
#         # No filter then retrieve all
#         criteria = list(db.users.find())
#     else:
#         # Apply Filter
#         criteria = list(db.users.find(search))
#     # If no documents
#     if len(criteria) == 0:
#         print("No documents found")
#         return
#     # Print each document found
#     for cust in criteria:
#         print(cust)

def read_all_documents(search=None):
    docs = list(db.users.find(search or {}))
    if not docs:
        print("No documents found")
        return
    print_users_table(docs)


# UPDATE: Update a single document
def update_document(find, replace, attempts=4):
    if attempts == 0:
        print("Unsuccessful update of documents")
        return
    if db.users.count_documents(find) > 0:
        try:
            print(db.users.update_one(filter=find, update=replace))
        except (ServerSelectionTimeoutError, ExecutionTimeout) as e:
            print("Failed to update, \nTrying again...")
            update_document(find, replace, attempts - 1)
        except Exception as e:
            print("Failed to update document.", e)
    else:
        # If No match is found, it then inserts a new document
        print("No document found for such, \ncreating new document")
        create_document(replace.get("$set", replace), users)


# Update multiple documents
def update_documents(find, replace, attempts=4):
    if attempts == 0:
        print("Unsuccessful update of documents")
        return
    if db.users.count_documents(find) > 0:
        try:
            # Update all matching documents
            print(db.users.update_many(filter=find, update=replace))
        except (ServerSelectionTimeoutError, ExecutionTimeout) as e:
            print("Failed to update, \nTrying again...")
            update_documents(find, replace, attempts - 1)
        except Exception as e:
            print("Failed to update document.", e)
    else:
        print("No document found for such, \ncreating new document")
        create_document(replace.get("$set", replace), users)


# Delete: remove documents (single or all)
# def delete_document(search=None):
#     try:
#         if search is None:
#             print(db.users.delete_many({}))
#         else:
#             print(db.users.delete_one(search))
#     except Exception as e:
#         print("Unsuccessful execution of command", e)

def delete_document(search=None):
    try:
        if search is None:
            docs = list(db.users.find())
            if not docs:
                print("No documents to delete")
                return
            if input(f"Delete ALL {len(docs)} users? Type YES to confirm: ") != "YES":
                print("Cancelled.")
                return
            db.users.delete_many({})
        else:
            doc = db.users.find_one(search)
            if doc is None:
                print("No matching document found")
                return
            db.users.delete_one({"_id": doc["_id"]})
            docs = [doc]
        print("Deleted:")
        print_users_table(docs)
    except Exception as e:
        print("Unsuccessful execution of command", e)


# -------------------------
# Menu System
# -------------------------

def menu():
    while True:
        print("\n MongoDB Project Menu ")
        print("1. Create Document")
        print("2. Create multiple documents")
        print("3. Read All documents")
        print("4. Read documents with...")
        print("5  Update all documents with... ")
        print("6  Update document with...")
        print("7. Delete documents with...")
        print("8. Delete ALL documents")
        print("9. AND Query: Electronics under $200")
        print("10. OR Query: Beauty OR Clothing")
        print("11. NOT Query: Not Electronics nor Toys")
        print("12. Comparison and element Query: Electronics priced between R200 and R1000")
        print("13. Products with variants field")
        print("14. In Query: Electronics/Clothing/Books")
        print("15. Review a product you have used")
        print("16. Get orders that are a certain size")
        print("17. Filter reviews")
        print("18. Remove review")
        print("19. Get All Products of a Certain Category")
        print("20. Get Total cost of all products by category")
        print("21. Display each users order.")
        print("22. Displays reviews and average rating ")
        print("23. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Enter customer name and surname: ")
            email = (input("Enter email: "))
            # print("Please enter your address: ")
            street = input("Please enter your street: ")
            city = input("Please enter your city: ")
            zip = input("Please input your zip code: ")
            country = input("Please input the country you reside in: ")
            create_document({"name": name, "email": email, "address": {"street": street, "city": city, "zip": zip, "country": country}}, users)
        elif choice == "2":
            No_of_inputs = input("Enter the number of documents to input: ")
            # names = []
            # emails = []
            documents = []
            for i in range(int(No_of_inputs)):
                name = input("Enter customer name: ")
                email = (input("Enter email: "))
                street = input("Please enter your street: ")
                city = input("Please enter your city: ")
                zip = input("Please input your zip code: ")
                country = input("Please input the country you reside in: ")
                # names.append(name)
                # emails.append(email)
                documents.append({"name": name, "email": email, "address": {"street": street, "city": city, "zip": zip, "country": country}})
            create_documents(documents, users)
        elif choice == "3":
            read_all_documents()
        elif choice == "4":
            name = input("Enter customer name: ")
            email = (input("Enter email: "))
            read_all_documents({"name": name, "email": email})
        elif choice == "5":
            find = {"name": input("Enter the name of the documents you're searching for: "), "email": input("Enter email of the one you're searching for: ")}
            replace = {"$set": {"name": input("Enter the name replacement name: "), "email": input("Enter email replacement: ")}}
            update_documents(find, replace)
        elif choice == "6":
            find = {"name": input("Enter the name of the document you're searching for: "), "email": input("Enter email of the one you're searching for: ")}
            replace = {"$set": {"name": input("Enter the name replacement name: "), "email": input("Enter email replacement: ")}}
            update_document(find, replace)
        elif choice == "7":
            find = {"name": input("Enter the name of the documents you're searching for: "), "email": input("Enter email of the one you're searching for: ")}
            delete_document(find)
        elif choice == "8":
            delete_document()
        elif choice == "9":
            logical_query_and()
        elif choice == "10":
            logical_query_or()
        elif choice == "11":
            logical_query_not()
        elif choice == "12":
            comp_and_elem_queries()
        elif choice == "13":
            exists_query()
        elif choice == "14":
            in_query()
        elif choice == "15":
            product = input("Enter price or name of product: ")
            rating = input("Please enter the rating: ")
            comment = input("Add a comment, please be respectful at all times: ")
            date = datetime.now()
            upvotes = random.randrange(0, 15)
            review_product({"rating": int(rating), "comment": comment, "date": date, "upvotes": upvotes}, product, products)
        elif choice == "16":
            size = input("Please enter the size of orders: ")
            get_orders_size(int(size), orders)
        elif choice == "17":
            rating = input("Please enter the ratings you want to check(ratings greater than): ")
            get_filtered_comments(int(rating))
        elif choice == "18":
            product = input("Enter the product name: ")
            rating = int(input("Enter the rating of the review to remove: "))
            remove_review(product, rating, products)
        elif choice == "19":
            product = input("Please enter the category of the product you are looking for: ")
            type_of_products(product)
        elif choice == "20":
            all_proucts_cost()
        elif choice == "21":
            pipeline1()
        elif choice == "22":
            pipeline2()
        elif choice == "23":
            print("Exiting...")
            quit()
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    menu()