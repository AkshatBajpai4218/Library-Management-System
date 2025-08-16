import json

class Book:
    def __init__(self, title, author, isbn):
        self._title = title.title()
        self._author = author.title()
        self._isbn = isbn
        self._is_borrowed = False

    def borrow(self):
        if not self._is_borrowed:
            self._is_borrowed = True
            return True
        return False

    def return_book(self):
        if self._is_borrowed:
            self._is_borrowed = False
            return True
        return False

    def __str__(self):
        if self._is_borrowed:
            status = "Borrowed"
        else:
            status = "Available"
        return f"Title: {self._title}, Author: {self._author}, ISBN: {self._isbn}, Status: {status}"

    def to_dict(self):
        return {
            "title": self._title,
            "author": self._author,
            "isbn": self._isbn,
            "is_borrowed": self._is_borrowed
        }

class User:
    def __init__(self, name, user_id):
        self._name = name.title()
        self._user_id = user_id
        self._borrowed_books_isbns = []

    def add_borrowed_book_isbn(self, isbn):
        if isbn not in self._borrowed_books_isbns:
            self._borrowed_books_isbns.append(isbn)

    def remove_borrowed_book_isbn(self, isbn):
        if isbn in self._borrowed_books_isbns:
            self._borrowed_books_isbns.remove(isbn)

    def get_borrowed_books_isbns(self):
        return self._borrowed_books_isbns

    def __str__(self):
        return f"User: {self._name} (ID: {self._user_id}), Borrowed Books: {len(self._borrowed_books_isbns)}"

    def to_dict(self):
        return {
            "name": self._name,
            "user_id": self._user_id,
            "borrowed_books_isbns": self._borrowed_books_isbns
        }

class Library:
    def __init__(self, book_file='books.json', user_file='users.json'):
        self._books = {}
        self._users = {}
        self._book_file = book_file
        self._user_file = user_file
        self._load_data()

    def _load_data(self):
        try:
            with open(self._book_file, 'r') as f:
                for b in json.load(f):
                    book = Book(b['title'], b['author'], b['isbn'])
                    book._is_borrowed = b.get('is_borrowed', False)
                    self._books[book._isbn] = book
        except FileNotFoundError:
            pass

        try:
            with open(self._user_file, 'r') as f:
                for u in json.load(f):
                    user = User(u['name'], u['user_id'])
                    for isbn in u.get('borrowed_books_isbns', []):
                        user.add_borrowed_book_isbn(isbn)
                    self._users[user._user_id] = user
        except FileNotFoundError:
            pass

    def _save_data(self):
        with open(self._book_file, 'w') as f:
            json.dump([b.to_dict() for b in self._books.values()], f, indent=2)
        with open(self._user_file, 'w') as f:
            json.dump([u.to_dict() for u in self._users.values()], f, indent=2)

    def register_user(self, user):
        if user._user_id in self._users:
            return False
        self._users[user._user_id] = user
        self._save_data()
        return True

    def add_book(self, book):
        if book._isbn in self._books:
            return False
        self._books[book._isbn] = book
        self._save_data()
        return True

    def borrow_book(self, isbn, user_id):
        book = self._books.get(isbn)
        user = self._users.get(user_id)
        if book and user and not book._is_borrowed:
            if book.borrow():
                user.add_borrowed_book_isbn(isbn)
                self._save_data()
                return True
        return False

    def return_book(self, isbn, user_id):
        book = self._books.get(isbn)
        user = self._users.get(user_id)
        if book and user and isbn in user.get_borrowed_books_isbns():
            if book.return_book():
                user.remove_borrowed_book_isbn(isbn)
                self._save_data()
                return True
        return False

    def search_book(self, query):
        query = query.lower()
        return [b for b in self._books.values()
                if query in b._title.lower() or query in b._author.lower() or query in b._isbn.lower()]

    def display_all_books(self):
        print("All Books in the Library:")
        for book in self._books.values():
            print(book)

    def display_user_borrowed_books(self, user_id):
        user = self._users.get(user_id)
        if not user:
            print("User not found.")
            return
        print(f"\nBooks borrowed by {user._name}:")
        for isbn in user.get_borrowed_books_isbns():
            print(self._books.get(isbn, f"Book with ISBN {isbn} not found"))

    def delete_user(self, user_id):
        user = self._users.get(user_id)
        if user and not user.get_borrowed_books_isbns():
            del self._users[user_id]
            self._save_data()
            return True
        return False
    def remove_book(self, isbn):
        book = self._books.get(isbn)
        if book and not book._is_borrowed:
            del self._books[isbn]
            self._save_data()
            return True
        return False


def main():
    library = Library()
    while True:
        print("\n========== Library Management System ==========")
        print("1. Register a User")
        print("2. Add a Book")
        print("3. Borrow a Book")
        print("4. Return a Book")
        print("5. Search for a Book")
        print("6. Display All Books")
        print("7. Display Books Borrowed by a User")
        print("8. Delete User Account")
        print("9. Remove a Book")
        print("0. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            name = input("Enter user name: ")
            user_id = input("Enter user ID: ")
            success = library.register_user(User(name, user_id))
            if success:
                print("User registered successfully!")
            else:
                print("User already exists.")

        elif choice == '2':
            title = input("Enter book title: ")
            author = input("Enter author name: ")
            isbn = input("Enter ISBN: ")
            success = library.add_book(Book(title, author, isbn))
            if success:
                print("Book added successfully!")
            else:
                print("Book with this ISBN already exists.")

        elif choice == '3':
            isbn = input("Enter ISBN of the book to borrow: ")
            user_id = input("Enter user ID: ")
            success = library.borrow_book(isbn, user_id)
            if success:
                print("Book borrowed successfully!")
            else:
                print("Book is not available or user not found.")

        elif choice == '4':
            isbn = input("Enter ISBN of the book to return: ")
            user_id = input("Enter user ID: ")
            success = library.return_book(isbn, user_id)
            if success:
                print("Book returned successfully!")
            else:
                print("Book is not borrowed by this user.")

        elif choice == '5':
            query = input("Enter title, author, or ISBN to search: ")
            results = library.search_book(query)
            if results:
                print("Search Results:")
                for book in results:
                    print(book)
            else:
                print("No matching books found.")

        elif choice == '6':
            library.display_all_books()

        elif choice == '7':
            user_id = input("Enter user ID: ")
            library.display_user_borrowed_books(user_id)

        elif choice == '8':
            user_id = input("Enter user ID to delete: ")
            success = library.delete_user(user_id)
            print("User deleted successfully!" if success else "User not found or still has borrowed books.")

        elif choice == '9':
            isbn = input("Enter ISBN of the book to remove: ")
            success = library.remove_book(isbn)
            print("Book removed successfully!" if success else "Book not found or currently borrowed.")


        elif choice == '0':
            print("Exiting the Library Management System. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
