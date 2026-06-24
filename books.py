from fastapi import FastAPI
from httpx import post

app = FastAPI()


BOOKS = [
  {
    "title": "To Kill a Mockingbird",
    "author": "Harper Lee",
    "category": "Classic Fiction"
  },
  {
    "title": "Dune",
    "author": "Frank Herbert",
    "category": "Science Fiction"
  },
  {
    "title": "Sapiens: A Brief History of Humankind",
    "author": "Yuval Noah Harari",
    "category": "History / Non-Fiction"
  },
  {
    "title": "The Hobbit",
    "author": "J.R.R. Tolkien",
    "category": "Fantasy"
  },
  {
    "title": "Atomic Habits",
    "author": "James Clear",
    "category": "Self-Help"
  },
  {
    "title": "1984",
    "author": "George Orwell",
    "category": "Dystopian Fiction"
  },
  {
    "title": "Educated",
    "author": "Tara Westover",
    "category": "Psychology"
  },
  {
    "title": "The Silent Patient",
    "author": "Alex Michaelides",
    "category": "Thriller"
  },
  {
    "title": "Thinking, Fast and Slow",
    "author": "Daniel Kahneman",
    "category": "Psychology"
  },
  {
    "title": "The Great Gatsby",
    "author": "F. Scott Fitzgerald",
    "category": "Classic Fiction"
  }
]


@app.get("/books")
async def read_all_books():
    return {"books": BOOKS}


@app.get("/books/category")
async def read_all_categories():
    categories = list(set(book["category"] for book in BOOKS))
    return {"categories": sorted(categories)}

@app.get("/books/{book_title}")
async def read_book(book_title: str):
    for book in BOOKS:
        if book["title"].lower() == book_title.lower():
            return {"book": book}
    return {"error": "Book not found"}

@app.get("/books/category/{category_name}")
async def read_books_by_category(category_name: str):
    category_books = [book for book in BOOKS if book["category"].lower() == category_name.lower()]
    if category_books:
        return {"books": category_books}
    return {"error": "No books found in this category"}

@app.get("/books/author/{author_name}")
async def read_books_by_author(author_name: str):
    author_books = [book for book in BOOKS if book["author"].lower() == author_name.lower()]
    if author_books:
        return {"books": author_books}
    return {"error": "No books found by this author"}

@app.get("/books/search/")
async def search_books(query: str):
    query = query.lower()
    matching_books = [book for book in BOOKS if query in book["title"].lower() or query in book["author"].lower() or query in book["category"].lower()]
    return {"books": matching_books} if matching_books else {"error": "No books found matching the search query"}

@app.put("/books/{book_title}")
async def update_book(book_title: str, updated_book: dict):
    for i, book in enumerate(BOOKS):
        if book["title"].lower() == book_title.lower():
            BOOKS[i].update(updated_book)
            return {"message": "Book updated successfully", "book": BOOKS[i]}
    return {"error": "Book not found"}

@app.post("/books")
async def add_book(book: dict):
    if "title" not in book or "author" not in book or "category" not in book:
        return {"error": "Book must have title, author, and category"}
    BOOKS.append(book)
    return {"message": "Book added successfully", "book": book}


@app.delete("/books/{book_title}")
async def delete_book(book_title: str):
    for i, book in enumerate(BOOKS):
        if book["title"].lower() == book_title.lower():
            deleted_book = BOOKS.pop(i)
            return {"message": "Book deleted successfully", "book": deleted_book}
    return {"error": "Book not found"}