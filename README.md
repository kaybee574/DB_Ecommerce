<div align="center">

# DB_Ecommerce

### A MongoDB-powered e-commerce backend, driven entirely from your terminal

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![MongoDB Atlas](https://img.shields.io/badge/MongoDB-Atlas-47A248?logo=mongodb&logoColor=white)
![PyMongo](https://img.shields.io/badge/PyMongo-Driver-13AA52)
![Interface](https://img.shields.io/badge/Interface-CLI-black)
![Status](https://img.shields.io/badge/Status-Completed-success)

</div>

---

## Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Prerequisites](#-prerequisites)
- [Setup & Installation](#-setup--installation)
- [Database Structure](#-database-structure)
- [Usage](#-usage)
- [Troubleshooting](#-troubleshooting)
- [Contributors](#-contributors)

---

## Overview

**DB_Ecommerce** is a command-line interface (CLI) application written in Python that simulates the backend of an e-commerce platform. It connects to a **MongoDB Atlas** cloud database and exposes an interactive menu for managing users, querying products and orders, handling product reviews, and generating analytical reports.

The project was developed as an **end-of-year university database project (2nd semester, 2025)** and demonstrates practical use of NoSQL concepts: document modelling, rich query operators, array manipulation, and multi-stage aggregation pipelines.

### Project history

Originally built as a team project of three for CS Databases Practical 2 (2025). Since submission, I have continued developing it on my own:

- Tabulated terminal output for user records
- Confirmation prompt before deleting all users
- Rewritten README and setup documentation

---

## Features

### CRUD Operations

Create, read, update, and delete documents in the **users** collection:

- Insert a single user or multiple users at once
- Read all users, or filter by name and email
- Update one or many users (falls back to inserting a new document when no match is found)
- Delete a matching user, or clear the collection

The **products** and **orders** collections are queried, aggregated, and modified through the review, query, and reporting features below.

### Advanced Querying

Build expressive queries using MongoDB's logical, comparison, and element operators:

| Category   | Operators         | Example in the app                             |
| ---------- | ----------------- | ---------------------------------------------- |
| Logical    | `$and`            | Electronics priced under $200                  |
| Logical    | `$or`             | Beauty **or** Clothing products                |
| Logical    | `$not` with `$in` | Products that are neither Electronics nor Toys |
| Comparison | `$gt`, `$lt`      | Electronics priced between $200 and $1000      |
| Element    | `$exists`         | Products that have a `variants` field          |
| Membership | `$in`             | Products in Electronics, Clothing, or Books    |

### Array Manipulation

- **Add** a review (rating, comment, date, upvotes) to a product with `$push`
- **Remove** a review by rating with `$pull`
- **Filter** products with reviews rated above a given threshold using `$elemMatch`
- **Find orders** by the number of items they contain using `$size`

### Aggregation Pipelines

- **Orders report** — `$lookup` joins orders with users, `$project` shapes the output, and `$out` writes it to the `simple_orders_report` collection
- **Product ratings report** — computes each product's average rating and review count, sorts by rating, and uses `$merge` to upsert results into the `product_ratings` collection
- **Category summaries** — `$match` + `$project` to list products by category, and `$group` to total product prices per category

### Built-in Resilience

- Validates that all required environment variables are present at start-up
- Sanitises the Atlas host value and URL-encodes credentials automatically
- Retries failed create and update operations up to 4 times on server timeouts

---

## Tech Stack

| Technology        | Purpose                                      |
| ----------------- | -------------------------------------------- |
| **Python 3**      | Core application language                    |
| **PyMongo**       | Official MongoDB driver for Python           |
| **MongoDB Atlas** | Cloud-hosted MongoDB database                |
| **python-dotenv** | Loads credentials from environment variables |
| **venv**          | Isolated Python virtual environment          |

---

## Prerequisites

Before you begin, make sure you have:

- **Python 3.8+** installed (`python --version`)
- **Git** installed
- A **MongoDB Atlas** account with a cluster and a database user
- An active internet connection

---

## Setup & Installation

### 1️. Clone the repository

```bash
git clone https://github.com/<your-username>/DB_Ecommerce.git
cd DB_Ecommerce
```

### 2️. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3️. Install dependencies

```bash
pip install -r requirements.txt
```

### 4️. Configure environment variables

Create a file named **`.env`** in the root of the project containing **exactly** these three variables:

```env
MONGO_HOST=cluster0.xxxxx.mongodb.net
MONGO_USER=yourDatabaseUsername
MONGO_PASSWORD=yourDatabasePassword
```

| Variable         | Description                                                       |
| ---------------- | ----------------------------------------------------------------- |
| `MONGO_HOST`     | Your Atlas cluster hostname (without `mongodb+srv://`)            |
| `MONGO_USER`     | The **database user** you created in Atlas (not your Atlas login) |
| `MONGO_PASSWORD` | The password for that database user                               |

> **Security tip:** Never commit your `.env` file. Make sure `.env` is listed in your `.gitignore`.

If any of the three variables is missing, the app exits immediately and prints the expected `.env` format.

### 5. Whitelist your IP address in MongoDB Atlas

> [!WARNING]
> **You MUST whitelist your current IP address in the MongoDB Atlas _Network Access_ dashboard.**
> Without this step, Atlas will reject the connection and the application will **time out**.

1. Log in to [MongoDB Atlas](https://cloud.mongodb.com/).
2. Open **Security → Network Access** in the left sidebar.
3. Click **Add IP Address**.
4. Choose **Add Current IP Address** and confirm.
5. Wait for the status to show **Active** before running the app.

> If you change networks (home, campus, mobile hotspot), your public IP changes, so you will need to whitelist the new one.

---

## Database Structure

The app connects to a database named **`ecommerce_db`** and works with the following collections:

| Collection             | Source                | Purpose                                                                                       |
| ---------------------- | --------------------- | --------------------------------------------------------------------------------------------- |
| `users`                | Managed by the app    | Customer records (`name`, `email`, `address`)                                                 |
| `products`             | Pre-loaded data       | Product catalogue; fields used include `name`, `category`, `price`, `variants`, and `reviews` |
| `orders`               | Pre-loaded data       | Orders; fields used include `customer_id` (references `users._id`), `order_date`, and `items` |
| `simple_orders_report` | Generated by `$out`   | Orders joined with customer details                                                           |
| `product_ratings`      | Generated by `$merge` | Average rating and review count per product                                                   |

> The `products` and `orders` collections are expected to already contain data. The app does not seed them, so import your sample data into `ecommerce_db` before using the query, review, and report features.

---

## Usage

With your virtual environment activated and Atlas configured, start the application:

```bash
python app.py
```

### Menu output

```text
--- MongoDB Project Menu ---
1. Create Document
2. Create multiple documents
3. Read All documents
4. Read documents with...
5  Update all documents with...
6  Update document with...
7. Delete ducuments with...
8. Delete ALL documents
9. AND Query: Electronics under $200
10. OR Query: Beauty OR Clothing
11. NOT Query: Not Electronics nor Toys
12. Comparison and element Query: Electronics priced between $200 and $1000
13. Products with variants field
14. In Query: Electronics/Clothing/Books
15. Review a product you have used
16. Get orders that are a certain size
17. Filter reviews
18. Remove review
19. Get All Products of a Certain Category
20. Get Total cost of all products by category
21. Display each users order.
22. Displays reviews and average rating
23. Exit
Enter choice:
```

Type the number of the option you want and press **Enter**, then follow the prompts.

### Menu reference

| Options        | Area              | Description                                                              |
| -------------- | ----------------- | ------------------------------------------------------------------------ |
| **1 – 8**      | Users (CRUD)      | Create, read, update, and delete user documents                          |
| **9 – 14**     | Advanced queries  | `$and`, `$or`, `$not`, `$gt`/`$lt`, `$exists`, `$in` on products         |
| **15, 17, 18** | Reviews           | Add a review, filter by rating, remove a review                          |
| **16**         | Orders            | Find orders by number of items                                           |
| **19, 20**     | Product summaries | List products by category; total price per category                      |
| **21, 22**     | Pipelines         | Orders-with-customers report (`$out`); average ratings report (`$merge`) |
| **23**         | Exit              | Close the application                                                    |

> **Heads up:** Option **8** deletes **every** document in the `users` collection. Use it with care.

### Connection Timeout

The application is configured with a **5-second connection timeout** (`serverSelectionTimeoutMS` and `connectTimeoutMS` are both set to 5000 ms, with a 10-second socket timeout). If it cannot reach your Atlas cluster within 5 seconds, it fails with an error instead of hanging indefinitely. If this happens, see [Troubleshooting](#-troubleshooting).

---

## Troubleshooting

| Problem                              | Likely Cause                                           | Fix                                                                   |
| ------------------------------------ | ------------------------------------------------------ | --------------------------------------------------------------------- |
| Connection times out after 5 seconds | Your IP is not whitelisted                             | Add your current IP under **Network Access** in Atlas                 |
| `ERROR: Missing MongoDB credentials` | `.env` is missing or incomplete                        | Ensure all three variables are defined in `.env`                      |
| Authentication failed                | Wrong username or password in `.env`                   | Verify the **database user** credentials in Atlas → _Database Access_ |
| `ModuleNotFoundError`                | Virtual environment not active or dependencies missing | Activate `.venv` and run `pip install -r requirements.txt`            |
| Queries return nothing               | `products` / `orders` collections are empty            | Import sample data into `ecommerce_db`                                |
| PowerShell blocks activation         | Execution policy restriction                           | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`             |

---

## Contributors

Thank you to everyone who contributed to this project!

| Name                     | Role                                         | GitHub                                     |
| ------------------------ | -------------------------------------------- | ------------------------------------------ |
| Karabo Siyabonga Mgwenya | Team member, CS Databases Practical 2 (2025) | [@kaybee574](https://github.com/kaybee574) |
